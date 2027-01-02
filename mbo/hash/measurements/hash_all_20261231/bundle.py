# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""One LFS measurement source; shared, generated browser files for every view."""

import argparse
import copy
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent
MEASUREMENTS = ROOT.parent
NUMERIC = ('algorithms', 'sample_encoding', 'point_sizes', 'rate_predictors')
SELF_CONTAINED = ('fambo_comparison_20261229/visualizer.html', 'tembo_reduction_20261229/visualizer.html')


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


external = module('bundle_external', MEASUREMENTS / 'fambo_dual_loop_20261231/external_viewer.py')
viewer = module('bundle_viewer', MEASUREMENTS / 'fambo_search_20261230/viewer_report.py')
artifacts = module('generated_artifacts', MEASUREMENTS.parents[2] / 'tools/generated_artifacts.py')
samples = module('bundle_samples', MEASUREMENTS / 'hash_remeasure_20261231/sample_payload.py')


def numeric(profile):
    return {key: profile[key] for key in NUMERIC if key in profile}


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def validation_records():
    """Keep concise actual-source validation receipts without runner archives."""
    result = {}
    for path in MEASUREMENTS.glob('*_20261231/proofs/*'):
        if path.is_file() and path.suffix in ('.json', '.txt'):
            result[path.relative_to(MEASUREMENTS).as_posix()] = {
                'sha256': hashlib.sha256(path.read_bytes()).hexdigest(), 'text': path.read_text()}
    return result


def save(value, path):
    """Fix gzip headers so the LFS object is reproducible across hosts."""
    with path.open('wb') as output:
        with gzip.GzipFile(filename='', mode='wb', fileobj=output, mtime=0) as stream:
            stream.write(json.dumps(value, sort_keys=True, separators=(',', ':')).encode())


def read(path=None):
    path = path or ROOT / 'measurements.json.gz'
    if path.read_bytes().startswith(b'version https://git-lfs.github.com/spec/v1'):
        raise ValueError('measurement data is an LFS pointer; run git lfs pull '
                         '--include="mbo/hash/measurements/hash_all_20261231/measurements.json.gz"')
    with gzip.open(path, 'rt') as stream:
        data = json.load(stream)
    if data.get('format') != 'mbo-hash-measurements-v1':
        raise ValueError('unknown measurement bundle format')
    for page, view in data['views'].items():
        logical = PurePosixPath(page)
        if logical.is_absolute() or '..' in logical.parts or logical.suffix != '.html':
            raise ValueError('invalid measurement viewer path: ' + page)
        for profile in view['profiles'].values():
            if not profile.get('deferred') and profile['reference'] not in data['catalog']['profiles']:
                raise ValueError('missing measurement profile reference')
    return data


def import_recordings(destination=ROOT):
    """Import complete local source viewers; raw/debug material stays outside Git."""
    catalog = external.read(destination / 'visualizer.html')
    index = json.loads((destination / 'catalog-index.json').read_text())
    originals = {(origin['page'], origin['profile']): name
                 for name, origins in index['profiles'].items() for origin in origins}
    views = {}
    receipts = {}
    for page in sorted({page for page, _ in originals}):
        source = external.read(MEASUREMENTS / page)
        captured = {}
        for name, profile in source['profiles'].items():
            if profile.get('deferred'):
                captured[name] = profile
                continue
            captured[name] = {key: value for key, value in profile.items() if key not in NUMERIC}
            captured[name]['reference'] = originals[(page, name)]
        views[page] = {**source, 'profiles': captured}
    for name, profile in list(catalog['profiles'].items()):
        original = numeric(profile)
        if profile.get('sample_encoding', '').endswith('-v4'):
            profile = samples.pack_profile(samples.unpack_profile(profile))
            catalog['profiles'][name] = profile
        receipts[name] = {'recorded_numeric_sha256': digest(original),
                          'published_numeric_sha256': digest(numeric(profile))}
    provenance = {}
    for path in MEASUREMENTS.rglob('*.provenance.json'):
        provenance[path.relative_to(MEASUREMENTS).as_posix()] = json.loads(path.read_text())
    catalog['numeric_precision'] = 'v3: at most five significant digits, capped at four decimal places'
    value = {'format': 'mbo-hash-measurements-v1', 'catalog': catalog, 'views': views,
             'index': index, 'receipts': receipts, 'provenance': provenance,
             'validation': validation_records()}
    save(value, destination / 'measurements.json.gz')
    print(json.dumps({'profiles': len(catalog['profiles']), 'views': len(views),
                      'bytes': (destination / 'measurements.json.gz').stat().st_size}))


def focused(data, page):
    source = data['views'][page]
    result = copy.deepcopy(source)
    result['numeric_precision'] = data['catalog'].get('numeric_precision')
    for name, profile in result['profiles'].items():
        if profile.get('deferred'):
            continue
        reference = profile.pop('reference')
        retained = data['catalog']['profiles'][reference]
        profile.update(numeric(retained))
        profile.update({key: retained[key] for key in ('range_encoding', 'sample_ranges', 'statistics_encoding', 'sample_statistics', 'confidence_interval') if key in retained})
    return result


def prepare(*, measurements=MEASUREMENTS, bundle_path=None, update_manifest=False):
    """Materialize browser files from the single LFS source, with no C++ builds."""
    data = read(bundle_path)
    ranges_path = ROOT / 'ranges.json.gz'
    if ranges_path.is_file():
        if ranges_path.read_bytes().startswith(b'version https://git-lfs.github.com/spec/v1'):
            raise ValueError('run git lfs pull for hash_all_20261231/ranges.json.gz')
        ranges = json.loads(gzip.decompress(ranges_path.read_bytes()))
        if ranges.get('format') != 'mbo-hash-ranges-v1':
            raise ValueError('unknown observed range format')
        for name, bounds in ranges['profiles'].items():
            if name not in data['catalog']['profiles']:
                raise ValueError('observed ranges refer to an unknown profile')
            data['catalog']['profiles'][name].update(bounds)
    statistics_path = ROOT / 'statistics.json.gz'
    if statistics_path.is_file():
        if statistics_path.read_bytes().startswith(b'version https://git-lfs.github.com/spec/v1'):
            raise ValueError('run git lfs pull for hash_all_20261231/statistics.json.gz')
        statistics = json.loads(gzip.decompress(statistics_path.read_bytes()))
        if statistics.get('format') != 'mbo-hash-statistics-v1':
            raise ValueError('unknown sample statistics format')
        for name, bounds in statistics['profiles'].items():
            if name not in data['catalog']['profiles']:
                raise ValueError('sample statistics refer to an unknown profile')
            data['catalog']['profiles'][name].update(bounds)
    central = measurements / 'hash_all_20261231'
    external.write(data['catalog'], central, viewer.html)
    for directory in {Path(page).parent for page in data['views']}:
        manifest = measurements / directory / 'viewer-files.json'
        if manifest.exists():
            manifest.unlink()
    for page in data['views']:
        if page in SELF_CONTAINED and measurements == MEASUREMENTS:
            continue
        path = measurements / page
        model = focused(data, page)
        external.write(model, path.parent, viewer.html, shared_directory=central, filename=path.name)
    (central / 'catalog-index.json').write_text(json.dumps(data['index'], indent=2, sort_keys=True) + '\n')
    generated = {central / 'visualizer.html', central / 'viewer-files.json'}
    generated.update(central.glob('*.data.js'))
    generated.update(measurements / page for page in data['views'] if page not in SELF_CONTAINED)
    generated.update(measurements / Path(page).parent / 'viewer-files.json'
                     for page in data['views'] if page not in SELF_CONTAINED)
    manifest = {str(Path('mbo/hash/measurements') / path.relative_to(measurements)):
                artifacts.content_digest(path)
                for path in generated if path.is_file()}
    manifest_path = central / 'generated-files.json'
    if manifest_path.exists() and not update_manifest:
        expected = json.loads(manifest_path.read_text())
        if expected != manifest:
            changed = sorted(name for name in manifest.keys() | expected.keys()
                             if manifest.get(name) != expected.get(name))
            raise ValueError('generated viewer checksums changed: ' + ', '.join(changed[:5])
                             + '; review the sources and run bundle.py --update-manifest')
    else:
        manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + '\n')
    return data


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--import-recordings', action='store_true')
    parser.add_argument('--update-manifest', action='store_true',
                        help='update reviewed generated-file checksums after changing viewer sources')
    args = parser.parse_args()
    if args.import_recordings:
        import_recordings()
    else:
        prepare(update_manifest=args.update_manifest)
