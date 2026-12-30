# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Check retained qualification, bounded benchmark coverage and reproducible outputs."""

import hashlib
import importlib.util
import json
import lzma
from pathlib import Path
import re
import subprocess
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('finalist_report', ROOT / 'generate_report.py')
report = importlib.util.module_from_spec(spec)
spec.loader.exec_module(report)


class FamboFinalistReportTest(unittest.TestCase):
    def test_confirmation_matrices_and_qualification_match(self):
        profiles = report.load_profiles()
        self.assertEqual(len(profiles), 12)
        for name, profile in profiles.items():
            with self.subTest(profile=name):
                self.assertEqual(set(profile['algorithms']), set(report.ALGORITHMS))
                self.assertEqual(sum(len(points) for workloads in profile['algorithms'].values()
                                     for points in workloads.values()), 1080)
                exact = profile['algorithms']['rapid_inline']['exact']
                self.assertEqual((exact[0]['bytes'], exact[-1]['bytes'], len(exact)), (1, 1048576, 72))
        qualified = report.quality()
        for name in report.CANDIDATES:
            self.assertEqual((qualified[name]['verdict'], qualified[name]['passed'], qualified[name]['total']),
                             ('PASS', 188, 188))

    def test_compiled_registry_and_case_count(self):
        binary = ROOT / 'fambo_finalist_fixed_benchmark'
        if not binary.exists():
            binary = ROOT.parents[3] / 'bazel-bin/mbo/hash/measurements/fambo_finalists_20261230/fambo_finalist_fixed_benchmark'
        output = subprocess.check_output([str(binary), '--benchmark_list_tests=true'], text=True)
        cases = [line for line in output.splitlines() if line.startswith('BmHash')]
        self.assertEqual(len(cases), 1080)
        self.assertEqual({re.search(r'<([^>]+)>', line)[1] for line in cases}, set(report.ALGORITHMS))

    def test_output_equivalence_proofs_are_cross_compiler(self):
        evidence = json.loads((ROOT / 'proofs/index.json').read_text())
        self.assertEqual(set(evidence), {'macos', 'linux-gcc', 'linux-clang'})
        for entry in evidence.values():
            self.assertEqual(entry['comparisons'], 2097664)
            self.assertEqual(entry['checksum'], 'f0e856d0848108c1')
            self.assertEqual(entry['bulk8_checksum'], '551ce0c507840ccc')
            self.assertEqual(entry['bulk12_checksum'], 'd433d4bc28ab7c4a')
        for entry in json.loads((ROOT / 'proofs/sources.json').read_text()):
            self.assertEqual(hashlib.sha256((ROOT / 'proofs' / entry['file']).read_bytes()).hexdigest(), entry['sha256'])
            with lzma.open(ROOT / 'proofs' / entry['file'], 'rb') as stream:
                self.assertEqual(hashlib.sha256(stream.read()).hexdigest(), entry['source_sha256'])

    def test_changed_sources_and_equivalence_evidence_are_rejected(self):
        original = json.loads((ROOT / 'proofs/index.json').read_text())
        qualified = original['macos']['candidate_sources']
        keys = tuple(qualified)
        repo = ROOT.parents[3]
        with tempfile.TemporaryDirectory() as directory:
            checkout = Path(directory)
            for key in keys:
                destination = checkout / key
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes((repo / key).read_bytes())
            cloned_root = checkout / ROOT.relative_to(repo)
            (cloned_root / 'proofs').mkdir()
            for name in ('index.json', 'current-index.json', 'verify-layouts.cc.xz'):
                (cloned_root / 'proofs' / name).write_bytes((ROOT / 'proofs' / name).read_bytes())
            with mock.patch.object(report, 'ROOT', cloned_root):
                report.validate_current_sources(qualified, keys)
                header = cloned_root / 'fambo_finalist.h'
                expected = header.read_bytes()
                header.write_bytes(expected + b'// unverified change\n')
                with self.assertRaisesRegex(ValueError, 'current candidate differs'):
                    report.validate_current_sources(qualified, keys)
                header.write_bytes(expected)
                path = cloned_root / 'proofs/current-index.json'
                evidence = json.loads(path.read_text())
                evidence['linux-gcc']['checksum'] = 'changed'
                path.write_text(json.dumps(evidence))
                with self.assertRaisesRegex(ValueError, 'current candidate differs'):
                    report.validate_current_sources(qualified, keys)

    def test_actual_api_and_reference_entries_inline(self):
        for profile in report.PRIMARY:
            with self.subTest(profile=profile):
                record = json.loads((ROOT / 'codegen' / (profile + '.json')).read_text())
                provenance = json.loads((ROOT / 'captures' / (profile + '.provenance.json')).read_text())
                self.assertEqual(record['binary_sha256'], provenance['binary_sha256'])
                self.assertEqual(hashlib.sha256((ROOT / 'codegen' / record['assembly_archive']).read_bytes()).hexdigest(),
                                 record['assembly_sha256'])
                calls = {row['algorithm']: row['core_calls'] for row in record['functions']}
                for name in ('fambo_api', 'fambo_inline', 'rapid_inline', *report.CANDIDATES):
                    self.assertEqual(calls[name], [])
                if profile == 'macos-generic':
                    self.assertEqual(len(calls['fambo_facade_control']), 1)

    def test_generated_artifacts_are_current(self):
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory)
            report.generate(destination)
            for path in destination.iterdir():
                with self.subTest(file=path.name):
                    self.assertEqual(path.read_bytes(), (ROOT / path.name).read_bytes())
                    self.assertLess(path.stat().st_size, 500 * 1024)
            self.assertNotIn('rapidhash', (destination / 'README.md').read_text().lower())
            self.assertEqual(len(list(destination.glob('*.svg'))), 24)


if __name__ == '__main__':
    unittest.main()
