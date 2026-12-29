# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Reproduce the Tembo quality report, full performance tables, and charts."""

import csv
import importlib.util
import io
import json
import lzma
import math
from pathlib import Path
import re
import statistics


ROOT = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("hash_report", ROOT.parent / "hash_benchmark_report.py")
REPORT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(REPORT)
ALGORITHMS = tuple(REPORT._ORDER_TEMBO)
TARGETS = ("tembo_5_4", "tembo_6_4", "tembo_8_8")
CONTROLS = ("tembo_3_4", "tembo_4_4")
EXTRAS = tuple(name for name in ALGORITHMS if name not in TARGETS + CONTROLS)
PLATFORMS = {
    "macos": "macOS / M5 Pro / Clang 23.1.5",
    "linux-clang": "Linux / Ryzen 9 9950X / Clang 23.1.7",
    "linux-gcc": "Linux / Ryzen 9 9950X / GCC 15.2.0",
}
CASE = re.compile(r"BmHash64(?P<mixed>Throughput)?<(?P<algo>tembo_\d+_\d+)>/(?P<key>.+)")


def signature(context):
    return tuple(context.get(key) for key in (
        "host_name", "num_cpus", "compiler_name", "compiler_version", "compiler_version_extra",
        "standard_library", "standard_library_version", "standard_library_release", "cplusplus",
        "library_version", "library_build_type",
    ))


def summarize(artifact):
    groups = {}
    signatures = set()
    for run in artifact["runs"]:
        variant, repetition = run["variant"], run["round"]
        if variant not in ("baseline", "candidate") or repetition not in range(9):
            raise ValueError("unexpected variant or repetition")
        signatures.add(signature(run["result"]["context"]))
        for row in run["result"]["benchmarks"]:
            if row.get("run_type") != "iteration":
                continue
            match = CASE.fullmatch(row["run_name"])
            if not match or match["algo"] not in ALGORITHMS:
                raise ValueError("unexpected benchmark case")
            cpu, speed = row["cpu_time"], row["bytes_per_second"]
            if row.get("error_occurred") or row["time_unit"] != "ns" or not all(
                    math.isfinite(value) and value > 0 for value in (cpu, speed)):
                raise ValueError("invalid benchmark observation")
            samples = groups.setdefault((row["run_name"], variant), {})
            if repetition in samples:
                raise ValueError("duplicate repetition")
            samples[repetition] = (cpu, speed)
    if len(signatures) != 1:
        raise ValueError("machine, compiler, or standard library changed")
    result = {}
    for name in sorted({name for name, _ in groups}):
        values = []
        for variant in ("baseline", "candidate"):
            samples = groups.get((name, variant), {})
            if set(samples) != set(range(9)):
                raise ValueError("each case requires nine paired rounds")
            cpu = statistics.fmean(sorted(value[0] for value in samples.values())[:3])
            speed = statistics.fmean(sorted((value[1] for value in samples.values()), reverse=True)[:3])
            values.append((cpu, speed / 1024**3))
        result[name] = {"cpu": (values[0][0], values[1][0]), "throughput": (values[0][1], values[1][1])}
    return result


def check_complete(summary):
    exact_sizes = None
    for algo in ALGORITHMS:
        sizes = {int(CASE.fullmatch(name)["key"]) for name in summary
                 if name.startswith(f"BmHash64<{algo}>/")}
        if len(sizes) != 64 or min(sizes) != 1 or max(sizes) != 4096:
            raise ValueError(f"{algo}: expected all 64 exact sizes")
        if exact_sizes is not None and sizes != exact_sizes:
            raise ValueError("exact-size sets differ between algorithms")
        exact_sizes = sizes
        for distribution in ("Short", "Web"):
            if sum(name.startswith(f"BmHash64Throughput<{algo}>/{distribution}:") for name in summary) != 9:
                raise ValueError(f"{algo}: expected nine {distribution} bounds")


def load_platform(platform):
    parts = []
    for part in range(3):
        with lzma.open(ROOT / f"{platform}-{part}.json.xz", "rt") as stream:
            parts.append(json.load(stream))
    if any(part["provenance"]["binaries"] != parts[0]["provenance"]["binaries"] for part in parts):
        raise ValueError("benchmark binaries changed between raw-data parts")
    artifact = {"runs": [run for part in parts for run in part["runs"]]}
    summary = summarize(artifact)
    check_complete(summary)
    return summary


def change(before, after):
    return 100 * (after / before - 1)


def markdown(headers, rows):
    return REPORT._md_table(headers, rows, ["l"] + ["r"] * (len(headers) - 1))


def chart_specs(platform, summary):
    label = PLATFORMS[platform]
    absolute = {}
    for algo in TARGETS:
        for index, variant in enumerate(("before", "after")):
            absolute[f"{algo[6:]} {variant}"] = {
                name.rsplit("/", 1)[1]: {"best": values["cpu"][index]}
                for name, values in summary.items() if name.startswith(f"BmHash64<{algo}>/")
            }
    yield f"{platform}-latency.svg", {
        "data": absolute, "algos": list(absolute), "title": f"Target variants: CPU cost - {label}",
        "subtitle": "64 exact sizes; mean fastest 3 of 9 paired rounds; lower is better",
        "y_label": "CPU ns / hash",
    }
    for group, algorithms in (("primary", TARGETS + CONTROLS), ("extra", EXTRAS)):
        relative = {}
        for algo in algorithms:
            relative[algo[6:]] = {
                name.rsplit("/", 1)[1]: {"best": 100 * values["cpu"][1] / values["cpu"][0]}
                for name, values in summary.items() if name.startswith(f"BmHash64<{algo}>/")
            }
        relative["unchanged"] = {size: {"best": 100} for size in next(iter(relative.values()))}
        yield f"{platform}-{group}-ratio.svg", {
            "data": relative, "algos": list(relative), "title": f"{group.title()} variants: relative cost - {label}",
            "subtitle": "100% is unchanged; lower is less CPU time", "linear_y": True,
            "y_label": "After / before (%)",
        }
    for distribution in ("Short", "Web"):
        relative = {}
        for algo in TARGETS + CONTROLS:
            relative[algo[6:]] = {
                name.rsplit(":", 1)[1]: {"best": 100 * values["throughput"][1] / values["throughput"][0]}
                for name, values in summary.items()
                if name.startswith(f"BmHash64Throughput<{algo}>/{distribution}:")
            }
        relative["unchanged"] = {size: {"best": 100} for size in next(iter(relative.values()))}
        yield f"{platform}-{distribution.lower()}.svg", {
            "data": relative, "algos": list(relative), "title": f"{distribution} bounded throughput - {label}",
            "subtitle": "100% is unchanged; higher is more bytes per second", "linear_y": True,
            "y_label": "After / before (%)", "x_label": "Maximum key length (bytes)",
        }


def csv_text(summary):
    stream = io.StringIO(newline="")
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(["case", "before_cpu_ns", "after_cpu_ns", "cpu_change_percent",
                     "before_GiB_per_second", "after_GiB_per_second", "throughput_change_percent"])
    for name, values in sorted(summary.items()):
        before, after = values["cpu"]
        speed_before, speed_after = values["throughput"]
        writer.writerow([name, f"{before:.9f}", f"{after:.9f}", f"{change(before, after):.6f}",
                         f"{speed_before:.9f}", f"{speed_after:.9f}", f"{change(speed_before, speed_after):.6f}"])
    return stream.getvalue()


def full_report(quality, configurations, results):
    rows = []
    for algo in ALGORITHMS:
        before, after = quality["before"][algo], quality["after"][algo]
        rows.append([f"`{algo}`", f"[{before['passed']}/{before['total']}](tembo_quality_20261229/{before['log']})",
                     f"[{after['passed']}/{after['total']}](tembo_quality_20261229/{after['log']})", after["verdict"],
                     "enabled" if configurations[algo]["seed_length_mixing"] else "disabled"])
    modes = []
    for algo in ALGORITHMS:
        row = [f"`{algo}`"]
        for key in ("length_disabled", "length_enabled"):
            entry = quality[key][algo]
            row.append(f"{entry['passed']}/{entry['total']}" if entry.get("total") else f"{entry['verdict']} (focused)")
        modes.append(row)
    parts = ["# Tembo quality and performance", "",
             "Full SMHasher3 batteries and paired measurements for all 11 registered Tembo configurations.", "",
             "## Quality", "", markdown(["Variant", "Before", "After", "Result", "Initial length mixing"], rows), "",
             "The default configurations use `kSecretLoopInit=false`. The initial length choice is exposed by",
             "`Algorithm::kSeedLengthMixing` and can be overridden with the fourth template argument.", "",
             "### What changed", "",
             "- Default configurations above five lanes mix the original input length into the initial state.",
             "  The measured five-lane/four-constant configuration passes without this operation.",
             "- Bulk lanes reusing a constant receive distinct initial states. Swapping blocks between repeated",
             "  lanes previously produced identical outputs in four wide configurations; regression tests cover those inputs.",
             "- The quality-summary parser accepts nested permutation indices and retains following failure families.", "",
             "`SeedZeroes [1280]` identifies the test covering zero-filled keys of lengths 1 through 1280 bytes.",
             "The original `_6_4` and `_8_8` logs contain four permutation failures plus this seed-zero failure.",
             "Their earlier empty failure lists came from the parser stopping at nested brackets.", "",
             "## Length-mixing configuration", "",
             "Unconditional initial length mixing also passes 188/188 for `_3_4` and `_4_4`.",
             "Repeated M5 measurements show a measurable cost at several medium lengths, so their default remains disabled.",
             "Removing the tail length term while mixing length initially fails `_3_4` permutation checks.",
             "The named compile-time override supports experiments without a runtime policy lookup.", "",
             markdown(["Variant", "Length disabled", "Length enabled"], modes), "",
             "A numeric score is a complete 188-test battery. Focused checks comprise Sanity, Permutation, and SeedZeroes;",
             "they establish the listed failures without claiming a complete score for that mode.", "",
             "## Performance", "",
             "Each profile covers all 64 exact lengths from 1 through 4096 bytes, plus nine Short and nine Web bounds",
             "for every variant: 902 cases in each of nine paired baseline/candidate rounds.",
             "CPU timings use the mean fastest three samples; throughput uses the mean highest three.",
             "Each machine runs performance measurements separately from SMHasher3 and builds.",
             "All three final campaigns measure the complete final configuration policy.", ""]
    for platform, summary in results.items():
        label = PLATFORMS[platform]
        parts += [f"### {label}", "",
                  f"![Target CPU costs](tembo_quality_20261229/{platform}-latency.svg)", "",
                  f"![Primary CPU ratios](tembo_quality_20261229/{platform}-primary-ratio.svg)", "",
                  f"![Additional variant CPU ratios](tembo_quality_20261229/{platform}-extra-ratio.svg)", "",
                  f"![Short throughput ratios](tembo_quality_20261229/{platform}-short.svg)", "",
                  f"![Web throughput ratios](tembo_quality_20261229/{platform}-web.svg)", "",
                  f"[All 902 cases as CSV](tembo_quality_20261229/{platform}.csv)", "",
                  "<details>", "<summary>All 64 target-variant CPU measurements, ns/hash</summary>", ""]
        sizes = sorted(int(name.rsplit("/", 1)[1]) for name in summary
                       if name.startswith(f"BmHash64<{TARGETS[0]}>/"))
        headers = ["Bytes"]
        for algo in TARGETS:
            headers += [f"{algo[6:]} before", f"{algo[6:]} after", f"{algo[6:]} change"]
        table = []
        for size in sizes:
            row = [str(size)]
            for algo in TARGETS:
                before, after = summary[f"BmHash64<{algo}>/{size}"]["cpu"]
                row += [f"{before:.3f}", f"{after:.3f}", f"{change(before, after):+.2f}%"]
            table.append(row)
        parts += [markdown(headers, table), "", "</details>", ""]
    parts += ["## Reproduction and retained evidence", "",
              "- [Quality scores and provenance](tembo_quality_20261229/quality.json).",
              "- [Compiled configuration metadata](tembo_quality_20261229/configurations.json).",
              "- [Nine-round performance runner](tembo_quality_20261229/compare.py).",
              "- [Report generator](tembo_quality_20261229/generate.py).",
              "- [Frozen source snapshots](tembo_quality_20261229/sources.json.xz).",
              "- [Length-policy timing experiments](tembo_quality_20261229/length-policy.json.xz).", "",
              "The generator reads retained raw rounds and uses the existing `hash_benchmark_report.py` SVG renderer.",
              "`pack.py RAW_DIRECTORY OUTPUT_PREFIX` retains nine paired rounds in three compressed files.",
              "Run `python3 mbo/hash/measurements/tembo_quality_20261229/generate.py` to regenerate the report, CSVs, and charts.",
              "SMHasher3 uses the repository's pinned revision and actual mbo headers through its registration plugin.",
              "The Linux build reuses the existing test libraries and cached compilers; no new LLVM distributions are downloaded.", ""]
    return "\n".join(parts)


def generate(destination, document):
    destination.mkdir(parents=True, exist_ok=True)
    quality = json.loads((ROOT / "quality.json").read_text())
    configurations = json.loads((ROOT / "configurations.json").read_text())
    results = {platform: load_platform(platform) for platform in PLATFORMS}
    for platform, summary in results.items():
        (destination / f"{platform}.csv").write_text(csv_text(summary))
        for name, arguments in chart_specs(platform, summary):
            REPORT._svg_plot(path=str(destination / name), **arguments)
    document.write_text(full_report(quality, configurations, results))


if __name__ == "__main__":
    generate(ROOT, ROOT.parent / "tembo_quality_20261229.md")
