# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Validate complete observations, actual-source qualification and code generation."""

import hashlib
import importlib.util
import json
import lzma
from pathlib import Path
import re
import subprocess
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('layout_report', ROOT / 'generate_report.py')
report = importlib.util.module_from_spec(spec)
spec.loader.exec_module(report)


class LayoutReportTest(unittest.TestCase):
    def test_complete_matrices_preserve_all_sizes_and_seed_controls(self):
        profiles, index = report.load_profiles()
        self.assertEqual(len(profiles), 24)
        self.assertEqual(sum(entry['phase'] == 'confirmation' for entry in index.values()), 12)
        for name, profile in profiles.items():
            with self.subTest(profile=name):
                expected = report.manifest(index[name]['registry'])
                self.assertEqual(set(profile['algorithms']), set(expected['algorithms']))
                self.assertEqual(sum(len(points) for workloads in profile['algorithms'].values()
                                     for points in workloads.values()), expected['cases'])
                for workloads in profile['algorithms'].values():
                    self.assertEqual([point['bytes'] for point in workloads['exact']], expected['exact_sizes'])
                if index[name]['phase'] == 'confirmation':
                    self.assertEqual(len(profile['algorithms']), 12)
                    self.assertEqual(profile['context']['seed_mode'], 'constant 0' if name.endswith('-zero') else
                                     'opaque runtime 5381' if name.endswith('-runtime') else 'constant 5381')

    def test_new_values_have_actual_source_full_qualification(self):
        results = report.qualification()
        for row in results.values():
            self.assertEqual((row['verdict'], row['passed'], row['total']), ('PASS', 188, 188))
        self.assertEqual(results['fambo_next5_u1']['verification'], results['fambo_next5_u4']['verification'])
        provenance = json.loads((ROOT / 'quality/provenance.json').read_text())
        self.assertEqual(provenance['smhasher_revision'], '6ab4343396fbe0f7a1c7ac4f01d0eb9acffe4202')
        plugin = lzma.decompress((ROOT / 'quality/mbohash.cpp.xz').read_bytes())
        self.assertEqual(hashlib.sha256(plugin).hexdigest(), provenance['plugin_sha256'])
        current = report.current_sources()
        changed = {**current, 'mbo/hash/hash_tembo.h': 'changed'}
        with mock.patch.object(report, 'current_sources', return_value=changed):
            with self.assertRaisesRegex(ValueError, 'differs from full quality source'):
                report.qualification()

    def test_differential_campaigns_bind_current_source_and_compilers(self):
        evidence = json.loads((ROOT / 'proofs/index.json').read_text())
        self.assertEqual(set(evidence), {'original', 'masked', 'family_xor'})
        for kind, expected in (('original', 13376704), ('masked', 18883968), ('family_xor', 983920)):
            self.assertEqual(set(evidence[kind]), set(report.MACHINES))
            checksums = set()
            for record in evidence[kind].values():
                self.assertEqual(record['comparisons'], expected)
                checksums.add(record['checksum'])
                source = ROOT / 'proofs' / record['probe_archive']
                self.assertEqual(hashlib.sha256(lzma.decompress(source.read_bytes())).hexdigest(), record['probe_sha256'])
                snapshot = ROOT / 'proofs' / record['source_snapshot']
                self.assertEqual(hashlib.sha256(snapshot.read_bytes()).hexdigest(), record['source_snapshot_sha256'])
                files = json.loads(lzma.decompress(snapshot.read_bytes()))
                for key, digest in record['sources'].items():
                    if key.endswith('.h'):
                        self.assertEqual(hashlib.sha256(files[key].encode()).hexdigest(), digest)
            self.assertEqual(len(checksums), 1)
        for record in evidence['masked'].values():
            self.assertEqual(record['checksum'], '740a13266a75608d')
            self.assertEqual({key: record['sources'][key] for key in report.SOURCE_KEYS}, report.current_sources())

    def test_actual_facades_inline_in_exact_and_mixed_functions(self):
        for machine in report.MACHINES:
            for prefix in ('family_api-' + machine, machine + '-generic'):
                record = json.loads((ROOT / 'codegen' / (prefix + '.json')).read_text())
                provenance = json.loads((ROOT / 'captures' / (prefix + '.provenance.json')).read_text())
                self.assertEqual(record['binary_sha256'], provenance['binary_sha256'])
                self.assertEqual(hashlib.sha256((ROOT / 'codegen' / record['assembly_archive']).read_bytes()).hexdigest(), record['assembly_sha256'])
                self.assertEqual(record['tool_sha256'], hashlib.sha256((ROOT / 'capture_codegen.py').read_bytes()).hexdigest())
                calls = {(row['algorithm'], row['workload']): row['core_calls'] for row in record['functions']}
                algorithms = [f'tembo{lane}_api' for lane, _, _ in report.FAMILY] if prefix.startswith('family_api-') else ['tembo5_api', 'fambo_api', 'rapid_inline']
                for name in algorithms:
                    for workload in ('exact', 'mixed'):
                        self.assertEqual(calls[name, workload], [])
                if machine == 'macos':
                    for workload in ('exact', 'mixed'):
                        self.assertEqual(len(calls['tembo5_old_facade', workload]), 1)

    def test_bounded_compiled_registry(self):
        binary = ROOT / 'layout_fixed_benchmark'
        if not binary.exists():
            binary = ROOT.parents[3] / 'bazel-bin/mbo/hash/measurements/fambo_tembo_layout_20261231/layout_fixed_benchmark'
        output = subprocess.check_output([str(binary), '--benchmark_list_tests=true'], text=True)
        cases = [line for line in output.splitlines() if line.startswith('BmHash64')]
        expected = report.manifest()
        self.assertEqual(len(cases), expected['cases'])
        self.assertEqual({re.search(r'<([^>]+)>', line)[1] for line in cases}, set(expected['algorithms']))
        self.assertNotIn('rapidhash', (ROOT / 'README.md').read_text().lower())

    def test_matched_linux_benchmark_library_has_cached_source_provenance(self):
        provenance = json.loads((ROOT / 'dependencies/benchmark-1.10.0-provenance.json').read_text())
        archive = lzma.decompress((ROOT / 'dependencies/benchmark-1.10.0-source.tar.xz').read_bytes())
        self.assertEqual(hashlib.sha256(archive).hexdigest(), provenance['source_archive_sha256'])
        for machine in ('linux-gcc', 'linux-clang'):
            for mode in report.MODES:
                capture = json.loads((ROOT / 'captures' / (machine + '-' + mode + '.provenance.json')).read_text())
                self.assertEqual(set(capture['link_inputs'].values()), {provenance['library_sha256']})


if __name__ == '__main__':
    unittest.main()
