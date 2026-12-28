# SPDX-License-Identifier: Apache-2.0

import copy
import json
import lzma
import math
import unittest

from generate import BEGIN, END, PLATFORMS, ROOT, summarize, table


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

    def test_rejects_invalid_timing(self):
        data = artifact()
        data["runs"][0]["result"]["benchmarks"][1]["cpu_time"] = math.nan
        with self.assertRaisesRegex(ValueError, "invalid CPU"):
            summarize(data)

    def test_retained_rounds_reproduce_both_headline_tables(self):
        headline = []
        for platform, label in PLATFORMS.items():
            with lzma.open(ROOT / f"{platform}.json.xz", "rt") as stream:
                rows = summarize(json.load(stream))
            for name, baseline, candidate, change in rows:
                if name == "BmHash64<fambo>/64":
                    headline.append((label, baseline, candidate, change))
        self.assertEqual(len(headline), len(PLATFORMS))
        expected = table(headline)
        for document in (ROOT.parent.parent / "README.md", ROOT.with_suffix(".md")):
            with self.subTest(document=document.name):
                actual = document.read_text().split(BEGIN)[1].split(END)[0].strip()
                self.assertEqual(actual, expected)


if __name__ == "__main__":
    unittest.main()
