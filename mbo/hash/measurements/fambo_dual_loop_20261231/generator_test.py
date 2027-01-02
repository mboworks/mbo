# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Check both implementation families and every dense benchmark coordinate."""

import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('tested_dual_generator', ROOT / 'generate_benchmark.py')
generator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(generator)


class DenseGeneratorTest(unittest.TestCase):
    def test_both_families_have_every_experiment(self):
        candidates = generator.candidates()
        self.assertEqual(len(candidates), 60)
        for lanes in (6, 7):
            names = [name for name in candidates if name.startswith(f'f{lanes}_')]
            self.assertEqual(len(names), 30)
            self.assertEqual(sum('_split_' in name for name in names), 9)
            self.assertEqual(sum('_ready_' in name for name in names), 9)
            for name in names:
                self.assertIn('Algorithm<' + str(lanes) + ',', candidates[name])
            self.assertIn(f'Algorithm<{lanes}, {(1 << lanes) - 1}, true>', candidates[f'f{lanes}_split_e{lanes}'])

    def test_exact_grid_is_three_times_larger_and_retains_every_boundary(self):
        old = json.loads((ROOT.parent / 'fambo_bulk_loop_20261231/confirmation_benchmark.manifest.json').read_text())
        sizes = generator.exact_sizes()
        self.assertEqual(len(sizes), 3 * len(old['exact_sizes']))
        self.assertEqual(len(sizes), 459)
        self.assertEqual(sizes, sorted(set(sizes)))
        self.assertEqual((sizes[0], sizes[-1]), (1, 1048576))
        self.assertTrue(set(old['exact_sizes']) <= set(sizes))
        self.assertTrue(set(range(1, 65)) <= set(sizes))
        for lanes in (6, 7):
            for windows in (1, 2, 3, 4, 5, 6, 7, 8, 9, 12, 16):
                edge = 16 * lanes * windows
                self.assertTrue({edge - 1, edge, edge + 1} <= set(sizes))

    def test_complete_registry_and_both_widths_are_retained(self):
        source, manifest = generator.generate()
        original = json.loads((ROOT.parent / 'hash_remeasure_20261231/registry_benchmark.manifest.json').read_text())
        self.assertEqual(len(manifest['algorithms']), 119)
        self.assertEqual(manifest['algorithms'][:59], original['algorithms'])
        self.assertEqual(manifest['cases'], 119 * (459 + 18))
        self.assertEqual(manifest['repetitions'], 11)
        self.assertEqual(manifest['kept'], 7)
        self.assertEqual(manifest, json.loads((ROOT / 'dense_benchmark.manifest.json').read_text()))
        self.assertEqual({name: manifest['bits'][name] for name in original['algorithms']}, original['bits'])
        self.assertEqual(set(manifest['bits'].values()), {64, 128})
        for name in manifest['algorithms']:
            self.assertIn('return "' + name + '";', source)

    def test_reordered_or_filtered_generation_does_not_drop_lengths(self):
        names = ['fambo_next6', 'fambo_next7', 'f6_split_e6', 'f7_split_e7', 'rapid_inline']
        _, manifest = generator.generate(names, reverse=True)
        self.assertEqual(manifest['algorithms'], list(reversed(names)))
        self.assertEqual(manifest['exact_sizes'], generator.exact_sizes())
        self.assertEqual(manifest['cases'], len(names) * (459 + 18))


if __name__ == '__main__':
    unittest.main()
