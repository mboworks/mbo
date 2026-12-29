# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Regression tests for quality summaries and performance chart interaction."""

import contextlib
import io
from pathlib import Path
import tempfile
import unittest
from unittest import mock
import xml.etree.ElementTree as ET

import hash_benchmark_report as report


class SmhasherSummaryTest(unittest.TestCase):
    def test_nested_permutation_indices_preserve_following_failures(self):
        permutation = (
            "4-bytes [0, low bit; LE], 4-bytes [0, low bit; BE], "
            "4-bytes [0, high bit; LE], 4-bytes [0, high bit; BE]"
        )
        text = f"""Summary for: tembo-6-4
Overall result: FAIL            ( 183 / 188 passed)
Failures:
    Permutation         : [{permutation}]
    SeedZeroes          : [1280]

----------------------------------------------------------------------------------------------
Verification value is 0x00000001
"""
        result = report._parse_smhasher(text)
        self.assertEqual(result["verdict"], "FAIL")
        self.assertEqual(result["passed"], 183)
        self.assertEqual(result["total"], 188)
        self.assertEqual(result["failures"], [f"Permutation [{permutation}]", "SeedZeroes [1280]"])

    def test_empty_and_flat_indices_stop_at_summary_boundary(self):
        text = """Overall result: FAIL ( 186 / 188 passed)
Failures:
    Zeroes              : []
    SeedZeroes          : [1280, 8448]

----------------------------------------------------------------------------------------------
    Ignored             : [not a summary entry]
"""
        self.assertEqual(report._parse_smhasher(text)["failures"], ["Zeroes []", "SeedZeroes [1280, 8448]"])


class ChartFocusTest(unittest.TestCase):
    data = {"fambo": {"16": {"best": 2}, "64": {"best": 4}},
            "mumbo": {"16": {"best": 3}, "64": {"best": 5}}}
    namespace = {"svg": "http://www.w3.org/2000/svg"}

    def render(self, directory, **kwargs):
        path = Path(directory) / "focus.svg"
        with contextlib.redirect_stderr(io.StringIO()):
            report._svg_plot(data=self.data, algos=list(self.data), title="Chart focus", path=str(path), **kwargs)
        return ET.parse(path).getroot()

    def test_static_highlight_is_colored_bold_and_in_the_foreground(self):
        with tempfile.TemporaryDirectory() as directory:
            root = self.render(directory, highlight="fambo")
        lines = root.findall("svg:polyline", self.namespace)
        self.assertEqual([line.get("data-algo") for line in lines], ["mumbo", "fambo"])
        muted, selected = lines
        self.assertEqual(muted.get("stroke"), "#94a3b8")
        self.assertNotEqual(selected.get("stroke"), muted.get("stroke"))
        self.assertGreater(float(selected.get("stroke-width")), float(muted.get("stroke-width")))
        self.assertGreater(float(selected.get("opacity")), float(muted.get("opacity")))

    def test_legend_links_focus_foreground_overlays_without_scripts(self):
        with tempfile.TemporaryDirectory() as directory:
            root = self.render(directory, label_map={"fambo": 'Fambo & <mode> "fast"'})
        links = root.findall("svg:a", self.namespace)
        targets = {group.get("id"): group for group in root.findall("svg:g", self.namespace)}
        self.assertEqual(len(targets), 2)
        for link in links[:-1]:
            self.assertEqual(link.get("tabindex"), "0")
            target = targets[link.get("href")[1:]]
            self.assertGreater(list(root).index(target), list(root).index(link))
            self.assertEqual(len(target.findall("svg:polyline", self.namespace)), 1)
        self.assertEqual(links[0].get("aria-label"), 'Highlight Fambo & <mode> "fast"')
        self.assertEqual(links[-1].get("href"), "#")
        self.assertFalse(root.findall(".//svg:script", self.namespace))

    def test_unknown_highlight_is_rejected_before_an_output_is_created(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, "absent from chart"):
                self.render(directory, highlight="missing")
            self.assertFalse(list(Path(directory).iterdir()))

    def test_plot_cli_filters_sections_and_rejects_a_missing_algorithm(self):
        sections = [{"kind": "latency", "chart": self.data, "tag": "64", "order": list(self.data),
                     "title": "64-bit", "relabel": {}},
                    {"kind": "latency", "chart": {"other": self.data["mumbo"]}, "tag": "128",
                     "order": ["other"], "title": "128-bit", "relabel": {}}]
        with tempfile.TemporaryDirectory() as directory, \
                mock.patch.object(report, "_resolve_dataset", return_value={}), \
                mock.patch.object(report, "_sections", return_value=sections), \
                contextlib.redirect_stderr(io.StringIO()):
            args = ["plot", "unused.json", "--kind", "all", "--out", str(Path(directory) / "chart.svg"),
                    "--highlight", "fambo"]
            self.assertEqual(report.main(args), 0)
            self.assertEqual(len(list(Path(directory).glob("*.svg"))), 1)
            with self.assertRaisesRegex(SystemExit, "absent from selected charts"):
                report.main(args[:-1] + ["missing"])


if __name__ == "__main__":
    unittest.main()
