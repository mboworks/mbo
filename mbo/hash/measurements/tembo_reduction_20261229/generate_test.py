# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Verify paired reduction measurements, quality scope, and generated charts."""

import contextlib
import io
import json
import lzma
from pathlib import Path
import sys
import tempfile
import unittest

import generate

sys.path.insert(0, str(generate.ROOT.parents[3] / "tools"))
from generated_artifacts import content_digest


class ReductionTest(unittest.TestCase):
    def test_pairing_and_range_selection(self):
        profile = {"algorithms": {
            "tembo_3_4": {"exact": [{"bytes": 16, "cpu_ns": 2}, {"bytes": 64, "cpu_ns": 8}]},
            "tembo_3_4_X": {"exact": [{"bytes": 16, "cpu_ns": 2}, {"bytes": 64, "cpu_ns": 2}]}}}
        self.assertEqual(generate.percent(profile, "tembo_3_4", "exact"), -50)
        self.assertEqual(generate.percent(profile, "tembo_3_4", "exact", 48), -75)
        with self.assertRaisesRegex(ValueError, "empty comparison"):
            generate.percent(profile, "tembo_3_4", "exact", 128)

    def test_all_profiles_are_complete_and_match_quality_sources(self):
        data = generate.payload()
        self.assertEqual(len(data["algorithms"]), 24)
        metadata = data['algorithm_metadata']
        self.assertEqual(len(metadata), 24)
        self.assertEqual(sum(row['quality'] == 'pass' for row in metadata.values()), 23)
        self.assertEqual(metadata['tembo_5_4_X']['quality'], 'fail')
        self.assertEqual(metadata['tembo_4_4_X']['quality_label'], 'PASS 188/188')
        self.assertEqual(metadata['rapidhash']['license'], 'MIT')
        self.assertTrue(metadata['rapidhash']['notice_required'])
        self.assertEqual(len({profile["revision"] for profile in data["profiles"].values()}), 1)
        for platform, profile in data["profiles"].items():
            with self.subTest(platform=platform):
                self.assertEqual(sum(len(points) for cases in profile["algorithms"].values()
                                     for points in cases.values()), 1968)
                self.assertIn(profile["context"]["compiler_version"], profile["label"])

    def test_relative_chart_uses_each_variants_own_control(self):
        data = generate.payload()
        for platform, profile in data["profiles"].items():
            name, chart = next(item for item in generate.chart_specs(platform, profile) if "relative" in item[0])
            self.assertIn("relative", name)
            self.assertEqual(set(chart["algos"]), {"multiply", *(f"{name}_X" for name in generate.TEMBO)})
            for algorithm in generate.TEMBO:
                control = {point["bytes"]: point["cpu_ns"] for point in profile["algorithms"][algorithm]["exact"]}
                for point in profile["algorithms"][f"{algorithm}_X"]["exact"]:
                    self.assertEqual(chart["data"][f"{algorithm}_X"][str(point["bytes"])]["best"],
                                     100 * point["cpu_ns"] / control[point["bytes"]])

    def test_focused_failure_is_not_reported_as_a_complete_battery(self):
        rows = {row[0]: row for row in generate.quality_rows()}
        self.assertEqual(len(rows), 11)
        self.assertIn("FAIL (focused)", rows["`tembo_5_4_X`"][1])
        self.assertNotIn("188", rows["`tembo_5_4_X`"][1])
        results = json.loads((generate.ROOT / "quality/results.json").read_text())
        self.assertNotIn("tembo_5_4_X", {entry["configuration"] for entry in results["full"]})

    def test_default_controls_pass_both_serializations(self):
        quality = generate.ROOT / "quality"
        for algorithm in generate.TEMBO:
            for endian, label in (("default", "LE"), ("nondefault", "BE")):
                name = f"control-{algorithm.removeprefix('tembo_')}-{endian}"
                entry = json.loads((quality / f"{name}.json").read_text())
                with self.subTest(algorithm=algorithm, endian=endian):
                    self.assertEqual(entry["returncode"], 0)
                    with lzma.open(quality / f"{name}.log.xz", "rt") as stream:
                        self.assertRegex(stream.read(), rf"Verification value {label} 0x[0-9A-F]+ .*PASS")

    def test_artifacts_regenerate_from_retained_raw_data(self):
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory) / generate.ROOT.name
            with contextlib.redirect_stderr(io.StringIO()):
                generate.generate(destination)
            files = list(destination.iterdir()) + [destination.with_suffix(".md")]
            self.assertEqual(len(files), 20)
            for artifact in files:
                expected = generate.ROOT / artifact.name if artifact.parent == destination else generate.ROOT.with_suffix(".md")
                with self.subTest(artifact=artifact.name):
                    self.assertEqual(content_digest(artifact), content_digest(expected))


if __name__ == "__main__":
    unittest.main()
