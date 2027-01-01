# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Validate full observations, quality scope, output identities and finalizer assembly."""

import hashlib
import importlib.util
import json
import lzma
from pathlib import Path
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('fuse_report', ROOT / 'generate_report.py')
report = importlib.util.module_from_spec(spec)
spec.loader.exec_module(report)


class FuseReportTest(unittest.TestCase):
    def test_complete_measurement_matrices(self):
        profiles = report.profiles()
        self.assertEqual(len(profiles), 19)
        for name, profile in profiles.items():
            manifest = json.loads((ROOT / (name.split('-')[0] + '_benchmark.manifest.json')).read_text())
            self.assertEqual(set(profile['algorithms']), set(manifest['algorithms']))
            self.assertEqual(sum(len(points) for workloads in profile['algorithms'].values() for points in workloads.values()), manifest['cases'])
            for workloads in profile['algorithms'].values():
                self.assertEqual([point['bytes'] for point in workloads['exact']], manifest['exact_sizes'])
            self.assertEqual(profile['context']['seed_mode'], 'constant 5381')

    def test_quality_scope_and_current_sources(self):
        result = report.quality()
        full = [entry for entry in result.values() if entry['scope'] == 'full' and 'equivalent_to' not in entry]
        self.assertEqual(len(full), 15)
        self.assertEqual((result['fambo_fuse_d211s']['verdict'], result['fambo_fuse_d211s']['passed'], result['fambo_fuse_d211s']['total']), ('PASS', 188, 188))
        self.assertTrue(all(entry['total'] == 188 for entry in full))
        self.assertEqual(result['fambo_fuse_u1']['verification'], result['fambo_fuse']['verification'])
        self.assertEqual(result['fambo_fuse_d158s']['scope'], 'focused')
        self.assertEqual(result['fambo_fuse_d158s']['verdict'], 'FAIL')
        for directory in ROOT.glob('quality*'):
            if not directory.is_dir():
                continue
            provenance = json.loads((directory / 'provenance.json').read_text())
            self.assertEqual(provenance['smhasher_revision'], '6ab4343396fbe0f7a1c7ac4f01d0eb9acffe4202')
            plugin = lzma.decompress((directory / 'mbohash.cpp.xz').read_bytes())
            self.assertEqual(hashlib.sha256(plugin).hexdigest(), provenance['plugin_sha256'])
        with mock.patch.object(report.hashlib, 'sha256') as digest:
            digest.return_value.hexdigest.return_value = 'changed'
            with self.assertRaisesRegex(ValueError, 'snapshot digest mismatch'):
                report.quality()

    def test_cross_compiler_hash_values(self):
        records = [json.loads((ROOT / 'proofs' / ('verify-extended-' + machine + '.json')).read_text()) for machine in report.MACHINES]
        self.assertTrue(all(row['inputs'] == 787008 for row in records))
        self.assertTrue(all(row['checksums'] == records[0]['checksums'] for row in records))
        checksums = records[0]['checksums']
        self.assertEqual(len(checksums), 23)
        self.assertEqual(checksums['fambo_next6'], checksums['fambo_fuse_original'])
        self.assertEqual(checksums['fambo_fuse'], checksums['fambo_fuse_u1'])
        source = lzma.decompress((ROOT / 'proofs/verify-extended.cc.xz').read_bytes())
        self.assertTrue(all(hashlib.sha256(source).hexdigest() == row['probe_sha256'] for row in records))

    def test_codegen_is_bound_to_measured_executables(self):
        for stem in report.STEMS:
            for machine in report.MACHINES:
                name = stem + '-' + machine
                record = json.loads((ROOT / 'codegen' / (name + '.json')).read_text())
                provenance = json.loads((ROOT / 'captures' / (name + '.provenance.json')).read_text())
                self.assertEqual(record['binary_sha256'], provenance['binary_sha256'])
                archive = ROOT / 'codegen' / record['assembly_archive']
                self.assertEqual(hashlib.sha256(archive.read_bytes()).hexdigest(), record['assembly_sha256'])
                names = json.loads((ROOT / (stem + '_benchmark.algorithms.json')).read_text())
                self.assertEqual({(row['algorithm'], row['workload']) for row in record['functions']}, {(name, kind) for name in names for kind in ('exact', 'mixed')})
        for machine in report.MACHINES:
            record = json.loads((ROOT / 'codegen' / ('finalizer-' + machine + '.json')).read_text())
            expected = (4, 2) if machine == 'macos' else (2, 1)
            functions = record['functions']
            self.assertEqual(tuple(len(functions[name]['multiply_instructions']) for name in ('FamboOriginalFinal', 'FamboDomainFinal')), expected)

    def test_lean_hashes_match_across_compilers(self):
        records = [json.loads((ROOT / 'proofs' / ('verify-lean-proof-' + machine + '.json')).read_text()) for machine in report.MACHINES]
        probe = lzma.decompress((ROOT / 'proofs/verify-lean.cc.xz').read_bytes())
        for record in records:
            self.assertEqual(record['inputs'], 787008)
            self.assertEqual(len(record['checksums']), 31)
            self.assertEqual(record['checksums'], records[0]['checksums'])
            self.assertEqual(record['probe_sha256'], hashlib.sha256(probe).hexdigest())
        for machine in report.MACHINES:
            assembly = json.loads((ROOT / 'codegen' / ('lean-finalizer-' + machine + '.json')).read_text())
            functions = assembly['functions']
            self.assertEqual(len(functions['FamboLeanl102']['multiply_instructions']), 2 if machine == 'macos' else 1)
            if machine == 'macos':
                self.assertEqual(functions['FamboLeanl102']['instruction_lines'], 17)
                self.assertEqual(functions['FamboDomainFinal']['instruction_lines'], 27)

    def test_viewer_uses_actual_quality_and_notice_metadata(self):
        results = report.quality()
        names = ('fambo_fuse_d158s', 'fambo_fuse_d211s', 'fambo_fuse_original', 'rapid_inline')
        metadata = report.metadata(names, results)
        self.assertEqual(metadata['fambo_fuse_d158s']['quality'], 'fail')
        self.assertEqual(metadata['fambo_fuse_d158s']['quality_label'], 'FAIL · focused tests')
        self.assertEqual(metadata['fambo_fuse_d211s']['quality'], results['fambo_fuse_d211s']['verdict'].lower())
        self.assertEqual(metadata['rapid_inline']['license'], 'MIT')
        self.assertTrue(metadata['rapid_inline']['notice_required'])

    def test_heuristic_search_is_not_qualification(self):
        screens = json.loads((ROOT / 'proofs/screens.json').read_text())
        self.assertEqual(set(screens), {'coarse', 'mix-coarse', 'lean-coarse'})
        for name, screen in screens.items():
            self.assertEqual(screen['candidates'], 192 if name == 'lean-coarse' else 256)
            self.assertIn('not SMHasher', screen['purpose'])
            data = lzma.decompress((ROOT / 'proofs' / (name + '-macos.jsonl.xz')).read_bytes())
            self.assertEqual(hashlib.sha256(data).hexdigest(), screen['result_sha256'])
            self.assertEqual(len(data.splitlines()), screen['candidates'] + 1)


if __name__ == '__main__':
    unittest.main()
