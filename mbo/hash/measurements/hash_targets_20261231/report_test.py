# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Verify the explicit compiler-target matrix and its implementation evidence."""

import base64
import gzip
import hashlib
import importlib.util
import json
import lzma
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('tested_target_report', ROOT / 'generate_report.py')
report = importlib.util.module_from_spec(spec)
spec.loader.exec_module(report)


class TargetReportTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.profiles = report.load_profiles()

    def test_all_twenty_explicit_configurations_are_complete(self):
        configurations = list(report.configurations())
        self.assertEqual(len(configurations), 20)
        self.assertEqual(len(self.profiles), 20)
        self.assertEqual(report.target_flag('x86-64-v1'), '-march=x86-64')
        for machine, target, optimization in configurations:
            name = report.profile_id(machine, target, optimization)
            profile = self.profiles[name]
            self.assertEqual(profile['architecture'], target)
            self.assertEqual(profile['optimization'], optimization)
            self.assertEqual(len(profile['algorithms']), 59)
            self.assertEqual(profile['aggregation']['repetitions'], 11)
            self.assertEqual(profile['aggregation']['kept'], 7)
            for algorithm in ('rapidhash', 'rapid_inline', 'jumbo', 'xxh3_128', 'murmur3_128'):
                self.assertEqual(len(profile['algorithms'][algorithm]['exact']), 72)
                self.assertEqual(len(profile['algorithms'][algorithm]['short']), 9)
                self.assertEqual(len(profile['algorithms'][algorithm]['web']), 9)

    def test_disassembly_belongs_to_each_measured_executable(self):
        matrix = report.fresh.manifest('registry')
        for name in self.profiles:
            with self.subTest(profile=name):
                record = json.loads((ROOT / 'codegen' / (name + '.json')).read_text())
                provenance = json.loads((ROOT / 'captures' / (name + '.provenance.json')).read_text())
                self.assertEqual(record['binary_sha256'], provenance['binary_sha256'])
                self.assertEqual(len(record['functions']), len(matrix['algorithms']) * 2)
                self.assertEqual(record['assembly_sha256'], hashlib.sha256(
                    (ROOT / 'codegen' / record['assembly_archive']).read_bytes()).hexdigest())
                native = {'jumbo', 'xxh3_128', 'murmur3_128'}
                self.assertEqual(sum(row['algorithm'] in native for row in record['functions']), 6)

    def test_registry_values_match_across_all_targets_and_optimization_levels(self):
        probe = lzma.decompress((ROOT / 'proofs/verify-registry.cc.xz').read_bytes())
        expected = None
        for name in self.profiles:
            record = json.loads((ROOT / 'proofs' / ('verify-' + name + '.json')).read_text())
            self.assertEqual(record['inputs_per_algorithm'], 20)
            self.assertEqual(record['probe_sha256'], hashlib.sha256(probe).hexdigest())
            self.assertEqual(len(record['checksums']), 59)
            if expected is None:
                expected = record['checksums']
            self.assertEqual(record['checksums'], expected)
            for equivalent in (
                ('fambo', 'fambo_api', 'fambo_inline'),
                ('fambo_next6', 'fambo6_u1'),
                ('fambo_next7', 'fambo7_u1'),
                ('fambo_next5_u1', 'fambo_next5_u4'),
                ('tembo_4_4_X', 'tembo4_inline'),
                ('tembo_7_4_X', 'tembo7_inline'),
                ('tembo_5_4', 'tembo5_inline', 'tembo5_flat_u1', 'tembo5_lean_short',
                 'tembo5_end_bulk', 'tembo5_end_large', 'tembo5_preload_final', 'tembo5_outline_bulk'),
            ):
                self.assertEqual(len({tuple(record['checksums'][name]) for name in equivalent}), 1)

    def test_page_catalogs_preserve_every_target_and_every_metric(self):
        data = report.viewer_data(self.profiles)
        self.assertEqual(len(data['profiles']), 20)
        self.assertEqual(data['sample_choices'], ['3', '5', '7', '9', 'all'])
        self.assertEqual(set(data['architecture_labels']), {'apple-m1', 'apple-m5',
            'x86-64-v1', 'x86-64-v2', 'x86-64-v3', 'x86-64-v4'})
        self.assertEqual(data['algorithm_metadata']['siphash24']['license'], 'CC0-1.0')
        self.assertTrue(data['algorithm_metadata']['siphash24']['streaming'])
        self.assertTrue(data['algorithm_metadata']['rapid_inline']['notice_required'])
        self.assertEqual(len(data['profile_groups'][0]['profiles']), 3)
        pages = report.viewer_shards(data)
        self.assertEqual(set(pages), {'visualizer.html', 'advanced.html', 'v3.html', 'v4.html'})
        seen = set()
        for filename, text in pages.items():
            self.assertLess(len(text.encode()), 500 * 1024)
            self.assertIn('id="architecture"', text)
            self.assertNotIn('__DATA__', text)
            payload = re.search(r'<script[^>]+id="measurement-data"[^>]*>(.*?)</script>', text, re.DOTALL)[1]
            decoded = json.loads(gzip.decompress(base64.b64decode(payload)))
            self.assertEqual(set(decoded['profiles']), set(self.profiles))
            self.assertFalse(decoded['profiles'][decoded['default_profile']].get('deferred'))
            for name, profile in decoded['profiles'].items():
                self.assertEqual(set(profile['algorithms']), set(data['algorithms']))
                self.assertIn(decoded['profile_routes'][name], pages)
                if not profile.get('deferred'):
                    self.assertNotIn(name, seen)
                    seen.add(name)
                    self.assertEqual(decoded['profile_routes'][name], filename)
                    self.assertEqual(profile['sample_encoding'], report.fresh.payload.FORMAT)
        self.assertEqual(seen, set(self.profiles))


if __name__ == '__main__':
    unittest.main()
