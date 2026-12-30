# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Derive viewer capabilities and quality from the existing repository records."""

import hashlib
import json
import lzma
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
MEASUREMENTS = ROOT.parent


def read_log(path):
    with lzma.open(path, 'rt') as stream:
        return stream.read()


def build(report):
    editorial_path = MEASUREMENTS / 'hash_algorithms.json'
    editorial = json.loads(editorial_path.read_text())['algorithms']
    by_name = {(entry['algo'], entry['bits']): entry for entry in editorial}
    bundles = sorted((MEASUREMENTS / 'data').glob('*.tgz'))
    measured = report._measured_from_bundles(bundles)
    tembo_path = MEASUREMENTS / 'tembo_quality_20261229/quality.json'
    tembo = json.loads(tembo_path.read_text())
    xor_path = MEASUREMENTS / 'tembo_reduction_20261229/quality/results.json'
    xor = json.loads(xor_path.read_text())
    candidate_path = ROOT / 'quality.json'
    candidates = json.loads(candidate_path.read_text())
    sources = [editorial_path, tembo_path, xor_path, candidate_path, ROOT / 'all_algorithms.json', *bundles]
    metadata = {}
    for entry in json.loads((ROOT / 'all_algorithms.json').read_text()):
        name, bits = entry['name'], entry['bits']
        base = {'rapid_inline': 'rapidhash', 'fambo_inline': 'fambo', 'siphash24': 'siphash',
                'tembo4_inline': 'tembo_4_4_X', 'tembo5_inline': 'tembo_5_4',
                'tembo7_inline': 'tembo_7_4_X'}.get(name, name)
        lookup = base.removesuffix('_128')
        quality = None
        extra_label = None
        if base.startswith('fambo_next'):
            item = candidates[base]
            quality = {'verdict': 'PASS', 'passed': item['passed'], 'total': item['total']}
            fields = {'seeded': 'yes', 'streaming': 'no', 'starlark': 'no', 'notice': 'none (in-house)'}
        elif base.startswith('tembo_'):
            fields = by_name[(re.sub(r'_(X|L|NL)$', '', base), 64)]
            if base.endswith('_X'):
                complete = next((row for row in xor['full'] if row['configuration'] == base), None)
                focused = next(row for row in xor['focused'] if row['configuration'] == base)
                row = complete or focused
                path = xor_path.parent / (row['log'] + '.xz')
                sources.append(path)
                text = read_log(path)
                if complete:
                    quality = report._parse_smhasher(text, row['returncode'])
                else:
                    quality = {'verdict': 'FAIL'}
                    extra_label = 'FAIL (focused screen)'
            elif base.endswith('_L'):
                quality = tembo['length_enabled'][base.removesuffix('_L')]
            elif base.endswith('_NL'):
                quality = tembo['length_disabled'][base.removesuffix('_NL')]
            else:
                quality = tembo['after'][base]
        else:
            key = (lookup, bits)
            fields = by_name.get(key)
            if fields is None and base == 'murmur3':
                # GetHash64 returns h1; the native-128 result does not qualify a
                # separate 64-bit output. Keep its recorded status unknown.
                fields = by_name[('murmur3', 128)]
            else:
                quality = measured.get(fields['smhasher']) if fields else None
            fields = fields or {}
        notice = fields.get('notice', '')
        if 'in-house' in notice:
            license_name = 'Apache-2.0'
        elif 'MIT' in notice:
            license_name = 'MIT'
        elif 'BSD-2' in notice:
            license_name = 'BSD-2-Clause'
        elif 'CC0' in notice:
            license_name = 'CC0-1.0'
        elif 'public domain' in notice:
            license_name = 'Public domain'
        else:
            license_name = None
        verdict = (quality or {}).get('verdict', '').lower()
        verdict = verdict if verdict in ('pass', 'fail') else 'unknown'
        score = None
        if quality and quality.get('passed') is not None and quality.get('total'):
            score = f"{quality['passed']}/{quality['total']}"
        metadata[name] = {
            'bits': bits, 'group': entry['group'], 'quality': verdict,
            'quality_label': extra_label or (f'{verdict.upper()} {score}' if score else verdict.capitalize()),
            'starlark': fields.get('starlark') == 'yes' if 'starlark' in fields else None,
            'streaming': fields.get('streaming', '').startswith('yes') if 'streaming' in fields else None,
            'streaming_note': '64-bit output' if fields.get('streaming') == 'yes (64)' else None,
            'constexpr': True if fields else None,
            'streaming_bits': 64 if fields.get('streaming', '').startswith('yes') else None,
            'seeded': fields.get('seeded', 'unknown'),
            'license': license_name,
            'notice_required': 'ship NOTICE' in notice if notice else None,
        }
    return metadata, {str(path.relative_to(MEASUREMENTS)): hashlib.sha256(path.read_bytes()).hexdigest()
                      for path in sorted(set(sources))}
