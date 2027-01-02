# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Reproduce every target-specific chart, table, CSV part and offline page."""

import importlib.util
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('regenerated_target_report', ROOT / 'generate_report.py')
report = importlib.util.module_from_spec(spec)
spec.loader.exec_module(report)


class TargetRegenerationTest(unittest.TestCase):
    def test_every_generated_artifact_reproduces(self):
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory)
            report.generate(destination)
            self.assertEqual(len(list(destination.glob('*.svg'))), 80)
            self.assertEqual(len(list(destination.glob('*.html'))), 4)
            for path in destination.iterdir():
                with self.subTest(artifact=path.name):
                    self.assertEqual(path.read_bytes(), (ROOT / path.name).read_bytes())
                    self.assertLess(path.stat().st_size, 500 * 1024)


if __name__ == '__main__':
    unittest.main()
