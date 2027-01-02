# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Verify every exported CSV coordinate and statistic against retained summaries."""

import csv
import hashlib
import importlib.util
import io
import json
import lzma
import os
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location('csv_dense_report', ROOT / 'generate_report.py')
REPORT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(REPORT)


class CSVArtifactTest(unittest.TestCase):
    def test_all_csv_parts_match_every_recorded_summary_value(self):
        summaries = json.loads((ROOT / 'summaries/index.json').read_text())
        index = json.loads((ROOT / 'csv-index.json').read_text())
        widths = json.loads((ROOT / 'dense_benchmark.manifest.json').read_text())['bits']
        self.assertEqual(set(summaries), set(index))
        machine = os.environ.get('MBO_HASH_CSV_MACHINE')
        if machine:
            self.assertIn(machine, REPORT.summary.MACHINES)
            index = {name: parts for name, parts in index.items()
                if REPORT.summary.PROFILE.fullmatch(name)['machine'] == machine}
            self.assertTrue(index, 'no captured profiles for requested compiler')
        for name, parts in index.items():
            with self.subTest(profile=name):
                profile = REPORT.summary.read_profile(ROOT / 'summaries', summaries[name])
                expected = {(algorithm, workload, point['bytes']): point
                    for algorithm, workloads in profile['algorithms'].items()
                    for workload, points in workloads.items() for point in points}
                expected_count = len(expected)
                self.assertEqual(expected_count, sum(part['rows'] for part in parts))
                self.assertEqual({part['file'] for part in parts},
                    {path.name for path in ROOT.glob(name + '-data-*.csv.xz')})
                for part in parts:
                    packed = (ROOT / part['file']).read_bytes()
                    self.assertEqual(hashlib.sha256(packed).hexdigest(), part['sha256'])
                    raw = lzma.decompress(packed)
                    self.assertEqual(hashlib.sha256(raw).hexdigest(), part['uncompressed_sha256'])
                    reader = csv.DictReader(io.StringIO(raw.decode(), newline=''))
                    self.assertEqual(reader.fieldnames, ['algorithm', 'bits', 'workload', *REPORT.FIELDS])
                    rows = 0
                    for row in reader:
                        rows += 1
                        key = (row['algorithm'], row['workload'], int(row['bytes']))
                        point = expected.pop(key, None)
                        self.assertIsNotNone(point, 'duplicate or unexpected coordinate: ' + str(key))
                        self.assertEqual(int(row['bits']), widths[row['algorithm']])
                        self.assertEqual({field: float(row[field]) for field in REPORT.FIELDS},
                            {field: point[field] for field in REPORT.FIELDS})
                    self.assertEqual(rows, part['rows'])
                self.assertEqual(expected, {}, 'CSV parts omit recorded coordinates')


if __name__ == '__main__':
    unittest.main()
