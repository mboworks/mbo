# SPDX-License-Identifier: Apache-2.0

import copy
import contextlib
import io
import math
import shutil
import unittest
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest import mock

import generate
from generate import (
    BEGIN, END, DETAILS_BEGIN, DETAILS_END,
    PLATFORMS, ROOT, chart_specs, full_report, load_platform, platform_results,
    render_charts, renderer, summarize, table,
)


def artifact():
    runs = []
    for variant, scale in (("baseline", 1), ("candidate", 0.5)):
        for repetition, value in enumerate((12, 10, 11, 90, 13, 20, 40, 60, 80)):
            runs.append({
                "variant": variant,
                "round": repetition,
                "result": {
                    "context": {"compiler_name": "Clang", "compiler_version": "23.1.5"},
                    "benchmarks": [
                        {"run_type": "aggregate", "cpu_time": 0},
                        {"run_type": "iteration", "run_name": "case", "cpu_time": value * scale, "time_unit": "ns"},
                    ],
                },
            })
    return {"runs": runs}


class GenerateTest(unittest.TestCase):
    def test_uses_fastest_three_raw_samples(self):
        self.assertEqual(summarize(artifact()), [("case", 11, 5.5, -50)])

    def test_rejects_missing_or_duplicate_rounds(self):
        data = artifact()
        data["runs"].pop()
        with self.assertRaisesRegex(ValueError, "nine paired"):
            summarize(data)
        data = artifact()
        data["runs"].append(copy.deepcopy(data["runs"][0]))
        with self.assertRaisesRegex(ValueError, "duplicate"):
            summarize(data)

    def test_rejects_changed_compiler(self):
        data = artifact()
        data["runs"][0]["result"]["context"]["compiler_version"] = "22.1.8"
        with self.assertRaisesRegex(ValueError, "compiler"):
            summarize(data)

    def test_rejects_changed_machine(self):
        data = artifact()
        data["runs"][0]["result"]["context"]["host_name"] = "different-host"
        with self.assertRaisesRegex(ValueError, "compiler or standard library"):
            summarize(data)

    def test_rejects_invalid_timing(self):
        data = artifact()
        data["runs"][0]["result"]["benchmarks"][1]["cpu_time"] = math.nan
        with self.assertRaisesRegex(ValueError, "invalid CPU"):
            summarize(data)

    def test_throughput_uses_highest_three_samples_and_gib_units(self):
        data = artifact()
        for run in data["runs"]:
            row = run["result"]["benchmarks"][1]
            row["run_name"] = "BmHash64Throughput<fambo>/Short:128"
            scale = 1 if run["variant"] == "baseline" else 2
            row["bytes_per_second"] = (1, 1, 1, 2, 3, 4, 5, 6, 7)[run["round"]] * scale * 1024**3
        self.assertEqual(summarize(data, throughput=True), [("BmHash64Throughput<fambo>/Short:128", 6, 12, 100)])

    def test_retained_rounds_reproduce_report_headline_table(self):
        headline = []
        for platform, label in PLATFORMS.items():
            rows = summarize(load_platform(platform))
            for name, baseline, candidate, change in rows:
                if name == "BmHash64<fambo>/64":
                    headline.append((label, baseline, candidate, change))
        self.assertEqual(len(headline), len(PLATFORMS))
        expected = table(headline)
        actual = ROOT.with_suffix(".md").read_text().split(BEGIN)[1].split(END)[0].strip()
        self.assertEqual(actual, expected)

    def test_complete_dense_size_and_distribution_coverage(self):
        for platform, result in platform_results().items():
            with self.subTest(platform=platform):
                exact = [row for row in result["cpu"] if row[0].startswith("BmHash64<fambo>/")]
                self.assertEqual(len(exact), 64)
                self.assertEqual({row[0].rsplit("/", 1)[1] for row in exact} & {"1", "64", "4096"}, {"1", "64", "4096"})
                for distribution in ("Short", "Web"):
                    self.assertEqual(sum(f"/{distribution}:" in row[0] for row in result["throughput"]), 9)

    def test_reference_curves_have_only_measured_points(self):
        for filename, specification in chart_specs(platform_results()):
            if filename.endswith("-cpu.svg"):
                self.assertEqual(len(specification["data"]["before"]), 64)
                self.assertEqual(len(specification["data"]["after"]), 64)
                self.assertEqual(len(specification["data"]["mumbo"]), 22)
            if filename.endswith(("-short.svg", "-web.svg")):
                self.assertTrue(all(len(curve) == 9 for curve in specification["data"].values()))

    def test_generated_full_tables_are_current(self):
        results = platform_results()
        expected = full_report(results)
        actual = ROOT.with_suffix(".md").read_text().split(DETAILS_BEGIN)[1].split(DETAILS_END)[0].strip()
        self.assertEqual(actual, expected)

    def test_generation_leaves_library_readme_unchanged(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "mbo/hash/measurements" / ROOT.name
            output.mkdir(parents=True)
            for source in ROOT.glob("*.json.xz"):
                shutil.copyfile(source, output / source.name)
            shutil.copyfile(ROOT.with_suffix(".md"), output.with_suffix(".md"))
            shutil.copyfile(ROOT.parent / "hash_benchmark_report.py", output.parent / "hash_benchmark_report.py")
            readme = output.parent.parent / "README.md"
            original = "# General hash library documentation\n"
            readme.write_text(original)
            with mock.patch.object(generate, "ROOT", output), contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                generate.main()
            self.assertEqual(readme.read_text(), original)

    def test_linear_axis_includes_the_largest_value(self):
        for value in (0.42, 1.02, 2.4, 3.6, 10.3):
            with self.subTest(value=value):
                self.assertGreaterEqual(renderer()._linear_ticks(value)[-1], value)

    def test_charts_reproduce_exactly_and_all_points_fit(self):
        with tempfile.TemporaryDirectory() as directory, contextlib.redirect_stderr(io.StringIO()):
            output = Path(directory)
            render_charts(platform_results(), output)
            generated = sorted(output.glob("*.svg"))
            self.assertEqual(len(generated), 13)
            for path in generated:
                with self.subTest(chart=path.name):
                    self.assertEqual(path.read_bytes(), (ROOT / path.name).read_bytes())
                    root = ET.fromstring(path.read_bytes())
                    if path.name == "relative-cost.svg":
                        self.assertEqual(len(root.findall("{http://www.w3.org/2000/svg}circle")), 7)
                    self.assertTrue(root.findall("{http://www.w3.org/2000/svg}polyline"))
                    for line in root.findall("{http://www.w3.org/2000/svg}polyline"):
                        for point in line.attrib["points"].split():
                            x_coord, y_coord = map(float, point.split(","))
                            self.assertGreaterEqual(x_coord, 66)
                            self.assertLessEqual(x_coord, 948)
                            self.assertGreaterEqual(y_coord, 62)
                            self.assertLessEqual(y_coord, 508)


if __name__ == "__main__":
    unittest.main()
