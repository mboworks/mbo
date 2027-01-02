# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Verify averaging semantics and lossless high-precision summary storage."""

import importlib.util
import math
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('tested_dual_summary', ROOT / 'summarize.py')
summary = importlib.util.module_from_spec(spec)
spec.loader.exec_module(summary)


class SummaryTest(unittest.TestCase):
    def test_every_selectable_mean_uses_the_correct_end_of_its_samples(self):
        values = [(index, (12 - index) * 1024 ** 3) for index in range(1, 12)]
        result = summary.statistics_for(list(reversed(values)))
        self.assertEqual(result['cpu_ns'], 4)
        self.assertEqual(result['gib_per_second'], 8)
        for count, cpu, rate in ((3, 2, 10), (5, 3, 9), (7, 4, 8), (9, 5, 7)):
            self.assertEqual(result[f'cpu_best{count}_ns'], cpu)
            self.assertEqual(result[f'gib_best{count}_per_second'], rate)
        self.assertEqual(result['mean_cpu_ns'], 6)
        self.assertEqual(result['median_cpu_ns'], 6)
        self.assertEqual(result['mean_gib_per_second'], 6)
        self.assertEqual(result['median_gib_per_second'], 6)
        self.assertAlmostEqual(result['cpu_cv'], math.sqrt(11) / 6, places=8)

    def test_summary_parts_round_trip_without_rounding_or_missing_algorithms(self):
        point = {'bytes': 16, **summary.statistics_for([(index / 7, index * 1024 ** 3) for index in range(1, 12)])}
        profile = {'label': 'Fixture', 'capture_provenance_sha256': 'a' * 64,
            'algorithms': {f'algorithm{index}': {'exact': [point], 'short': [point], 'web': [point]} for index in range(29)}}
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            records = summary.write_profile(directory, 'fixture', profile)
            self.assertEqual(len(records), 3)
            self.assertEqual(summary.read_profile(directory, records), profile)
            for record in records:
                self.assertLess((directory / record['file']).stat().st_size, 500 * 1024)
            records[0]['sha256'] = '0' * 64
            with self.assertRaisesRegex(ValueError, 'checksum'):
                summary.read_profile(directory, records)

    def test_duplicate_algorithm_parts_are_rejected(self):
        profile = {'label': 'Fixture', 'algorithms': {'same': {'exact': []}}}
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            records = summary.write_profile(directory, 'fixture', profile)
            with self.assertRaisesRegex(ValueError, 'duplicate'):
                summary.read_profile(directory, records + records)

    def test_profile_names_distinguish_targets_optimization_and_repeated_runs(self):
        for name in ('dense-macos-apple-m5-o3', 'confirmation-linux-gcc-x86-64-v4-o2',
                     'repeat-linux-clang-x86-64-v4-o2'):
            self.assertIsNotNone(summary.PROFILE.fullmatch(name))
        self.assertIsNone(summary.PROFILE.fullmatch('dense-linux-clang-x86-64-v5-o3'))


if __name__ == '__main__':
    unittest.main()
