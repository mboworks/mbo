# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Regression tests for captured SMHasher3 quality summaries."""

import unittest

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


if __name__ == "__main__":
    unittest.main()
