# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Regenerate charts, tables and the standalone viewer separately from validation."""

import importlib.util
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('fuse_report', ROOT / 'generate_report.py')
report = importlib.util.module_from_spec(spec)
spec.loader.exec_module(report)


class FuseRegenerationTest(unittest.TestCase):
    def test_published_artifacts_reproduce(self):
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory)
            report.generate(destination)
            self.assertEqual(len(list(destination.glob('*.svg'))), 76)
            self.assertEqual(len(list(destination.glob('*.csv'))), 19)
            for path in destination.iterdir():
                with self.subTest(artifact=path.name):
                    self.assertEqual(path.read_bytes(), (ROOT / path.name).read_bytes())
                    self.assertLess(path.stat().st_size, 500 * 1024)


if __name__ == '__main__':
    unittest.main()
