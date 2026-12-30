# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Verify actual-source qualification, complete captures and reproducible reports."""

import base64
import contextlib
import gzip
import hashlib
from html.parser import HTMLParser
import io
import json
import lzma
from pathlib import Path
import tarfile
import tempfile
import unittest
import update_registry

import generate_report as report


class FamboResearchTest(unittest.TestCase):
    def test_complete_qualified_matrix(self):
        qualified = report.quality(report.ROOT / 'quality')
        self.assertEqual(set(qualified), set(report.CANDIDATES))
        provenance = json.loads((report.ROOT / 'quality/provenance.json').read_text())
        plugin = report.evidence_text(report.ROOT / 'quality/mbohash.cpp')
        self.assertEqual(hashlib.sha256(plugin.encode()).hexdigest(), provenance['plugin_sha256'])
        for name in report.PROFILES:
            with self.subTest(profile=name):
                # Regeneration independently validates raw captures and compares
                # these distilled profiles byte for byte. Avoid parsing raw data twice.
                with lzma.open(report.ROOT / f'{name}-data.json.xz', 'rt') as stream:
                    profile = json.load(stream)
                self.assertEqual(set(profile['algorithms']), set(report.ALGORITHMS))
                self.assertEqual(sum(len(points) for workloads in profile['algorithms'].values()
                                     for points in workloads.values()), 902)
                sizes = [point['bytes'] for point in profile['algorithms'][report.BASELINE]['exact']]
                self.assertEqual((sizes[0], sizes[-1], len(set(sizes))), (1, 4096, 64))

    def test_measured_references_are_actually_inlined(self):
        for profile, name in (('macos-generic', 'macos'), ('linux-gcc-generic', 'linux-gcc'),
                              ('linux-clang-generic', 'linux-clang')):
            with self.subTest(profile=profile):
                record = json.loads((report.ROOT / f'codegen-{name}.json').read_text())
                provenance = json.loads((report.ROOT / 'captures' / f'{profile}.provenance.json').read_text())
                self.assertEqual(record['binary_sha256'], provenance['binary_sha256'])
                self.assertEqual([len(row['core_calls']) for row in record['functions']],
                                 [1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0])

    def test_registry_and_native_widths_match_the_actual_binary(self):
        binary = report.ROOT / 'all_hash_benchmark'
        if not binary.exists():
            # Direct Python invocation uses the same already-built Bazel target.
            binary = report.ROOT.parents[3] / 'bazel-bin/mbo/hash/measurements/fambo_search_20261230/all_hash_benchmark'
        self.assertTrue(binary.is_file(), 'build the all_hash_benchmark target before running registry tests')
        expected = json.loads((report.ROOT / 'all_algorithms.json').read_text())
        self.assertEqual(update_registry.registry(binary), expected)
        self.assertEqual(sum(entry['bits'] == 128 for entry in expected), 3)

    def test_broad_profiles_and_recorded_capabilities(self):
        entries = json.loads((report.ROOT / 'all_algorithms.json').read_text())
        names = [entry['name'] for entry in entries]
        for name in ('macos-all', 'linux-gcc-all', 'linux-clang-all'):
            with lzma.open(report.ROOT / f'{name}-data.json.xz', 'rt') as stream:
                profile = json.load(stream)
            self.assertEqual(set(profile['algorithms']), set(names))
            self.assertEqual(sum(len(points) for cases in profile['algorithms'].values() for points in cases.values()), 3772)
        metadata = json.loads((report.ROOT / 'algorithm_metadata.json').read_text())['algorithms']
        self.assertEqual(metadata['murmur3']['quality'], 'unknown')
        self.assertEqual(metadata['tembo_5_4_X']['quality'], 'fail')
        self.assertEqual(metadata['mumbo']['starlark'], True)
        self.assertEqual(metadata['jumbo']['streaming_bits'], 64)
        self.assertEqual(metadata['jumbo']['bits'], 128)
        self.assertEqual(metadata['rapid_inline']['license'], 'MIT')
        self.assertEqual(metadata['rapid_inline']['notice_required'], True)
        self.assertEqual(metadata['fambo_next6']['notice_required'], False)
        self.assertEqual(metadata['siphash24']['quality'], 'pass')
        self.assertEqual(metadata['siphash24']['quality_label'], 'PASS 186/186')
        self.assertEqual(metadata['siphash24']['license'], 'CC0-1.0')
        self.assertEqual(metadata['siphash24']['streaming'], True)
        self.assertEqual(metadata['siphash24']['streaming_bits'], 64)
        self.assertEqual(metadata['siphash24']['seeded'], 'keyed')

    def test_incomplete_or_changed_capture_is_rejected(self):
        name = 'macos-generic'
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            for suffix in ('.json.xz', '.sources.json.xz', '.provenance.json'):
                (output / (name + suffix)).write_bytes((report.ROOT / 'captures' / (name + suffix)).read_bytes())
            with lzma.open(output / (name + '.json.xz'), 'rt') as stream:
                data = json.load(stream)
            data['benchmarks'].pop(0)
            with lzma.open(output / (name + '.json.xz'), 'wt', preset=0) as stream:
                stream.write(json.dumps(data))
            with self.assertRaisesRegex(ValueError, 'nine complete repetitions'):
                report.load_profile(output, name)
            path = output / (name + '.provenance.json')
            provenance = json.loads(path.read_text())
            provenance['sources'][next(iter(provenance['sources']))] = 'changed'
            path.write_text(json.dumps(provenance))
            with self.assertRaisesRegex(ValueError, 'source archive'):
                report.load_profile(output, name)

    def test_reports_and_all_visual_artifacts_regenerate(self):
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory) / report.ROOT.name
            with contextlib.redirect_stderr(io.StringIO()):
                report.generate(report.ROOT / 'captures', report.ROOT / 'quality', destination)
            for path in destination.rglob('*'):
                if path.is_file():
                    with self.subTest(file=path.name):
                        self.assertEqual(path.read_bytes(), (report.ROOT / path.relative_to(destination)).read_bytes())
                        self.assertLess(path.stat().st_size, 500 * 1024)
            for name in ('fambo_search_20261230.md', 'fambo_comparison_20261230.md', 'hash_comparison_20261230.md', 'hash_visualizer.html'):
                self.assertEqual((destination.parent / name).read_bytes(), (report.MEASUREMENTS / name).read_bytes())
            analysis = (destination.parent / 'fambo_search_20261230.md').read_text().lower()
            self.assertNotIn('rapidhash', analysis)
            self.assertEqual(len(list(destination.glob('*.svg'))), 24)
            self.assertEqual(len(list(destination.glob('*.csv'))), 12)

    def test_experiment_archives_preserve_sources_without_binaries(self):
        directory = report.ROOT / 'experiments'
        for entry in json.loads((directory / 'index.json').read_text()):
            path = directory / entry['file']
            with self.subTest(file=path.name):
                self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), entry['sha256'])
                self.assertEqual(path.stat().st_size, entry['bytes'])
                self.assertLess(path.stat().st_size, 500 * 1024)
                if path.name.endswith('.tar.xz'):
                    with tarfile.open(path) as archive:
                        for member in archive.getmembers():
                            self.assertTrue(member.isfile())
                            self.assertNotIn(Path(member.name).suffix, ('.a', '.o', '.exe', '.md'))
        for entry in json.loads((directory / 'parts.json').read_text()):
            result = hashlib.sha256()
            for name in entry['parts']:
                with lzma.open(directory / name, 'rb') as stream:
                    result.update(stream.read())
            self.assertEqual(result.hexdigest(), entry['sha256'])

    def test_offline_visualizer_contains_all_profiles(self):
        class Payload(HTMLParser):
            def __init__(self):
                super().__init__()
                self.inside = False
                self.data = []
                self.encoding = None
                self.external = []

            def handle_starttag(self, tag, attrs):
                attrs = dict(attrs)
                if tag in ('script', 'link', 'img'):
                    self.external.extend(attrs[key] for key in ('src', 'href') if key in attrs)
                if tag == 'script' and attrs.get('id') == 'measurement-data':
                    self.inside = True
                    self.encoding = attrs.get('data-encoding')

            def handle_endtag(self, tag):
                if tag == 'script':
                    self.inside = False

            def handle_data(self, text):
                if self.inside:
                    self.data.append(text)

        parser = Payload()
        parser.feed((report.ROOT / 'visualizer.html').read_text())
        self.assertEqual(parser.external, [])
        payload = ''.join(parser.data)
        if parser.encoding == 'gzip-base64':
            payload = gzip.decompress(base64.b64decode(payload)).decode()
        data = json.loads(payload)
        original_profiles = set(report.PROFILES) | {'macos-all', 'linux-gcc-all', 'linux-clang-all'}
        self.assertEqual(len(data['profiles']), 24)
        self.assertTrue(original_profiles.issubset(data['profiles']))
        original_names = {entry['name'] for entry in json.loads((report.ROOT / 'all_algorithms.json').read_text())}
        self.assertTrue(original_names.issubset(data['algorithms']))
        for key in original_profiles:
            profile = data['profiles'][key]
            for name in report.CANDIDATES:
                self.assertEqual(len(profile['algorithms'][name]['exact']), 64)
        self.assertEqual(data['maximum_bytes'], 1048576)
        self.assertEqual(len(data['profiles']['finalists-macos-generic']['algorithms']['fambo_next6']['exact']), 72)


if __name__ == '__main__':
    unittest.main()
