# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Validate complete Tembo5 captures, output preservation and combined metadata."""

import hashlib
import importlib.util
import json
import lzma
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('tembo5_report', ROOT / 'generate_report.py')
report = importlib.util.module_from_spec(spec)
spec.loader.exec_module(report)


class Tembo5ReportTest(unittest.TestCase):
    def test_full_primary_and_reversed_matrices(self):
        profiles = report.load_profiles()
        self.assertEqual(len(profiles), 6)
        self.assertEqual(len(report.MANIFEST['exact_sizes']), 137)
        for name, profile in profiles.items():
            self.assertEqual(len(profile['algorithms']), 10)
            self.assertEqual(sum(len(points) for workloads in profile['algorithms'].values() for points in workloads.values()), 1550)
            for workloads in profile['algorithms'].values():
                self.assertEqual([p['bytes'] for p in workloads['exact']], report.MANIFEST['exact_sizes'])
            self.assertEqual(profile['context']['seed_mode'], 'constant 5381')
            self.assertEqual(profile['context']['library_version'], '1.10.0')

    def test_current_source_and_cross_compiler_output_proof(self):
        hashes = []
        probe = lzma.decompress((ROOT / 'proofs/verify-layouts.cc.xz').read_bytes())
        for machine in report.MACHINES:
            entry = json.loads((ROOT / 'proofs' / ('verify-' + machine + '.json')).read_text())
            self.assertEqual(entry['inputs'], 787008)
            self.assertEqual(len(entry['checksums']), 7)
            self.assertEqual(set(entry['checksums'].values()), {'4c8340e14306fecc'})
            self.assertEqual(entry['probe_sha256'], hashlib.sha256(probe).hexdigest())
            for key in report.SOURCES:
                self.assertEqual(entry['sources'][key], hashlib.sha256((report.REPO / key).read_bytes()).hexdigest())
            hashes.append(entry['checksums'])
        self.assertTrue(all(row == hashes[0] for row in hashes))

    def test_assembly_matches_the_actual_benchmark_executables(self):
        for stem in ('screen', 'reverse'):
            for machine in report.MACHINES:
                name = stem + '-' + machine
                record = json.loads((ROOT / 'codegen' / (name + '.json')).read_text())
                provenance = json.loads((ROOT / 'captures' / (name + '.provenance.json')).read_text())
                self.assertEqual(record['binary_sha256'], provenance['binary_sha256'])
                self.assertEqual(hashlib.sha256((ROOT / 'codegen' / record['assembly_archive']).read_bytes()).hexdigest(), record['assembly_sha256'])
                self.assertEqual(len(record['functions']), 20)
                calls = {(row['algorithm'], row['workload']): row['core_calls'] for row in record['functions']}
                for workload in ('exact', 'mixed'):
                    self.assertEqual(len(calls['tembo5_outline_bulk', workload]), 1)
                    self.assertEqual(calls['tembo5_lean_short', workload], [])

    def test_combined_viewer_retains_widths_quality_and_notices(self):
        data = report.viewer_data(report.load_profiles(), complete=True)
        self.assertEqual(len(data['profiles']), 12)
        for name in ('xxh3_128', 'murmur3_128', 'siphash24', 'fambo_fuse_l102', 'tembo5_lean_short'):
            self.assertIn(name, data['algorithms'])
        self.assertEqual(data['algorithm_metadata']['xxh3_128']['bits'], 128)
        self.assertEqual(data['algorithm_metadata']['rapid_inline']['license'], 'MIT')
        self.assertTrue(data['algorithm_metadata']['rapid_inline']['notice_required'])
        self.assertEqual(data['algorithm_metadata']['fambo_fuse_l102']['quality_label'], 'PASS 188/188')
        self.assertIn('identical Tembo5', data['algorithm_metadata']['tembo5_lean_short']['quality_label'])
        for name, profile in data['profiles'].items():
            if name.startswith('fuse-'):
                self.assertNotIn('fambo_fuse_l001', profile['algorithms'])
                self.assertIn('fambo_fuse_l102', profile['algorithms'])


if __name__ == '__main__':
    unittest.main()
