# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Bounded gzip data files load beside a viewer over HTTP or directly from disk."""

import base64
import copy
import gzip
import hashlib
import io
import importlib.util
import json
import os
from pathlib import Path
import re

LIMIT = 450 * 1024
_SPEC = importlib.util.spec_from_file_location('viewer_artifacts', Path(__file__).resolve().parents[4] / 'tools/generated_artifacts.py')
_ARTIFACTS = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_ARTIFACTS)


def encoded(value):
    raw = json.dumps(value, sort_keys=True, separators=(',', ':')).encode()
    output = io.BytesIO()
    with gzip.GzipFile(filename='', mode='wb', fileobj=output, mtime=0) as stream:
        stream.write(raw)
    compressed = output.getvalue()
    return hashlib.sha256(raw).hexdigest(), base64.b64encode(compressed).decode()


def write(data, destination, render, *, shared_directory=None, filename='visualizer.html'):
    destination.mkdir(parents=True, exist_ok=True)
    storage = shared_directory or destination
    storage.mkdir(parents=True, exist_ok=True)
    catalog = copy.deepcopy(data)
    files = {}
    for name, profile in data['profiles'].items():
        if profile.get('deferred'):
            continue
        common = {key: profile[key] for key in ('sample_encoding', 'point_sizes', 'rate_predictors')
                  if key in profile}
        parts = []

        def chunk(algorithms):
            ranges = ({'range_encoding': profile['range_encoding'],
                      'sample_ranges': {name: profile['sample_ranges'][name] for name, _ in algorithms}}
            if 'sample_ranges' in profile else {})
            statistics = ({'statistics_encoding': profile['statistics_encoding'],
                           'sample_statistics': {name: profile['sample_statistics'][name] for name, _ in algorithms}}
                          if 'sample_statistics' in profile else {})
            key, payload = encoded({'profiles': {'measurements': {**common, **ranges, **statistics, 'algorithms': dict(algorithms)}}})
            text = ('// SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors\n'
                    '// SPDX-License-Identifier: Apache-2.0\n'
                    'globalThis.MBO_HASH_CHUNKS ??= {};\n'
                    '// prettier-ignore\n'
                    f'globalThis.MBO_HASH_CHUNKS["{key}"] = "{payload}";\n')
            if len(text.encode()) >= LIMIT:
                if len(algorithms) < 2:
                    raise ValueError('single algorithm exceeds data-file limit')
                middle = len(algorithms) // 2
                chunk(algorithms[:middle])
                chunk(algorithms[middle:])
                return
            filename = 'measurements-' + key + '.data.js'
            (storage / filename).write_text(text)
            relative = Path(os.path.relpath(storage / filename, destination)).as_posix()
            files[relative] = _ARTIFACTS.content_digest(storage / filename)
            parts.append({'file': relative, 'key': key, 'profile': 'measurements'})

        chunk(list(profile['algorithms'].items()))
        stub = {key: value for key, value in profile.items()
                if key not in ('context', 'binary_sha256', 'sample_encoding', 'point_sizes', 'rate_predictors', 'range_encoding', 'sample_ranges', 'statistics_encoding', 'sample_statistics', 'algorithms')}
        stub.update(algorithms={algorithm: True for algorithm in profile['algorithms']}, external_data=parts)
        catalog['profiles'][name] = stub
    document = render(catalog)
    if len(document.encode()) >= 500 * 1024:
        raise ValueError('viewer catalog exceeds artifact limit')
    (destination / filename).write_text(document)
    manifest = destination / 'viewer-files.json'
    if shared_directory and manifest.exists():
        files = {**json.loads(manifest.read_text()), **files}
    manifest.write_text(json.dumps(files, indent=2, sort_keys=True) + '\n')
    for stale in destination.glob('measurements-*.data.js'):
        if stale.name not in files:
            stale.unlink()
    return catalog


def read(path):
    document = path.read_text()
    match = re.search(r'<script[^>]+id="measurement-data"[^>]*>(.*?)</script>', document, re.DOTALL)
    raw = match[1].strip()
    data = json.loads(gzip.decompress(base64.b64decode(raw))) if 'data-encoding="gzip-base64"' in match[0] else json.loads(raw)
    for name, stub in list(data['profiles'].items()):
        if not stub.get('external_data'):
            continue
        profile = {}
        algorithms = {}
        ranges, statistics = {}, {}
        for part in stub['external_data']:
            text = (path.parent / part['file']).read_text()
            payload = re.search(r'MBO_HASH_CHUNKS\["' + re.escape(part['key']) + r'"\] = "(.*?)";', text)[1]
            value = json.loads(gzip.decompress(base64.b64decode(payload)))['profiles'][part.get('profile', name)]
            ranges.update(value.get('sample_ranges', {}))
            statistics.update(value.get('sample_statistics', {}))
            current = {key: value for key, value in value.items() if key not in ('algorithms', 'sample_ranges', 'sample_statistics')}
            if profile and current != profile:
                raise ValueError('incompatible data-file headers')
            profile = current
            if algorithms.keys() & value['algorithms'].keys():
                raise ValueError('duplicate algorithm in data files')
            algorithms.update(value['algorithms'])
        if set(algorithms) != set(stub['algorithms']):
            raise ValueError('data files omit measured algorithms')
        data['profiles'][name] = {**stub, **profile, 'algorithms': algorithms, **({'sample_ranges': ranges} if ranges else {}),
                                 **({'sample_statistics': statistics} if statistics else {})}
        del data['profiles'][name]['external_data']
    return data
