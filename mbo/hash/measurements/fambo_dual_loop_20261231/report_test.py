# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Validate the complete matrix, fixed identities and same-executable confirmations."""

import hashlib
import importlib.util
import json
import lzma
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('tested_dual_report', ROOT / 'generate_report.py')
report = importlib.util.module_from_spec(spec)
spec.loader.exec_module(report)


class DenseReportTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = json.loads((ROOT / 'summaries/index.json').read_text())

    def test_all_requested_profiles_and_every_coordinate_are_present(self):
        self.assertEqual(set(self.index), set(report.expected_profiles()))
        self.assertEqual(len(self.index), 29)
        csv_index = json.loads((ROOT / 'csv-index.json').read_text())
        logs = {machine: json.loads((ROOT / 'runners' / (machine + '-logs.json')).read_text())
            for machine in ('macos', 'linux')}
        total_observations = 0
        for name, parts in self.index.items():
            profile = report.summary.read_profile(ROOT / 'summaries', parts)
            phase = report.summary.PROFILE.fullmatch(name)['phase']
            manifest = json.loads((ROOT / (phase + '_benchmark.manifest.json')).read_text())
            self.assertEqual(set(profile['algorithms']), set(manifest['algorithms']))
            self.assertEqual(len(profile['algorithms']), 119 if phase == 'dense' else len(manifest['algorithms']))
            self.assertEqual(profile['minimum_sample_seconds'], 0.001 if phase == 'dense' else 0.005)
            self.assertEqual(profile['aggregation']['repetitions'], 11)
            self.assertEqual(profile['aggregation']['kept'], 7)
            self.assertEqual(sum(record['rows'] for record in csv_index[name]), manifest['cases'])
            for workloads in profile['algorithms'].values():
                self.assertEqual([point['bytes'] for point in workloads['exact']], manifest['exact_sizes'])
                self.assertEqual(len(workloads['exact']), 459)
                self.assertEqual(len(workloads['short']), 9)
                self.assertEqual(len(workloads['web']), 9)
            provenance = ROOT / 'captures' / (name + '.provenance.json')
            self.assertEqual(profile['capture_provenance_sha256'], report.summary.sha(provenance))
            machine = 'macos' if '-macos-' in name else 'linux'
            self.assertIn('captures/' + name + '.log', logs[machine])
            if phase == 'dense':
                total_observations += manifest['cases'] * 11
        self.assertEqual(total_observations, 12487860)

    def test_all_sixty_implementations_preserve_their_own_identity(self):
        probe = ROOT / 'verify-all.cc.in'
        if not probe.exists():
            probe = ROOT / 'verify-all.cc'
        records = sorted((ROOT / 'proofs').glob('verify-dense-*.json'))
        self.assertEqual(len(records), 20)
        for path in records:
            record = json.loads(path.read_text())
            self.assertEqual(record['inputs'], 787008)
            self.assertEqual(record['probe_sha256'], report.summary.sha(probe))
            self.assertEqual(len(record['checksums']), 62)
            self.assertEqual({value for name, value in record['checksums'].items() if name.startswith('f6_')}, {'32987227c6837a25'})
            self.assertEqual({value for name, value in record['checksums'].items() if name.startswith('f7_')}, {'d4ef193d07f1c4bc'})
            for header in ('bulk_loop.h', 'split_fold.h', 'prepared_loop.h'):
                relative = 'mbo/hash/measurements/fambo_dual_loop_20261231/' + header
                self.assertEqual(record['sources'][relative], report.summary.sha(ROOT / header))

    def test_raw_archives_source_snapshots_and_log_parts_match_their_checksums(self):
        for name in self.index:
            provenance = json.loads((ROOT / 'captures' / (name + '.provenance.json')).read_text())
            self.assertTrue(provenance.get('completed'))
            for archive in provenance['archives']:
                self.assertEqual(report.summary.sha(ROOT / 'captures' / archive['file']), archive['sha256'])
            with lzma.open(ROOT / 'captures' / provenance['source_archive'], 'rt') as stream:
                sources = json.load(stream)
            self.assertEqual({path: hashlib.sha256(text.encode()).hexdigest() for path, text in sources.items()},
                provenance['sources'])
        for path in (ROOT / 'runners').glob('*-logs.json'):
            for record in json.loads(path.read_text()).values():
                packed = hashlib.sha256()
                for part in record['parts']:
                    content = (ROOT / 'runners' / part['file']).read_bytes()
                    self.assertEqual(len(content), part['bytes'])
                    self.assertEqual(hashlib.sha256(content).hexdigest(), part['sha256'])
                    packed.update(content)
                self.assertEqual(packed.hexdigest(), record['compressed_sha256'])

    def test_longer_confirmations_reuse_the_exact_sweep_executable(self):
        finalists = json.loads((ROOT / 'finalists.json').read_text())
        self.assertLessEqual(len(finalists['algorithms']), 20)
        self.assertTrue(set(report.selection.PRESPECIFIED) <= set(finalists['algorithms']))
        for name in self.index:
            match = report.summary.PROFILE.fullmatch(name)
            if match['phase'] == 'dense':
                continue
            base = 'dense-' + match['machine'] + '-' + match['target'] + '-' + match['optimization']
            current = json.loads((ROOT / 'captures' / (name + '.provenance.json')).read_text())
            original = json.loads((ROOT / 'captures' / (base + '.provenance.json')).read_text())
            self.assertEqual(current['binary_sha256'], original['binary_sha256'])
            self.assertEqual(current['compile_command'], original['compile_command'])
            self.assertEqual(current['compiler_sha256'], original['compiler_sha256'])
            self.assertEqual(current['link_inputs'], original['link_inputs'])
            self.assertIn('--benchmark_min_time=0.005s', current['benchmark_command'])
            self.assertTrue(any(arg.startswith('--benchmark_filter=') for arg in current['benchmark_command']))
            for command in (current['compile_command'], original['compile_command']):
                self.assertEqual(sum(arg.startswith(('-march=', '-mcpu=')) for arg in command), 1)

    def test_every_assembly_index_binds_the_measured_binary_and_its_entrypoints(self):
        checked = set()
        for name, parts in self.index.items():
            profile = report.summary.read_profile(ROOT / 'summaries', parts)
            index = json.loads((ROOT / 'codegen' / (name + '.json')).read_text())
            self.assertEqual(index['binary_sha256'], profile['binary_sha256'])
            self.assertEqual({(entry['algorithm'], entry['workload']) for entry in index['functions']},
                {(algorithm, workload) for algorithm in profile['algorithms'] for workload in ('exact', 'mixed')})
            archives = tuple(part['file'] for part in index['assembly_archives'])
            if archives in checked:
                continue
            checked.add(archives)
            digest = hashlib.sha256()
            for part in index['assembly_archives']:
                path = ROOT / 'codegen' / part['file']
                self.assertEqual(report.summary.sha(path), part['sha256'])
                digest.update(lzma.decompress(path.read_bytes()))
            self.assertEqual(digest.hexdigest(), index['assembly_sha256'])

    def test_viewer_keeps_every_algorithm_every_mean_and_identity_metadata(self):
        data = report.external.read(ROOT / 'visualizer.html')
        self.assertEqual(set(data['profiles']), set(self.index))
        self.assertEqual(len(data['algorithms']), 119)
        self.assertEqual(data['sample_choices'], ['3', '5', '7', '9', 'all'])
        self.assertEqual(set(data['measurement_sets']), {'dense', 'confirmation', 'repeat'})
        for name, profile in data['profiles'].items():
            phase = report.summary.PROFILE.fullmatch(name)['phase']
            manifest = json.loads((ROOT / (phase + '_benchmark.manifest.json')).read_text())
            self.assertEqual(set(profile['algorithms']), set(manifest['algorithms']))
            self.assertEqual(profile['point_sizes']['exact'], manifest['exact_sizes'])
        for name, meta in data['algorithm_metadata'].items():
            if name.startswith(('f6_', 'f7_')):
                self.assertEqual(meta['quality'], 'pass')
                self.assertFalse(meta['starlark'])
                self.assertIn('Next' + name[1], meta['quality_label'])
        for path in ROOT.glob('measurements-*.data.js'):
            self.assertLess(path.stat().st_size, 500 * 1024)


if __name__ == '__main__':
    unittest.main()
