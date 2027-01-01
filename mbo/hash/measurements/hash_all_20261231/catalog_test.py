# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Verify every source capture, coordinate and recorded averaging policy is retained."""

import hashlib
import importlib.util
import json
import math
from pathlib import Path
import unittest
import tempfile
import copy
import base64

ROOT = Path(__file__).resolve().parent
MEASUREMENTS = ROOT.parent
SPEC = importlib.util.spec_from_file_location('catalog_generator',
    MEASUREMENTS / 'fambo_dual_loop_20261231/generate_catalog.py')
CATALOG = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CATALOG)


class CatalogTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = CATALOG.module('tested_bundle', ROOT / 'bundle.py')
        cls.source = cls.bundle.read()
        cls.temporary = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temporary.cleanup)
        cls.measurements = Path(cls.temporary.name)
        cls.bundle.prepare(measurements=cls.measurements)
        cls.directory = cls.measurements / ROOT.name
        cls.data = CATALOG.external.read(cls.directory / 'visualizer.html')
        cls.index = json.loads((cls.directory / 'catalog-index.json').read_text())

    def test_every_source_profile_and_numeric_value_is_retained(self):
        actual = {(origin['page'], origin['profile']): name
            for name, origins in self.index['profiles'].items() for origin in origins}
        expected = set()
        for source in json.loads((CATALOG.ROOT / 'catalog_sources.json').read_text()):
            for page in source['pages']:
                data = CATALOG.external.read(self.measurements / page)
                for original, profile in data['profiles'].items():
                    if profile.get('deferred'):
                        continue
                    key = (page, original)
                    expected.add(key)
                    self.assertIn(key, actual)
                    retained = self.data['profiles'][actual[key]]
                    with self.subTest(page=page, profile=original):
                        for field in ('measured', 'revision', 'algorithms', 'aggregation',
                                      'sample_encoding', 'point_sizes', 'rate_predictors'):
                            if field in profile:
                                self.assertEqual(retained[field], profile[field], field)
                        self.assertEqual(retained['sample_choices'], data.get('sample_choices') or ['3'])
                        for name in profile['algorithms']:
                            source_meta = data['algorithm_metadata'].get(name, {})
                            self.assertEqual({key: value for key, value in retained['algorithm_metadata'][name].items()
                                    if key != 'group'},
                                {key: value for key, value in source_meta.items() if key != 'group'})
                            origin = next(origin for origin in self.index['profiles'][actual[key]]
                                if (origin['page'], origin['profile']) == (page, original))
                            self.assertEqual(origin['algorithm_groups'][name], source_meta.get('group'))
        self.assertEqual(set(actual), expected)
        self.assertEqual(self.index['source_profiles'], len(expected))
        self.assertEqual(self.index['unique_profiles'], len(self.data['profiles']))

    def test_all_numeric_profiles_match_the_import_receipts(self):
        self.assertEqual(set(self.source['receipts']), set(self.data['profiles']))
        for name, profile in self.data['profiles'].items():
            self.assertEqual(self.bundle.digest(self.bundle.numeric(profile)),
                             self.source['receipts'][name]['published_numeric_sha256'])
        self.assertEqual(sum(len(profile['algorithms']) * sum(map(len, profile['point_sizes'].values()))
            if profile.get('sample_encoding') else sum(len(points) for works in profile['algorithms'].values()
                for points in works.values()) for profile in self.data['profiles'].values()), 1626574)

    def test_source_validation_receipts_retain_their_original_bytes(self):
        self.assertGreater(len(self.source['validation']), 0)
        for path, receipt in self.source['validation'].items():
            with self.subTest(path=path):
                self.assertEqual(hashlib.sha256(receipt['text'].encode()).hexdigest(), receipt['sha256'])

    def test_generated_viewers_match_the_reviewed_checksum_manifest(self):
        self.assertEqual(json.loads((self.directory / 'generated-files.json').read_text()),
                         json.loads((ROOT / 'generated-files.json').read_text()))

    def test_pointer_and_missing_profile_are_explicit_errors(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / 'measurements.json.gz'
            path.write_text('version https://git-lfs.github.com/spec/v1\noid sha256:test\nsize 123\n')
            with self.assertRaisesRegex(ValueError, 'git lfs pull'):
                self.bundle.read(path)
            fixture = {'format': 'mbo-hash-measurements-v1', 'catalog': {'profiles': {}},
                       'views': {'view.html': {'profiles': {'missing': {'reference': 'absent'}}}}}
            self.bundle.save(fixture, path)
            with self.assertRaisesRegex(ValueError, 'missing measurement'):
                self.bundle.read(path)
            fixture['views'] = {'../view.html': {'profiles': {}}}
            self.bundle.save(fixture, path)
            with self.assertRaisesRegex(ValueError, 'invalid measurement viewer'):
                self.bundle.read(path)

    def test_compact_means_have_bounded_rounding_and_keep_order(self):
        points = [{'bytes': size, 'cpu_best3_ns': 1.23456789 * size,
                   'cpu_best5_ns': 1.24456789 * size, 'cpu_ns': 1.25456789 * size,
                   'cpu_best9_ns': 1.26456789 * size, 'mean_cpu_ns': 1.27456789 * size,
                   'gib_best3_per_second': 81.23456789 / size, 'gib_best5_per_second': 81.22456789 / size,
                   'gib_per_second': 81.21456789 / size, 'gib_best9_per_second': 81.20456789 / size,
                   'mean_gib_per_second': 81.19456789 / size} for size in (1, 17, 4096, 1048576)]
        profile = {'aggregation': {'kept': 7}, 'algorithms': {'fixture': {
            workload: points for workload in ('exact', 'short', 'web')}}}
        for precise in (False, True):
            encoded = self.bundle.samples.pack_profile(profile, precise=precise)
            decoded = self.bundle.samples.unpack_profile(encoded)
            for original, published in zip(points, decoded['algorithms']['fixture']['exact']):
                cpu = [published[key] for key in ('cpu_best3_ns', 'cpu_best5_ns', 'cpu_ns', 'cpu_best9_ns', 'mean_cpu_ns')]
                rate = [published[key] for key in ('gib_best3_per_second', 'gib_best5_per_second', 'gib_per_second', 'gib_best9_per_second', 'mean_gib_per_second')]
                self.assertEqual(cpu, sorted(cpu))
                self.assertEqual(rate, sorted(rate, reverse=True))
                for key, value in original.items():
                    if key == 'bytes':
                        continue
                    largest = original['mean_cpu_ns' if key.startswith('cpu') or key == 'mean_cpu_ns' else 'gib_best3_per_second']
                    unit = 1e-9 if precise else 10**max(0, math.floor(math.log10(largest))) / 10000
                    self.assertLessEqual(abs(value - published[key]), unit * .5000001 + 1e-8)
            altered = copy.deepcopy(encoded)
            altered['algorithms']['fixture'] = base64.b64encode(base64.b64decode(encoded['algorithms']['fixture']) + b'\x00').decode()
            with self.assertRaisesRegex(ValueError, 'trailing sample data'):
                self.bundle.samples.unpack_profile(altered)

    def test_dense_profiles_keep_all_entries_and_459_exact_coordinates(self):
        self.assertEqual(self.index['pending_sources'], {})
        self.assertEqual(self.data['capture_status']['pending_sources'], {})
        profiles = [profile for name, profile in self.data['profiles'].items()
                    if name.startswith('dense--dense-')]
        self.assertEqual(len(profiles), 20)
        for profile in profiles:
            self.assertEqual(len(profile['algorithms']), 119)
            self.assertEqual(len(profile['point_sizes']['exact']), 459)
            self.assertEqual(profile['sample_choices'], ['3', '5', '7', '9', 'all'])
            self.assertEqual(profile['aggregation']['repetitions'], 11)
            self.assertEqual({meta['bits'] for meta in profile['algorithm_metadata'].values()}, {64, 128})

    def test_machine_compiler_and_cpu_target_are_independent_of_experiment(self):
        groups = self.data['profile_groups']
        self.assertEqual(len(groups), 1)
        machines = groups[0]['profiles']
        self.assertEqual(len(machines), 3)
        for name in machines:
            profile = self.data['profiles'][name]
            self.assertNotIn('split', profile['selector_label'].lower())
            self.assertNotIn('prepared', profile['selector_label'].lower())
        for profile in self.data['profiles'].values():
            self.assertIn(profile['profile_family'], machines)
            self.assertIn(profile['measurement_set'], self.data['measurement_sets'])
        self.assertEqual(self.data['default_profile'], 'dense--dense-macos-apple-m5-o2')
        self.assertEqual(self.data['profile_aliases']['linux-clang-all'],
            'targets--registry-linux-clang-x86-64-v1-o2')

    def test_all_offline_companions_are_bounded_and_match_their_manifest(self):
        manifest = json.loads((self.directory / 'viewer-files.json').read_text())
        actual = {path.name for path in self.directory.glob('measurements-*.data.js')}
        self.assertEqual(actual, set(manifest))
        self.assertLess((self.directory / 'visualizer.html').stat().st_size, 500 * 1024)
        # external.read resolves and removes external_data; inspect the HTML catalog separately.
        document = (self.directory / 'visualizer.html').read_text()
        match = CATALOG.external.re.search(
            r'<script[^>]+id="measurement-data"[^>]*>(.*?)</script>', document,
            CATALOG.external.re.DOTALL)
        stubs = json.loads(CATALOG.external.gzip.decompress(CATALOG.external.base64.b64decode(match[1])))
        referenced = {part['file'] for profile in stubs['profiles'].values() for part in profile['external_data']}
        self.assertEqual(referenced, actual)
        for filename, digest in manifest.items():
            path = self.directory / filename
            self.assertLess(path.stat().st_size, 450 * 1024)
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), digest)


if __name__ == '__main__':
    unittest.main()
