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
            self.assertEqual(sum(path.suffix == ".csv" for path in files), 3)
            for path in files:
                with self.subTest(artifact=path.name):
                    self.assertEqual(path.read_bytes(), (generate.ROOT / path.name).read_bytes())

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
