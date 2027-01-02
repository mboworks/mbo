# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Exercise source-only captures without running performance measurements in CI."""

import json
import lzma
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import capture_confirmation


class CaptureTest(unittest.TestCase):
    def capture_fixture(self, repetitions=9, kept=3):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            repo = root / 'repo'
            source = repo / 'mbo/hash/measurements/fambo_search_20261230'
            source.mkdir(parents=True)
            for name in ('fambo_candidate.h', 'workloads.h', 'confirmation-candidates.json'):
                (source / name).write_text('fixture\n')
            (repo / 'mbo/hash/hash_benchmark.cc').write_text('fixture\n')
            (source.parent / 'candidate.cc').write_text('fixture source\n')
            binary = root / 'fixture-benchmark'
            binary.write_text('''#!/usr/bin/env python3
import json, pathlib, sys
if '--version' in sys.argv:
    print('fixture compiler')
else:
    output = next(arg.split('=', 1)[1] for arg in sys.argv if arg.startswith('--benchmark_out='))
    pathlib.Path(output).write_text(json.dumps({'context': {}, 'benchmarks': [
        {'run_type': 'iteration', 'run_name': 'fixture', 'time_unit': 'ns', 'repetition_index': index}
        for index in range(int(next(arg.split('=',1)[1] for arg in sys.argv if arg.startswith('--benchmark_repetitions='))))]}))
''')
            binary.chmod(0o755)
            prefix = root / 'capture'
            command = [sys.executable, str(Path(capture_confirmation.__file__)), '--repo', str(repo),
                       '--binary', str(binary), '--compiler', str(binary), '--compile-command', '["fixture"]',
                       '--profile', 'fixture', '--output', str(prefix), '--base-revision', 'recorded-base',
                       '--source-file', '../candidate.cc', '--minimum-time', '0.025s', '--split-archives']
            if (repetitions, kept) != (9, 3):
                command += ['--repetitions', str(repetitions), '--best-samples', str(kept)]
            subprocess.run(command, check=True, capture_output=True, text=True)
            provenance = json.loads(prefix.with_suffix('.provenance.json').read_text())
            self.assertEqual(provenance['base_revision'], 'recorded-base')
            self.assertIn('--benchmark_min_time=0.025s', provenance['benchmark_command'])
            self.assertIn(f'--benchmark_repetitions={repetitions}', provenance['benchmark_command'])
            self.assertIn('--benchmark_enable_random_interleaving=true', provenance['benchmark_command'])
            if repetitions == 11:
                self.assertEqual(provenance['measurement_protocol']['kept'], kept)
            else:
                self.assertNotIn('measurement_protocol', provenance)
            with lzma.open(prefix.parent / provenance['archives'][0]['file'], 'rt') as stream:
                self.assertEqual(len(json.load(stream)['benchmarks']), repetitions)
            self.assertEqual(len(provenance['archives']), 1)
            with lzma.open(prefix.with_suffix('.sources.json.xz'), 'rt') as stream:
                snapshot = json.load(stream)
            self.assertEqual(snapshot['mbo/hash/measurements/candidate.cc'], 'fixture source\n')
            self.assertFalse(any('/../' in key for key in snapshot))
            repeated = subprocess.run(command, capture_output=True, text=True)
            self.assertNotEqual(repeated.returncode, 0)
            self.assertIn('refusing to overwrite', repeated.stderr)

    def test_source_only_checkout_and_explicit_minimum_time(self):
        self.capture_fixture()

    def test_eleven_samples_keep_seven_and_retain_all_observations(self):
        self.capture_fixture(11, 7)


if __name__ == '__main__':
    unittest.main()
