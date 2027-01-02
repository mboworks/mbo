# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Independently verify complete regeneration within the small-test time budget."""

import contextlib
import io
from pathlib import Path
import tempfile
import unittest

import generate_report as report


class FamboReportRegenerationTest(unittest.TestCase):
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


if __name__ == '__main__':
    unittest.main()
