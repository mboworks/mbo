# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Validate eleven-sample aggregation, capture completeness and implementation evidence."""

import hashlib
import importlib.util
import json
import lzma
from pathlib import Path
import statistics
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('fresh_report', ROOT / 'generate_report.py')
report = importlib.util.module_from_spec(spec)
spec.loader.exec_module(report)


class RemeasureReportTest(unittest.TestCase):
    def test_eleven_observations_support_all_estimators_without_rerunning(self):
        with tempfile.TemporaryDirectory() as directory:
            captures = Path(directory)
            protocol = {'repetitions': 11, 'kept': 7, 'aggregation': 'mean_best'}
            provenance = {'sources': {}, 'base_revision': 'fixture', 'started': 'fixture',
                          'binary_sha256': 'fixture', 'measurement_protocol': protocol}
            (captures / 'fixture.provenance.json').write_text(json.dumps(provenance))
            with lzma.open(captures / 'fixture.sources.json.xz', 'wt') as stream:
                json.dump({}, stream)
            rows = []
            times = [12, 2, 11, 3, 10, 4, 9, 5, 8, 6, 7]
            for workload in ('exact', 'short', 'web'):
                for size in ([1] if workload == 'exact' else range(1, 10)):
                    kind = '' if workload == 'exact' else workload.title() + ':'
                    entry = 'BmHash64' if workload == 'exact' else 'BmHash64Throughput'
                    for index, value in enumerate(times):
                        rows.append({'run_type': 'iteration', 'run_name': f'{entry}<fixture>/{kind}{size}',
                                     'repetition_index': index, 'cpu_time': value,
                                     'bytes_per_second': (20 - value) * 1024**3, 'time_unit': 'ns'})
            raw = {'context': {}, 'benchmarks': rows}

            def save():
                with lzma.open(captures / 'fixture.json.xz', 'wt') as stream:
                    json.dump(raw, stream)

            save()
            profile = report.support.load_profile(captures, 'fixture', ['fixture'], 'fixture', exact_count=1)
            point = profile['algorithms']['fixture']['exact'][0]
            self.assertEqual(point['cpu_ns'], statistics.fmean(sorted(times)[:7]))
            self.assertEqual(point['gib_per_second'], statistics.fmean(sorted((20 - v for v in times), reverse=True)[:7]))
            for count in (3, 5, 7, 9):
                self.assertEqual(point[f'cpu_best{count}_ns'], statistics.fmean(sorted(times)[:count]))
            self.assertEqual(point['mean_cpu_ns'], statistics.fmean(times))
            self.assertEqual(point['median_cpu_ns'], statistics.median(times))
            self.assertEqual(profile['aggregation'], protocol)
            raw['benchmarks'].pop()
            save()
            with self.assertRaisesRegex(ValueError, '11 complete repetitions'):
                report.support.load_profile(captures, 'fixture', ['fixture'], 'fixture', exact_count=1)

    def test_complete_fresh_matrices_and_preserved_metadata(self):
        profiles = report.load_profiles()
        self.assertEqual(len(profiles), 18)
        self.assertEqual(len(report.manifest('registry')['algorithms']), 59)
        self.assertEqual(len(report.manifest('constants')['exact_sizes']), 323)
        for name, profile in profiles.items():
            matrix = report.manifest(name.split('-')[0])
            self.assertEqual(sum(len(points) for workloads in profile['algorithms'].values()
                                 for points in workloads.values()), matrix['cases'])
            self.assertEqual(profile['aggregation']['repetitions'], 11)
            stem = name.split('-')[0]
            source = (ROOT / (stem + '_benchmark.cc')).read_text()
            self.assertIn("constexpr std::uint64_t kSeed = 5'381;", source)
            provenance = json.loads((ROOT / 'captures' / (name + '.provenance.json')).read_text())
            self.assertFalse(any(arg.startswith('-DMBO_FAMBO_RUNTIME_SEED')
                                 for arg in provenance['compile_command']))
            self.assertIn('-' + profile['optimization'], provenance['compile_command'])
        for stem in report.STEMS:
            for machine in report.MACHINES:
                name = report.profile_id(stem, machine)
                pair = [json.loads((ROOT / 'captures' / (name + suffix + '.provenance.json')).read_text())
                        for suffix in ('', '-o3')]
                self.assertEqual(pair[0]['compiler_sha256'], pair[1]['compiler_sha256'])
                self.assertEqual(pair[0]['link_inputs'], pair[1]['link_inputs'])
                for source in set(pair[0]['sources']) & set(pair[1]['sources']):
                    if source.endswith(('.h', '.cc', '.cc.in')):
                        self.assertEqual(pair[0]['sources'][source], pair[1]['sources'][source])
        meta = report.metadata({n for p in profiles.values() for n in p['algorithms']})
        self.assertEqual(meta['siphash24']['license'], 'CC0-1.0')
        self.assertTrue(meta['siphash24']['streaming'])
        self.assertEqual(meta['siphash24']['quality_label'], 'PASS 186/186')
        self.assertEqual(meta['xxh3_128']['bits'], 128)
        self.assertTrue(meta['rapid_inline']['notice_required'])
        self.assertEqual(meta['rapid_inline']['license'], 'MIT')
        self.assertEqual(meta['fambo_fuse_l102']['quality_label'], 'PASS 188/188')
        for name in report.CONSTANTS:
            self.assertEqual(meta[name]['quality'], 'pass')
            self.assertIn('identical', meta[name]['quality_label'])

    def test_constant_layouts_preserve_two_identities_on_every_compiler(self):
        probe = lzma.decompress((ROOT / 'proofs/verify-layouts.cc.xz').read_bytes())
        for optimization, machine, _ in report.configurations():
            suffix = '-o3' if optimization == 'O3' else ''
            record = json.loads((ROOT / 'proofs' / ('verify-constants-' + machine + suffix + '.json')).read_text())
            self.assertIn('-' + optimization, record['command'])
            self.assertEqual(record['inputs'], 787008)
            self.assertEqual(record['probe_sha256'], hashlib.sha256(probe).hexdigest())
            values = list(record['checksums'].values())
            self.assertEqual(len(values), 10)
            self.assertEqual(set(values[:5]), {'53677622565cc6ab'})
            self.assertEqual(set(values[5:]), {'4c8340e14306fecc'})
            for source in ('constants.h', 'constants.cc'):
                relative = 'mbo/hash/measurements/hash_remeasure_20261231/' + source
                self.assertEqual(record['sources'][relative], hashlib.sha256((ROOT / source).read_bytes()).hexdigest())

    def test_disassembly_belongs_to_the_measured_executable_including_128_bit_entries(self):
        for stem in report.STEMS:
            for optimization, machine, _ in report.configurations():
                name = report.profile_id(stem, machine, optimization)
                record = json.loads((ROOT / 'codegen' / (name + '.json')).read_text())
                provenance = json.loads((ROOT / 'captures' / (name + '.provenance.json')).read_text())
                self.assertEqual(record['binary_sha256'], provenance['binary_sha256'])
                self.assertEqual(hashlib.sha256((ROOT / 'codegen' / record['assembly_archive']).read_bytes()).hexdigest(),
                                 record['assembly_sha256'])
                self.assertEqual(len(record['functions']), 2 * len(report.manifest(stem)['algorithms']))
                for function in record['functions']:
                    if function['algorithm'] in report.CONSTANTS:
                        self.assertEqual(function['core_calls'], [])
                        self.assertEqual(function['indirect_calls'], [])
                if stem == 'registry':
                    native = {n for n, bits in report.manifest(stem)['bits'].items() if bits == 128}
                    self.assertEqual(native, {'jumbo', 'xxh3_128', 'murmur3_128'})
                    self.assertEqual(sum(r['algorithm'] in native for r in record['functions']), 6)


if __name__ == '__main__':
    unittest.main()
