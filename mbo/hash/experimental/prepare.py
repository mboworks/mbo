#!/usr/bin/env python3
# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Prepare an isolated workspace using the experiments' recorded include paths."""

import argparse
import hashlib
import json
import lzma
from pathlib import Path, PurePosixPath
import shutil


ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[2]


def prepare(repo, output):
    repo, output = repo.resolve(), output.resolve()
    if output == repo or output.is_relative_to(repo):
        raise ValueError('the workspace must be outside the source checkout')
    if output.exists() and any(output.iterdir()):
        raise ValueError('the workspace must be empty')
    records = json.loads((repo / 'mbo/hash/experimental/sources.json').read_text())
    for original, entry in records.items():
        if entry.get('compression') not in (None, 'xz'):
            raise ValueError('unsupported source snapshot compression')
        for name in (original, entry['source']):
            path = PurePosixPath(name)
            if path.is_absolute() or '..' in path.parts or not path.is_relative_to('mbo/hash'):
                raise ValueError('invalid source path: ' + name)
        if not (repo / entry['source']).is_file():
            raise ValueError('missing experimental source: ' + entry['source'])
    output.mkdir(parents=True, exist_ok=True)
    # Copy the source tree so generators and reports can write their outputs
    # without following a symlink back into the checkout or captured evidence.
    shutil.copytree(repo / 'mbo', output / 'mbo',
                    ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
    for source in repo.iterdir():
        if source.name == 'mbo' or source.name.startswith('bazel-'):
            continue
        if source.name in ('.agents', '.aws', '.codex', '.git', '.trunk'):
            continue
        target = output / source.name
        if source.is_dir():
            target.symlink_to(source, target_is_directory=True)
        elif source.is_file():
            shutil.copyfile(source, target)
    hashes = {}
    for original, entry in records.items():
        target = output / original
        target.parent.mkdir(parents=True, exist_ok=True)
        if entry.get('compression') == 'xz':
            target.write_bytes(lzma.decompress((output / entry['source']).read_bytes()))
        else:
            shutil.copyfile(output / entry['source'], target)
        hashes[original] = hashlib.sha256(target.read_bytes()).hexdigest()
    (output / 'experimental-workspace.json').write_text(json.dumps(hashes, indent=2, sort_keys=True) + '\n')
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    try:
        print(prepare(REPO, args.output))
    except ValueError as error:
        parser.error(str(error))


if __name__ == '__main__':
    main()
