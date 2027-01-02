# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Verify complete measurements, unchanged identities and actual loop evidence."""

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
spec = importlib.util.spec_from_file_location('tested_bulk_report', ROOT / 'generate_report.py')
report = importlib.util.module_from_spec(spec)
spec.loader.exec_module(report)


class BulkReportTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.profiles = report.load_profiles()

    def test_complete_screens_and_independent_dense_confirmation(self):
        self.assertEqual(len(self.profiles), 14)
        counts = {'screen': 17, 'split': 13, 'prepared': 13, 'confirmation': 6, 'reverse': 6}
        for study in report.studies():
            matrix = report.manifest(study['stem'])
            self.assertEqual(len(matrix['algorithms']), counts[study['stem']])
            for row in study['profiles']:
                profile = self.profiles[row['name']]
                self.assertEqual(profile['aggregation']['repetitions'], 11)
                self.assertEqual(profile['aggregation']['kept'], 7)
                self.assertEqual(profile['context']['library_version'], '1.10.0')
                self.assertEqual(profile['context']['library_build_type'], 'release')
                for workloads in profile['algorithms'].values():
                    self.assertEqual(len(workloads['short']), 9)
                    self.assertEqual(len(workloads['web']), 9)
        primary, reverse = report.manifest('confirmation'), report.manifest('reverse')
        self.assertEqual(primary['algorithms'], list(reversed(reverse['algorithms'])))
        self.assertEqual(primary['exact_sizes'], reverse['exact_sizes'])
        self.assertTrue(set(range(512, 4097, 64)) <= set(primary['exact_sizes']))
        for edge in (96, 192, 288, 384, 512, 576, 768, 864, 1024, 1152, 1536):
            self.assertTrue({edge - 1, edge, edge + 1} <= set(primary['exact_sizes']))

    def test_canonical_probes_preserve_all_thirty_implementations_on_every_target(self):
        source = lzma.decompress((ROOT / 'proofs/verify-all.cc.xz').read_bytes())
        files = sorted((ROOT / 'proofs').glob('verify-final-*.json'))
        self.assertEqual(len(files), 20)
        expected = None
        for path in files:
            record = json.loads(path.read_text())
            self.assertEqual(record['probe_sha256'], hashlib.sha256(source).hexdigest())
            self.assertEqual(record['inputs'], 787008)
            self.assertEqual(len(record['checksums']), 31)
            self.assertEqual(set(record['checksums'].values()), {'32987227c6837a25'})
            self.assertIn('-' + record['optimization'], record['command'])
            self.assertIn(report.targets.target_flag(record['target']), record['command'])
            for relative in ('bulk_loop.h', 'split_fold.h', 'prepared_loop.h'):
                key = 'mbo/hash/measurements/fambo_bulk_loop_20261231/' + relative
                self.assertEqual(record['sources'][key], hashlib.sha256((ROOT / relative).read_bytes()).hexdigest())
            if expected is None:
                expected = record['checksums']
            self.assertEqual(record['checksums'], expected)

    def test_assembly_is_from_each_timed_executable(self):
        for name in self.profiles:
            with self.subTest(profile=name):
                index = json.loads((ROOT / 'codegen' / (name + '.json')).read_text())
                provenance = json.loads((ROOT / 'captures' / (name + '.provenance.json')).read_text())
                self.assertEqual(index['binary_sha256'], provenance['binary_sha256'])
                self.assertEqual(len(index['functions']), 2 * len(self.profiles[name]['algorithms']))
                self.assertEqual(index['assembly_sha256'], hashlib.sha256(
                    (ROOT / 'codegen' / index['assembly_archive']).read_bytes()).hexdigest())

    def test_loop_counts_distinguish_instruction_cost_from_dependency_changes(self):
        rows = json.loads(lzma.decompress((ROOT / 'loop-regions.json.xz').read_bytes()))
        for profile, algorithm, expected in (
            ('screen-macos-apple-m5-o2', 'fambo_next6', (148, 24, 24)),
            ('screen-macos-apple-m5-o2', 'rapid_inline', (88, 14, 14)),
            ('screen-macos-apple-m5-o2', 'f6_borrow_u4', (147, 24, 24)),
            ('split-macos-apple-m5-o2', 'f6_split_e6', (148, 24, 24)),
            ('prepared-macos-apple-m5-o2', 'f6_ready_e4', (197, 24, 30)),
        ):
            row = next(row for row in rows if row['profile'] == profile and row['algorithm'] == algorithm)
            bulk = max(row['regions'], key=lambda region: (region['full_products'], region['instructions']))
            self.assertEqual(tuple(bulk[key] for key in ('instructions', 'full_products', 'memory_operations')), expected)

    def test_viewer_preserves_identity_metadata_and_all_sample_choices(self):
        html = (ROOT / 'visualizer.html').read_text()
        payload = re.search(r'<script[^>]+id="measurement-data"[^>]*>(.*?)</script>', html, re.DOTALL)[1]
        data = json.loads(gzip.decompress(base64.b64decode(payload)))
        self.assertEqual(len(data['profiles']), 14)
        self.assertEqual(len(data['algorithms']), 35)
        self.assertEqual(data['sample_choices'], ['3', '5', '7', '9', 'all'])
        self.assertEqual(data['default_profile'], 'confirmation-macos-apple-m5-o2')
        self.assertEqual(data['default_mode'], 'relative')
        self.assertEqual(data['default_baseline'], 'fambo_next6')
        self.assertEqual(data['profile_groups'], [{'label': 'Physical machine / compiler',
            'profiles': ['screen-macos-apple-m1-o2']}])
        self.assertEqual(set(data['measurement_sets']), {'screen', 'split', 'prepared', 'confirmation', 'reverse'})
        self.assertIn('id="architecture"', html)
        self.assertIn('id="measurement_set"', html)
        self.assertEqual(data['complete_viewer_path'], '../hash_all_20261231/visualizer.html')
        self.assertEqual(data['local_complete_viewer_path'], '../hash_all_20261231/visualizer.html')
        for name, profile in data['profiles'].items():
            self.assertEqual(profile['selector_label'], 'M5 Pro / Clang 23.1.5')
            self.assertEqual(profile['profile_family'], 'screen-macos-apple-m1-o2')
            self.assertEqual(profile['measurement_set'], name.split('-')[0])
            self.assertEqual(data['complete_profile_map'][name],
                'dense-macos-' + profile['architecture'] + '-' + profile['optimization'].lower())
        for name, meta in data['algorithm_metadata'].items():
            if name.startswith('f6_'):
                self.assertEqual(meta['quality'], 'pass')
                self.assertFalse(meta['starlark'])
                self.assertEqual(meta['license'], 'Apache-2.0')
                self.assertIn('identical Next6', meta['quality_label'])
        self.assertEqual(data['algorithm_metadata']['rapid_inline']['license'], 'MIT')
        self.assertTrue(data['algorithm_metadata']['rapid_inline']['notice_required'])
        self.assertLess(len(html.encode()), 500 * 1024)


if __name__ == '__main__':
    unittest.main()
