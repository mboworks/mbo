# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Verify bounded offline measurement files and complete source round trips."""

import copy
import importlib.util
import json
from pathlib import Path
import random
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


external = module('tested_external_storage', ROOT / 'external_viewer.py')
viewer = module('tested_external_html', ROOT.parent / 'fambo_search_20261230/viewer_report.py')


class ExternalViewerTest(unittest.TestCase):
    def test_split_data_round_trips_every_algorithm_and_point(self):
        rng = random.Random(5381)
        profile = {'label': 'Fixture', 'revision': 'fixture', 'measured': '2027-01-01',
            'architecture': 'apple-m5', 'optimization': 'O2', 'measurement_set': 'dense',
            'aggregation': {'repetitions': 11, 'kept': 7},
            'algorithms': {f'algorithm{index}': {'exact': [
                {'bytes': size, 'cpu_ns': rng.random() + 1, 'gib_per_second': rng.random() + 1}
                for size in range(1, 25)]} for index in range(18)}}
        data = {'profiles': {'fixture': profile}, 'algorithms': list(profile['algorithms'])}
        original = copy.deepcopy(data)
        previous_limit = external.LIMIT
        external.LIMIT = 4096
        try:
            with tempfile.TemporaryDirectory() as temporary:
                directory = Path(temporary)
                catalog = external.write(data, directory, viewer.html)
                self.assertEqual(data, original)
                self.assertGreater(len(catalog['profiles']['fixture']['external_data']), 1)
                restored = external.read(directory / 'visualizer.html')
                self.assertEqual(restored['profiles'], original['profiles'])
                files = json.loads((directory / 'viewer-files.json').read_text())
                for filename, digest in files.items():
                    path = directory / filename
                    self.assertLess(path.stat().st_size, 4096)
                    self.assertEqual(external.hashlib.sha256(path.read_bytes()).hexdigest(), digest)
                obsolete = directory / ('measurements-' + '0' * 64 + '.data.js')
                obsolete.write_text('obsolete generated data')
                external.write(data, directory, viewer.html)
                self.assertFalse(obsolete.exists())
        finally:
            external.LIMIT = previous_limit

    def test_a_single_oversized_algorithm_is_rejected(self):
        previous_limit = external.LIMIT
        external.LIMIT = 32
        try:
            with tempfile.TemporaryDirectory() as temporary:
                with self.assertRaisesRegex(ValueError, 'single algorithm'):
                    external.write({'profiles': {'fixture': {'algorithms': {'one': {'exact': []}}}}},
                        Path(temporary), viewer.html)
        finally:
            external.LIMIT = previous_limit

    def test_missing_side_file_is_reported_instead_of_dropping_its_algorithms(self):
        data = {'profiles': {'fixture': {'algorithms': {'one': {'exact': []}}}}}
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            catalog = external.write(data, directory, viewer.html)
            part = catalog['profiles']['fixture']['external_data'][0]
            (directory / part['file']).unlink()
            with self.assertRaises(FileNotFoundError):
                external.read(directory / 'visualizer.html')


if __name__ == '__main__':
    unittest.main()
