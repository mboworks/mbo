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
LENGTH_VARIANTS = ("tembo_3_4", "tembo_4_4", "tembo_5_4")
RANGES = ((1, 16), (17, 32), (33, 64), (65, 128), (129, 256), (257, 512), (513, 1024), (1025, 4096))
PALETTE = ("#2563eb", "#dc2626", "#059669", "#d97706", "#7c3aed", "#0891b2",
           "#be185d", "#4b5563", "#65a30d", "#a16207", "#111827")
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


def summarize_length(artifact):
    converted = []
    for run in artifact["runs"]:
        for enabled in (False, True):
            rows = []
            for row in run["result"]["benchmarks"]:
                if row.get("run_type") != "iteration":
                    continue
                match = re.fullmatch(r"(BmHash64(?:Throughput)?<)(tembo_[345]_4)(_L)?(>/.+)", row["run_name"])
                if not match:
                    raise ValueError("unexpected length-mode case")
                if bool(match[3]) == enabled:
                    rows.append({**row, "run_name": match[1] + match[2] + match[4]})
            converted.append({"round": run["round"], "variant": "candidate" if enabled else "baseline",
                              "result": {"context": run["result"]["context"], "benchmarks": rows}})
    return summarize({"runs": converted})


def load_length_platform(platform, summary):
    parts = []
    for part in range(3):
        with lzma.open(ROOT / f"length-{platform}-{part}.json.xz", "rt") as stream:
            parts.append(json.load(stream))
    for key in ("binary_sha256", "header_sha256", "harness_sha256", "modes"):
        if any(part["provenance"][key] != parts[0]["provenance"][key] for part in parts):
            raise ValueError("length-mode executable or source changed")
    result = summarize_length({"runs": [run for part in parts for run in part["runs"]]})
    expected = {name for name in summary if CASE.fullmatch(name)["algo"] in LENGTH_VARIANTS}
    if set(result) != expected:
        raise ValueError("length modes require every exact size and distribution bound")
    return result


def markdown(headers, rows):
    return REPORT._md_table(headers, rows, ["l"] + ["r"] * (len(headers) - 1))


def chart_specs(platform, summary, length_summary):
    label = PLATFORMS[platform]
    absolute = {algo[6:]: {CASE.fullmatch(name)["key"]: {"best": values["cpu"][1]}
                          for name, values in summary.items() if name.startswith(f"BmHash64<{algo}>/")}
                for algo in ALGORITHMS}
    yield f"{platform}-latency.svg", {
        "data": absolute, "algos": list(absolute), "title": f"Working Tembo variants: CPU cost - {label}",
        "subtitle": "Current defaults; 64 exact sizes; lower is better",
        "y_label": "CPU ns / hash", "palette": PALETTE,
    }
    fastest = {size: min(series[size]["best"] for series in absolute.values())
               for size in next(iter(absolute.values()))}
    relative = {algo: {size: {"best": 100 * value["best"] / fastest[size]} for size, value in series.items()}
                for algo, series in absolute.items()}
    yield f"{platform}-relative-cost.svg", {
        "data": relative, "algos": list(relative), "title": f"Working Tembo variants: relative CPU cost - {label}",
        "subtitle": "100% is the fastest current variant at each length; lower is better", "linear_y": True,
        "y_label": "CPU time / fastest variant (%)", "palette": PALETTE, "linear_y_min": 100,
    }
    for distribution in ("Short", "Web"):
        throughput = {}
        for algo in ALGORITHMS:
            throughput[algo[6:]] = {
                name.rsplit(":", 1)[1]: {"best": values["throughput"][1]}
                for name, values in summary.items()
                if name.startswith(f"BmHash64Throughput<{algo}>/{distribution}:")
            }
        yield f"{platform}-{distribution.lower()}.svg", {
            "data": throughput, "algos": list(throughput), "title": f"Working Tembo variants: {distribution} mix - {label}",
            "subtitle": "Current defaults; higher is more bytes per second", "linear_y": True,
            "y_label": "GiB / second", "x_label": "Maximum key length (bytes)", "palette": PALETTE,
        }
    length = {algo[6:]: {CASE.fullmatch(name)["key"]: {"best": 100 * values["cpu"][1] / values["cpu"][0]}
                         for name, values in length_summary.items() if name.startswith(f"BmHash64<{algo}>/")
                         and int(CASE.fullmatch(name)["key"]) > 16}
              for algo in LENGTH_VARIANTS}
    yield f"{platform}-length-mixing.svg", {
        "data": length, "algos": list(length), "title": f"Initial length mixing: enabled / disabled - {label}",
        "subtitle": "Inputs above 16 bytes; 3/4, 4/4, 5/4 default to disabled; lower is less CPU time",
        "linear_y": True, "y_label": "Enabled / disabled CPU time (%)",
        "linear_y_min": 5 * math.floor(min(point["best"] for series in length.values()
                                         for point in series.values()) / 5),
    }


def csv_text(summary):
    stream = io.StringIO(newline="")
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(["case", "cpu_ns", "GiB_per_second", "cpu_vs_fastest_percent", "throughput_vs_fastest_percent"])
    peers = {}
    for name, values in summary.items():
        match = CASE.fullmatch(name)
        peers.setdefault((match["mixed"], match["key"]), []).append(values)
    for name, values in sorted(summary.items()):
        match = CASE.fullmatch(name)
        group = peers[match["mixed"], match["key"]]
        writer.writerow([name, f"{values['cpu'][1]:.9f}", f"{values['throughput'][1]:.9f}",
                         f"{100 * values['cpu'][1] / min(peer['cpu'][1] for peer in group):.6f}",
                         f"{100 * values['throughput'][1] / max(peer['throughput'][1] for peer in group):.6f}"])
    return stream.getvalue()


def length_csv_text(summary):
    stream = io.StringIO(newline="")
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(["case", "disabled_cpu_ns", "enabled_cpu_ns", "cpu_change_percent",
                     "disabled_GiB_per_second", "enabled_GiB_per_second", "throughput_change_percent"])
    for name, values in sorted(summary.items()):
        disabled, enabled = values["cpu"]
        speed_disabled, speed_enabled = values["throughput"]
        writer.writerow([name, f"{disabled:.9f}", f"{enabled:.9f}", f"{change(disabled, enabled):.6f}",
                         f"{speed_disabled:.9f}", f"{speed_enabled:.9f}",
                         f"{change(speed_disabled, speed_enabled):.6f}"])
    return stream.getvalue()


def exact_sizes(summary):
    return sorted(int(CASE.fullmatch(name)["key"]) for name in summary
                  if name.startswith(f"BmHash64<{ALGORITHMS[0]}>/"))


def range_rankings(summary):
    rows = []
    for lower, upper in RANGES:
        sizes = [size for size in exact_sizes(summary) if lower <= size <= upper]
        ranked = sorted((statistics.geometric_mean(summary[f"BmHash64<{algo}>/{size}"]["cpu"][1]
                                                   for size in sizes), algo) for algo in ALGORITHMS)
        best_time, best_algo = ranked[0]
        rows.append([f"{lower}-{upper}", str(len(sizes)), f"`{best_algo}` ({best_time:.3f} ns)"] +
                    [f"`{algo}` (+{change(best_time, time):.2f}%)" for time, algo in ranked[1:3]])
    return rows


def workload_rankings(summary):
    rows = []
    for distribution in ("Short", "Web"):
        bounds = sorted(int(name.rsplit(":", 1)[1]) for name in summary
                        if name.startswith(f"BmHash64Throughput<{ALGORITHMS[0]}>/{distribution}:"))
        for bound in bounds:
            ranked = sorted(((summary[f"BmHash64Throughput<{algo}>/{distribution}:{bound}"]["throughput"][1], algo)
                             for algo in ALGORITHMS), reverse=True)
            best_speed, best_algo = ranked[0]
            rows.append([distribution, str(bound), f"`{best_algo}` ({best_speed:.3f} GiB/s)"] +
                        [f"`{algo}` ({change(best_speed, speed):+.2f}%)" for speed, algo in ranked[1:3]])
    return rows


def length_range_changes(summary):
    rows = []
    sizes = sorted(int(CASE.fullmatch(name)["key"]) for name in summary
                   if name.startswith(f"BmHash64<{LENGTH_VARIANTS[0]}>/"))
    for lower, upper in RANGES:
        if lower <= 16:
            continue
        selected = [size for size in sizes if lower <= size <= upper]
        row = [f"{lower}-{upper}", str(len(selected))]
        for algo in LENGTH_VARIANTS:
            ratio = statistics.geometric_mean(summary[f"BmHash64<{algo}>/{size}"]["cpu"][1] /
                                               summary[f"BmHash64<{algo}>/{size}"]["cpu"][0] for size in selected)
            row.append(f"{100 * (ratio - 1):+.2f}%")
        rows.append(row)
    return rows


def full_report(quality, configurations, results, lengths):
    quality_rows = []
    for algo in ALGORITHMS:
        after = quality["after"][algo]
        quality_rows.append([f"`{algo}`", f"[{after['passed']}/{after['total']}](tembo_quality_20261229/{after['log']})",
                             "enabled" if configurations[algo]["seed_length_mixing"] else "disabled"])
    parts = ["# Tembo variant selection and quality", "",
             "Compare the 11 working default Tembo configurations by key length and workload on macOS and Linux.",
             "Every listed default passes the complete 188-test SMHasher3 battery with pinned verification values.", "",
             "## Current configurations", "",
             markdown(["Variant", "SMHasher3", "Initial length mixing"], quality_rows), "",
             "The configurations use `kSecretLoopInit=false`. `Algorithm::kSeedLengthMixing` exposes the default;",
             "the fourth template argument selects `SeedLengthMixing::kDisabled` or `kEnabled`.", "",
             "## Choosing a variant", "",
             "Download a chart SVG and open it in a browser to highlight a line through its legend: hover, Tab,",
             "or select an entry with a click or Enter. The selected line is bold and in the foreground; the others",
             "are muted. Reset focus restores the chart. Markdown image previews remain static.",
             "[Chart export options](README.md#highlighting-one-algorithm) also support a fixed highlighted algorithm.", "",
             "The charts and rankings below compare only the current working defaults. Each platform covers",
             "64 exact lengths from 1 through 4096 bytes and nine bounds each for the Short and Web distributions.",
             "The CSVs retain all 902 cases per platform. CPU times are the mean fastest three of nine samples;",
             "throughputs are the mean highest three. Measurements run separately from builds and quality tests.", "",
             "Range rankings use the geometric mean CPU time across the sampled lengths in each range, with each",
             "length weighted equally. Runner-up percentages are extra CPU time relative to the fastest range mean.",
             "These rankings describe the sampled workloads; small gaps can change with compiler, code layout,",
             "and timing variation. Use the exact-length and workload results for the intended input distribution.", ""]
    for platform, summary in results.items():
        parts += [f"### {PLATFORMS[platform]}", "",
                  markdown(["Key bytes", "Lengths", "Fastest measured", "Second (+CPU)", "Third (+CPU)"],
                           range_rankings(summary)), "",
                  f"![Current variants: CPU cost](tembo_quality_20261229/{platform}-latency.svg)", "",
                  f"![Current variants: CPU cost relative to fastest](tembo_quality_20261229/{platform}-relative-cost.svg)", "",
                  f"![Current variants: Short throughput](tembo_quality_20261229/{platform}-short.svg)", "",
                  f"![Current variants: Web throughput](tembo_quality_20261229/{platform}-web.svg)", "",
                  f"[All 902 current cases as CSV](tembo_quality_20261229/{platform}.csv)", "",
                  "<details>", "<summary>Fastest variants for every Short and Web workload bound</summary>", "",
                  "Throughput gaps are relative to the fastest measured variant for that distribution and bound.", "",
                  markdown(["Mix", "Maximum bytes", "Fastest measured", "Second", "Third"], workload_rankings(summary)),
                  "", "</details>", "", "<details>",
                  "<summary>All 64 exact lengths for all 11 current variants, ns/hash</summary>", ""]
        table = [[str(size)] + [f"{summary[f'BmHash64<{algo}>/{size}']['cpu'][1]:.3f}" for algo in ALGORITHMS]
                 for size in exact_sizes(summary)]
        parts += [markdown(["Bytes"] + [algo[6:] for algo in ALGORITHMS], table), "", "</details>", ""]
    modes = []
    for algo in LENGTH_VARIANTS:
        row = [f"`{algo}`"]
        for key in ("length_disabled", "length_enabled"):
            entry = quality[key][algo]
            row.append(f"{entry['passed']}/{entry['total']}")
        modes.append(row)
    parts += ["## Optional initial length mixing", "",
              "The defaults for `tembo_3_4`, `tembo_4_4`, and `tembo_5_4` disable initial length mixing.",
              "Both modes pass the complete quality battery for these three configurations:", "",
              markdown(["Variant", "Length disabled", "Length enabled"], modes), "",
              "These comparisons change only the fourth template argument of the current implementation.",
              "Each profile runs both modes in the same executable, with randomized benchmark interleaving and",
              "nine complete rounds covering all 64 exact lengths and all 18 distribution bounds for each mode.",
              "The operation applies only above 16 bytes, so the charts and range tables start there. The CSVs also retain",
              "the smaller control inputs, where timing differences reflect generated code and measurement variation.",
              "Positive CPU changes below mean enabling length is slower.", "",
              "The other eight defaults enable length mixing. Disabling it fails focused Sanity, Permutation,",
              "or SeedZeroes checks, so those configurations do not provide interchangeable working modes.", ""]
    for platform, summary in lengths.items():
        parts += [f"### {PLATFORMS[platform]}", "",
                  f"![Length enabled versus disabled](tembo_quality_20261229/{platform}-length-mixing.svg)", "",
                  markdown(["Key bytes", "Lengths"] + [f"{algo[6:]} CPU change" for algo in LENGTH_VARIANTS],
                           length_range_changes(summary)), "",
                  f"[All 246 disabled/enabled pairs as CSV](tembo_quality_20261229/{platform}-length.csv)", ""]
    historical = []
    for algo in ALGORITHMS:
        before, after = quality["before"][algo], quality["after"][algo]
        historical.append([f"`{algo}`", f"[{before['passed']}/{before['total']}](tembo_quality_20261229/{before['log']})",
                           f"{after['passed']}/{after['total']}"])
    parts += ["## Reproduction and retained evidence", "",
              "- [Quality scores and provenance](tembo_quality_20261229/quality.json).",
              "- [Compiled configuration metadata](tembo_quality_20261229/configurations.json).",
              "- [Current and historical paired-run capture](tembo_quality_20261229/compare.py).",
              "- [Length-mode capture](tembo_quality_20261229/measure_length.py).",
              "- [Report generator](tembo_quality_20261229/generate.py).",
              "- [Frozen source snapshots](tembo_quality_20261229/sources.json.xz).",
              "- [Earlier length-policy timing experiments](tembo_quality_20261229/length-policy.json.xz).", "",
              "The generator reads retained raw rounds and uses `hash_benchmark_report.py` for SVG rendering.",
              "Run `python3 mbo/hash/measurements/tembo_quality_20261229/generate.py` to regenerate the report, CSVs, and charts.",
              "The `{platform}-0..2.json.xz` captures retain nine paired historical/current runs; selection charts use",
              "only the current samples. The `length-{platform}-0..2.json.xz` captures retain nine rounds of both modes",
              "in one executable, including compiler context, command lines, executable hashes, and source hashes.", "",
              "Build `//mbo/hash:hash_benchmark` in optimized mode. `MBO_HASH_BENCHMARK_FULL=1` selects the 64 exact sizes;",
              "`MBO_HASH_BENCHMARK_TEMBO_LENGTH=1` registers the three optional enabled modes with `_L` suffixes.",
              "The length-mode runner captures the six instances and writes three compressed shards:", "",
              "```sh", "python3 mbo/hash/measurements/tembo_quality_20261229/measure_length.py \\",
              "  --binary BINARY --output PREFIX --revision REVISION \\",
              "  --header mbo/hash/hash_tembo.h --harness mbo/hash/hash_benchmark.cc", "```", "",
              "The Linux runs reuse cached GCC/Clang distributions. SMHasher3 uses the pinned revision and actual mbo headers.", "",
              "<details>", "<summary>Repair evidence for the former implementations</summary>", "",
              markdown(["Variant", "Former quality", "Current quality"], historical), "",
              "Wrapped bulk lanes now have distinct initial states; repeated constants previously permitted swapped-block",
              "collisions. Initial length mixing is enabled where required by the quality results. The original 3/4 and",
              "4/4 default outputs are preserved. Regression tests cover the repaired collisions and configuration API.", "",
              "The quality parser now retains nested Permutation indices and following failure families. The former",
              "6/4 and 8/8 results each include four Permutation failures plus SeedZeroes. `SeedZeroes [1280]` covers",
              "zero-filled inputs of all lengths 1 through 1280, rather than one failing length.", "",
              "Historical benchmark baselines remain in the raw captures for audit. They are excluded from variant-selection",
              "charts and tables because they do not describe alternative working implementations.", "", "</details>", ""]
    return "\n".join(parts)


def generate(destination, document):
    destination.mkdir(parents=True, exist_ok=True)
    quality = json.loads((ROOT / "quality.json").read_text())
    configurations = json.loads((ROOT / "configurations.json").read_text())
    results = {platform: load_platform(platform) for platform in PLATFORMS}
    lengths = {platform: load_length_platform(platform, results[platform]) for platform in PLATFORMS}
    for platform, summary in results.items():
        (destination / f"{platform}.csv").write_text(csv_text(summary))
        (destination / f"{platform}-length.csv").write_text(length_csv_text(lengths[platform]))
        for name, arguments in chart_specs(platform, summary, lengths[platform]):
            REPORT._svg_plot(path=str(destination / name), **arguments)
    document.write_text(full_report(quality, configurations, results, lengths))


if __name__ == "__main__":
    generate(ROOT, ROOT.parent / "tembo_quality_20261229.md")
