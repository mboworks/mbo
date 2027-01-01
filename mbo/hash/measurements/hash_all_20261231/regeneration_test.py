# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Regenerate the complete catalog from its retained source viewers."""

import importlib.util
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location('catalog_regeneration',
    ROOT.parent / 'fambo_dual_loop_20261231/generate_catalog.py')
CATALOG = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CATALOG)


class RegenerationTest(unittest.TestCase):
    def test_catalog_and_every_data_file_regenerate_exactly(self):
        with tempfile.TemporaryDirectory() as first, tempfile.TemporaryDirectory() as second:
            destination, repeated = Path(first), Path(second)
            CATALOG.generate(destination)
            CATALOG.generate(repeated)
            expected = {path.name for path in destination.iterdir()}
            self.assertEqual({path.name for path in repeated.iterdir()}, expected)
            self.assertIn('visualizer.html', expected)
            self.assertTrue(any(name.endswith('.data.js') for name in expected))
            for name in sorted(expected):
                with self.subTest(file=name):
                    self.assertEqual((destination / name).read_bytes(), (repeated / name).read_bytes())
            for name in ('README.md', 'catalog-index.json'):
                self.assertEqual((destination / name).read_bytes(), (ROOT / name).read_bytes())



if __name__ == '__main__':
    unittest.main()
