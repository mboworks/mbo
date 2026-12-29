# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Checks for paired measurements and reproducible Tembo artifacts."""

import contextlib
import copy
import io
from pathlib import Path
import tempfile
import unittest

import generate


def artifact():
    runs = []
    for variant, scale in (("baseline", 1), ("candidate", 0.5)):
        for repetition, value in enumerate((12, 10, 11, 90, 13, 20, 40, 60, 80)):
            runs.append({
                "variant": variant,
                "round": repetition,
                "result": {
                    "context": {"compiler_name": "Clang", "compiler_version": "23.1.5"},
                    "benchmarks": [{
                        "run_type": "iteration", "run_name": "BmHash64<tembo_5_4>/64",
                        "cpu_time": value * scale, "time_unit": "ns",
                        "bytes_per_second": (repetition + 1) * 1024**3 / scale,
                    }],
                },
            })
    return {"runs": runs}


class GenerateTest(unittest.TestCase):
    def test_aggregates_cpu_and_throughput_in_the_correct_directions(self):
        result = generate.summarize(artifact())["BmHash64<tembo_5_4>/64"]
        self.assertEqual(result["cpu"], (11, 5.5))
        self.assertEqual(result["throughput"], (8, 16))

    def test_rejects_missing_and_duplicate_paired_rounds(self):
        data = artifact()
        data["runs"].pop()
        with self.assertRaisesRegex(ValueError, "nine paired"):
            generate.summarize(data)
        data = artifact()
        data["runs"].append(copy.deepcopy(data["runs"][0]))
        with self.assertRaisesRegex(ValueError, "duplicate"):
            generate.summarize(data)

    def test_rejects_changed_toolchain_or_invalid_observations(self):
        for field, value in (("compiler_version", "22.1.8"), ("host_name", "another-host")):
            with self.subTest(field=field):
                data = artifact()
                data["runs"][0]["result"]["context"][field] = value
                with self.assertRaisesRegex(ValueError, "machine, compiler"):
                    generate.summarize(data)
        data = artifact()
        data["runs"][0]["result"]["benchmarks"][0]["cpu_time"] = float("nan")
        with self.assertRaisesRegex(ValueError, "invalid benchmark"):
            generate.summarize(data)

    def test_full_sweep_requires_every_variant_and_size(self):
        with self.assertRaisesRegex(ValueError, "64 exact sizes"):
            generate.check_complete(generate.summarize(artifact()))

    def test_committed_artifacts_regenerate_identically(self):
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory)
            document = destination / "report.md"
            with contextlib.redirect_stderr(io.StringIO()):
                generate.generate(destination, document)
            self.assertEqual(document.read_bytes(), (generate.ROOT.parent / "tembo_quality_20261229.md").read_bytes())
            files = sorted(path for path in destination.iterdir() if path != document)
            self.assertEqual(sum(path.suffix == ".svg" for path in files), 15)
            self.assertEqual(sum(path.suffix == ".csv" for path in files), 6)
            for path in files:
                with self.subTest(artifact=path.name):
                    self.assertEqual(path.read_bytes(), (generate.ROOT / path.name).read_bytes())

    def test_length_modes_are_paired_within_each_round(self):
        runs = []
        for source in artifact()["runs"][:9]:
            result = copy.deepcopy(source["result"])
            enabled = copy.deepcopy(result["benchmarks"][0])
            enabled["run_name"] = enabled["run_name"].replace(">", "_L>")
            enabled["cpu_time"] *= 2
            enabled["bytes_per_second"] /= 2
            result["benchmarks"].append(enabled)
            runs.append({"round": source["round"], "result": result})
        result = generate.summarize_length({"runs": runs})["BmHash64<tembo_5_4>/64"]
        self.assertEqual(result["cpu"], (11, 22))
        self.assertEqual(result["throughput"], (8, 4))
        runs[0]["result"]["benchmarks"].pop()
        with self.assertRaisesRegex(ValueError, "nine paired"):
            generate.summarize_length({"runs": runs})

    def test_current_charts_compare_all_variants_without_historical_values(self):
        summary = {f"BmHash64<{algo}>/64": {"cpu": (1000, index + 1), "throughput": (1, 1)}
                   for index, algo in enumerate(generate.ALGORITHMS)}
        specs = dict(generate.chart_specs("macos", summary, summary))
        absolute = specs["macos-latency.svg"]
        relative = specs["macos-relative-cost.svg"]
        self.assertEqual(len(absolute["data"]), 11)
        self.assertEqual(len(set(absolute["palette"])), 11)
        for index, algo in enumerate(generate.ALGORITHMS):
            self.assertEqual(absolute["data"][algo[6:]]["64"]["best"], index + 1)
            self.assertEqual(relative["data"][algo[6:]]["64"]["best"], 100 * (index + 1))
        for arguments in specs.values():
            self.assertNotIn("unchanged", arguments["data"])

    def test_range_rankings_follow_current_cpu_times(self):
        summary = {f"BmHash64<{algo}>/{upper}": {"cpu": (100 - index, index + 1), "throughput": (1, 1)}
                   for index, algo in enumerate(generate.ALGORITHMS) for _, upper in generate.RANGES}
        rows = generate.range_rankings(summary)
        self.assertEqual(len(rows), 8)
        for row in rows:
            self.assertIn(generate.ALGORITHMS[0], row[2])
            self.assertIn(generate.ALGORITHMS[1], row[3])
            self.assertIn("+100.00%", row[3])
        text = generate.csv_text(summary)
        self.assertNotIn("before", text)
        self.assertIn("cpu_vs_fastest_percent", text)

    def test_length_modes_retain_complete_matching_inputs_and_sources(self):
        import hashlib
        import json
        import lzma

        sources = set()
        for platform in generate.PLATFORMS:
            current = generate.load_platform(platform)
            modes = generate.load_length_platform(platform, current)
            self.assertEqual(len(modes), 246)
            for part in range(3):
                with lzma.open(generate.ROOT / f"length-{platform}-{part}.json.xz", "rt") as stream:
                    provenance = json.load(stream)["provenance"]
                self.assertEqual(provenance["modes"], {"unsuffixed": "disabled", "_L": "enabled"})
                sources.add((provenance["header_sha256"], provenance["harness_sha256"]))
        self.assertEqual(len(sources), 1)
        with lzma.open(generate.ROOT / "sources.json.xz", "rt") as stream:
            snapshots = json.load(stream)
        self.assertEqual(sources, {tuple(hashlib.sha256(snapshots[key].encode()).hexdigest()
                                        for key in ("hash_tembo.h", "length-benchmark.cc"))})

    def test_quality_scores_derive_from_retained_complete_logs(self):
        import json
        import lzma

        quality = json.loads((generate.ROOT / "quality.json").read_text())
        for phase in ("before", "after"):
            for algo in generate.ALGORITHMS:
                entry = quality[phase][algo]
                with self.subTest(phase=phase, algorithm=algo):
                    with lzma.open(generate.ROOT / entry["log"], "rt") as stream:
                        parsed = generate.REPORT._parse_smhasher(stream.read())
                    for key in ("verdict", "passed", "total", "failures"):
                        self.assertEqual(entry[key], parsed[key])


if __name__ == "__main__":
    unittest.main()
