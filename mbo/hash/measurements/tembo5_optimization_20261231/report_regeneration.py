# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Regenerate charts, CSVs and both offline viewers separately from validation."""

import importlib.util
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('tembo5_report', ROOT / 'generate_report.py')
report = importlib.util.module_from_spec(spec)
spec.loader.exec_module(report)


class Tembo5RegenerationTest(unittest.TestCase):
    def test_artifacts_reproduce(self):
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory)
            report.generate(destination)
            self.assertEqual(len(list(destination.glob('*.svg'))), 24)
            self.assertEqual(len(list(destination.glob('*.csv'))), 6)
            for path in destination.iterdir():
                with self.subTest(artifact=path.name):
                    self.assertEqual(path.read_bytes(), (ROOT / path.name).read_bytes())
                    self.assertLess(path.stat().st_size, 500 * 1024)


if __name__ == '__main__':
    unittest.main()
