# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Stage interactive hash comparisons from main for both Pages publishers."""

import argparse
import base64
import gzip
import io
import json
from pathlib import Path
import re
import shutil


# Each live URL has a corresponding standalone file in the release snapshot.
VIEWERS = {
    "hash/": "mbo/hash/measurements/hash_all_20261231/visualizer.html",
    "hash/fambo-20261229/": "mbo/hash/measurements/fambo_comparison_20261229/visualizer.html",
    "hash/tembo-20261229/": "mbo/hash/measurements/tembo_reduction_20261229/visualizer.html",
    "hash/fambo-layout-20261231/": "mbo/hash/measurements/fambo_tembo_layout_20261231/visualizer.html",
    "hash/fambo-layout-screens-20261231/": "mbo/hash/measurements/fambo_tembo_layout_20261231/screens.html",
    "hash/fambo-bulk-loop-20261231/": "mbo/hash/measurements/fambo_bulk_loop_20261231/visualizer.html",
    "hash/fambo-dual-loop-20261231/": "mbo/hash/measurements/fambo_dual_loop_20261231/visualizer.html",
    "hash/targets-20261231/": "mbo/hash/measurements/hash_targets_20261231/visualizer.html",
    "hash/lane-hybrids-20261231/": "mbo/hash/measurements/lane_hybrids_20261231/visualizer.html",
    "hash/lane-hybrids-screens-20261231/": "mbo/hash/measurements/lane_hybrids_20261231/screens-visualizer.html",
}

COMPANIONS = ("*.html",)


def relocate(document, prefix):
    """Rebase shared data paths in the deployment copy's packed catalog."""
    match = re.search(r'<script[^>]+id="measurement-data"[^>]*>(.*?)</script>', document, re.DOTALL)
    if not match or 'data-encoding="gzip-base64"' not in match[0]:
        return document
    data = json.loads(gzip.decompress(base64.b64decode(match[1])))
    changed = False
    for profile in data['profiles'].values():
        for part in profile.get('external_data', []):
            part['file'] = prefix + Path(part['file']).name
            changed = True
    if not changed:
        return document
    output = io.BytesIO()
    with gzip.GzipFile(filename='', mode='wb', fileobj=output, mtime=0) as stream:
        stream.write(json.dumps(data, separators=(',', ':'), sort_keys=True).encode())
    return document[:match.start(1)] + base64.b64encode(output.getvalue()).decode() + document[match.end(1):]


def stage(output):
    source = Path(__file__).resolve().parent.parent
    shared = source / 'mbo/hash/measurements/hash_all_20261231'
    data = output / 'hash/data'
    data.mkdir(parents=True, exist_ok=True)
    for pattern in ('*.data.js', 'viewer-files.json'):
        for companion in shared.glob(pattern):
            shutil.copyfile(companion, data / companion.name)
    for route, name in VIEWERS.items():
        target = output / route / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        prefix = 'data/' if route == 'hash/' else '../data/'
        target.write_text(relocate((source / name).read_text(), prefix))
        # Preserve CPU-target pages while storing their shared measurements once.
        for pattern in COMPANIONS:
            for companion in (source / name).parent.glob(pattern):
                (target.parent / companion.name).write_text(relocate(companion.read_text(), prefix))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    stage(parser.parse_args().output)
