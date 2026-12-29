# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Checks matched measurements, source provenance, and reproducible artifacts."""

import contextlib
import copy
from html.parser import HTMLParser
import io
import json
from pathlib import Path
import tempfile
import unittest

import generate


def rounds():
    result = []
    for index, cpu in enumerate((9, 1, 8, 2, 7, 3, 6, 4, 5)):
        result.append({"round": index, "result": {"context": {"compiler_name": "Clang", "compiler_version": "23"},
                       "benchmarks": [{"run_type": "iteration", "run_name": "BmHash64<fambo>/64",
                                       "cpu_time": cpu, "bytes_per_second": (index + 1) * 1024**3, "time_unit": "ns"}]}})
    return result


class ComparisonTest(unittest.TestCase):
    def test_aggregates_cpu_and_throughput_in_the_correct_directions(self):
        point = generate.summarize(rounds())["fambo"]["exact"][0]
        self.assertEqual(point, {"bytes": 64, "cpu_ns": 2, "gib_per_second": 8})

    def test_rejects_missing_duplicate_or_incompatible_observations(self):
        with self.assertRaisesRegex(ValueError, "nine distinct rounds"):
            generate.summarize(rounds()[:-1])
        data = rounds()
        data[0]["result"]["benchmarks"] *= 2
        with self.assertRaisesRegex(ValueError, "duplicate observation"):
            generate.summarize(data)
        data = rounds()
        data[0]["result"]["context"]["compiler_version"] = "other"
        with self.assertRaisesRegex(ValueError, "compiler"):
            generate.summarize(data)
        data = rounds()
        data[0]["result"]["benchmarks"].clear()
        with self.assertRaisesRegex(ValueError, "nine matched"):
            generate.summarize(data)

    def test_rejects_invalid_units_values_and_algorithm_names(self):
        for field, value in (("time_unit", "ms"), ("cpu_time", float("nan")),
                             ("bytes_per_second", 0), ("run_name", "BmHash64<unknown>/64")):
            with self.subTest(field=field):
                data = rounds()
                data[0]["result"]["benchmarks"][0][field] = value
                with self.assertRaises(ValueError):
                    generate.summarize(data)

    def test_all_profiles_are_complete_and_match_source_provenance(self):
        data = generate.payload()
        self.assertEqual(len(data["algorithms"]), 16)
        self.assertEqual(len({profile["revision"] for profile in data["profiles"].values()}), 1)
        for platform, profile in data["profiles"].items():
            with self.subTest(platform=platform):
                self.assertIn(profile["context"]["compiler_version"], profile["label"])
                self.assertEqual(sum(len(points) for cases in profile["algorithms"].values() for points in cases.values()), 1312)
                altered = copy.deepcopy(profile["algorithms"])
                altered["fambo"]["short"].pop()
                with self.assertRaisesRegex(ValueError, "incomplete short"):
                    generate.check_complete(altered)
                altered = copy.deepcopy(profile["algorithms"])
                altered["fambo"]["short"][0]["bytes"] += 1
                with self.assertRaisesRegex(ValueError, "different workloads"):
                    generate.check_complete(altered)

    def test_report_charts_csvs_dataset_and_offline_html_regenerate(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            output = root / generate.ROOT.name
            document = root / f"{generate.ROOT.name}.md"
            viewer = root / "hash_visualizer.html"
            with contextlib.redirect_stderr(io.StringIO()):
                generate.generate(output, document, viewer)
            self.assertEqual(document.read_bytes(), generate.ROOT.with_suffix(".md").read_bytes())
            self.assertEqual(viewer.read_bytes(), (generate.MEASUREMENTS / viewer.name).read_bytes())
            files = list(output.iterdir())
            self.assertEqual(sum(path.suffix == ".svg" for path in files), 12)
            self.assertEqual(sum(path.suffix == ".csv" for path in files), 3)
            self.assertEqual(sum(path.suffix == ".json" for path in files), 4)
            for path in files:
                with self.subTest(file=path.name):
                    self.assertEqual(path.read_bytes(), (generate.ROOT / path.name).read_bytes())
                    self.assertLess(path.stat().st_size, 500 * 1024)
            self.assertLess(viewer.stat().st_size, 500 * 1024)

    def test_html_contains_the_complete_dataset_and_no_external_assets(self):
        class Assets(HTMLParser):
            def __init__(self):
                super().__init__()
                self.assets = []
                self.payload = []
                self.in_payload = False

            def handle_starttag(self, tag, attrs):
                attrs = dict(attrs)
                if tag in ("script", "link", "img"):
                    self.assets += [attrs[key] for key in ("src", "href") if key in attrs]
                if tag == "script" and attrs.get("id") == "measurement-data":
                    self.in_payload = True

            def handle_endtag(self, tag):
                if tag == "script":
                    self.in_payload = False

            def handle_data(self, text):
                if self.in_payload:
                    self.payload.append(text)

        parser = Assets()
        parser.feed((generate.MEASUREMENTS / "hash_visualizer.html").read_text())
        self.assertEqual(parser.assets, [])
        self.assertEqual(json.loads("".join(parser.payload)), generate.payload())


if __name__ == "__main__":
    unittest.main()
