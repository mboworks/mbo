# SPDX-License-Identifier: Apache-2.0
"""Regenerate the Fambo comparison tables and CSV from retained raw rounds."""

import csv
import json
import lzma
import math
from pathlib import Path
import statistics


ROOT = Path(__file__).resolve().parent
PLATFORMS = {
    "macos": "macOS / M5 Pro / Clang 23.1.5",
    "linux-clang": "Linux / 9950X / Clang 23.1.7",
    "linux-gcc": "Linux / 9950X / GCC 15.2.0",
}
BEGIN = "<!-- BEGIN FAMBO TUNING RESULTS -->"
END = "<!-- END FAMBO TUNING RESULTS -->"


def summarize(artifact):
    groups = {}
    signatures = set()
    for run in artifact["runs"]:
        variant, repetition = run["variant"], run["round"]
        if variant not in ("baseline", "candidate") or repetition not in range(9):
            raise ValueError("unexpected variant or repetition")
        context = run["result"]["context"]
        signatures.add(tuple(context.get(key) for key in (
            "compiler_name", "compiler_version", "standard_library", "standard_library_version",
        )))
        for row in run["result"]["benchmarks"]:
            if row.get("run_type") != "iteration":
                continue
            value = row["cpu_time"]
            if row.get("error_occurred") or row["time_unit"] != "ns" or not math.isfinite(value) or value <= 0:
                raise ValueError("invalid CPU timing")
            name = row["run_name"]
            samples = groups.setdefault((name, variant), {})
            if repetition in samples:
                raise ValueError("duplicate repetition")
            samples[repetition] = value
    if len(signatures) != 1:
        raise ValueError("compiler or standard library changed between rounds")
    names = sorted({name for name, _ in groups})
    result = []
    for name in names:
        values = []
        for variant in ("baseline", "candidate"):
            samples = groups.get((name, variant), {})
            if set(samples) != set(range(9)):
                raise ValueError("each case requires nine paired rounds")
            values.append(statistics.fmean(sorted(samples.values())[:3]))
        baseline, candidate = values
        result.append((name, baseline, candidate, 100 * (candidate / baseline - 1)))
    return result


def table(rows):
    cells = [("Platform / compiler", "Before (ns)", "After (ns)", "Time reduction")]
    cells.extend((label, f"{baseline:.3f}", f"{candidate:.3f}", f"{-change:.1f}%")
                 for label, baseline, candidate, change in rows)
    widths = [max(len(row[index]) for row in cells) for index in range(4)]
    lines = ["| " + " | ".join(value.ljust(width) for value, width in zip(cells[0], widths)) + " |"]
    lines.append("| " + " | ".join("-" * (width - 1) + (":" if index else "-")
                                     for index, width in enumerate(widths)) + " |")
    lines.extend("| " + " | ".join(value.ljust(width) if index == 0 else value.rjust(width)
                                    for index, (value, width) in enumerate(zip(row, widths))) + " |"
                 for row in cells[1:])
    return "\n".join(lines)


def main():
    headline = []
    csv_rows = []
    for platform, label in PLATFORMS.items():
        with lzma.open(ROOT / f"{platform}.json.xz", "rt") as stream:
            rows = summarize(json.load(stream))
        for name, baseline, candidate, change in rows:
            csv_rows.append((platform, name, baseline, candidate, change))
            if name == "BmHash64<fambo>/64":
                headline.append((label, baseline, candidate, change))
    if len(headline) != len(PLATFORMS):
        raise ValueError("missing 64-byte comparison")
    with (ROOT / "summary.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("platform", "benchmark", "baseline_cpu_ns", "candidate_cpu_ns", "time_change_percent"))
        writer.writerows(csv_rows)
    rendered = table(headline)
    for document in (ROOT.parent.parent / "README.md", ROOT.with_suffix(".md")):
        text = document.read_text()
        before, remainder = text.split(BEGIN)
        _, after = remainder.split(END)
        document.write_text(before + BEGIN + "\n\n" + rendered + "\n\n" + END + after)
    print(rendered)


if __name__ == "__main__":
    main()
