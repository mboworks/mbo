# SPDX-License-Identifier: Apache-2.0
"""Regenerate the Fambo comparison tables and CSV from retained raw rounds."""

import csv
import hashlib
import importlib.util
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
CHARTS_BEGIN = "<!-- BEGIN FAMBO TUNING CHARTS -->"
CHARTS_END = "<!-- END FAMBO TUNING CHARTS -->"
DETAILS_BEGIN = "<!-- BEGIN FAMBO FULL RESULTS -->"
DETAILS_END = "<!-- END FAMBO FULL RESULTS -->"
REFERENCES = ("dumbo", "mumbo", "rapidhash", "tembo_3_4", "tembo_4_4", "xxh3")


def case_order(name):
    if name.startswith("BmHash64<fambo>/"):
        return (0, int(name.rsplit("/", 1)[1]))
    if name.startswith("BmHash64Throughput<fambo>/Short:"):
        return (1, int(name.rsplit(":", 1)[1]))
    if name.startswith("BmHash64Throughput<fambo>/Web:"):
        return (2, int(name.rsplit(":", 1)[1]))
    return (3, name)


def signature(context):
    return tuple(context.get(key) for key in (
        "compiler_name", "compiler_version", "compiler_version_extra", "standard_library",
        "standard_library_version", "standard_library_release", "cplusplus", "host_name",
        "num_cpus", "library_version", "library_build_type",
    ))


def load_platform(platform):
    path = ROOT / f"{platform}.json.xz"
    with lzma.open(path, "rt") as stream:
        artifact = json.load(stream)
    additional_path = ROOT / f"{platform}-full.json.xz"
    if additional_path.exists():
        with lzma.open(additional_path, "rt") as stream:
            additional = json.load(stream)
        if additional["provenance"]["reused_artifact_sha256"] != hashlib.sha256(path.read_bytes()).hexdigest():
            raise ValueError("additional measurements refer to a different retained artifact")
        if artifact["provenance"]["binaries"] != additional["provenance"]["binaries"]:
            raise ValueError("retained benchmark binaries changed between campaigns")
        artifact["runs"].extend(additional["runs"])
        sizes = additional["provenance"]["full_exact_sizes"]
    else:
        sizes = artifact["provenance"]["full_exact_sizes"]
    exact = {int(name.rsplit("/", 1)[1]) for name, _, _, _ in summarize(artifact)
             if name.startswith("BmHash64<fambo>/")}
    if len(sizes) != 64 or exact != set(sizes):
        raise ValueError("full report requires the complete 64-size sweep")
    return artifact


def summarize(artifact, *, throughput=False):
    groups = {}
    signatures = set()
    for run in artifact["runs"]:
        variant, repetition = run["variant"], run["round"]
        if variant not in ("baseline", "candidate") or repetition not in range(9):
            raise ValueError("unexpected variant or repetition")
        context = run["result"]["context"]
        signatures.add(signature(context))
        for row in run["result"]["benchmarks"]:
            if row.get("run_type") != "iteration":
                continue
            if throughput and not row["run_name"].startswith("BmHash64Throughput<fambo>/"):
                continue
            value = row["bytes_per_second"] if throughput else row["cpu_time"]
            if row.get("error_occurred") or row["time_unit"] != "ns" or not math.isfinite(value) or value <= 0:
                raise ValueError("invalid CPU timing")
            name = row["run_name"]
            samples = groups.setdefault((name, variant), {})
            if repetition in samples:
                raise ValueError("duplicate repetition")
            samples[repetition] = value
    if len(signatures) != 1:
        raise ValueError("machine, compiler or standard library changed between rounds")
    names = sorted({name for name, _ in groups}, key=case_order)
    result = []
    for name in names:
        values = []
        for variant in ("baseline", "candidate"):
            samples = groups.get((name, variant), {})
            if set(samples) != set(range(9)):
                raise ValueError("each case requires nine paired rounds")
            best = statistics.fmean(sorted(samples.values(), reverse=throughput)[:3])
            values.append(best / 1024**3 if throughput else best)
        baseline, candidate = values
        result.append((name, baseline, candidate, 100 * (candidate / baseline - 1)))
    return result


def reference_summaries(platform, paired):
    with lzma.open(ROOT / f"{platform}-reference.json.xz", "rt") as stream:
        reference = json.load(stream)
    if reference["provenance"]["binary_sha256"] != paired["provenance"]["binaries"]["baseline"]["sha256"]:
        raise ValueError("reference binary does not match the paired baseline")
    raw = reference["raw"]
    if signature(raw["context"]) != signature(paired["runs"][0]["result"]["context"]):
        raise ValueError("reference machine or compiler does not match paired measurements")
    groups = {}
    for row in raw["benchmarks"]:
        if row.get("run_type") != "iteration":
            continue
        name = row["run_name"]
        if not any(f"<{algo}>/" in name for algo in REFERENCES):
            continue
        if row.get("error_occurred") or row["time_unit"] != "ns":
            raise ValueError("invalid reference observation")
        samples = groups.setdefault(name, {})
        repetition = row["repetition_index"]
        if repetition in samples or repetition not in range(9):
            raise ValueError("invalid reference repetition")
        if not all(math.isfinite(row[key]) and row[key] > 0 for key in ("cpu_time", "bytes_per_second")):
            raise ValueError("invalid reference timing")
        samples[repetition] = (row["cpu_time"], row["bytes_per_second"])
    result = {}
    for name, samples in groups.items():
        if set(samples) != set(range(9)):
            raise ValueError("each reference case requires nine repetitions")
        result[name] = (
            statistics.fmean(sorted(value[0] for value in samples.values())[:3]),
            statistics.fmean(sorted((value[1] for value in samples.values()), reverse=True)[:3]) / 1024**3,
        )
    return result


def renderer():
    specification = importlib.util.spec_from_file_location("hash_chart_renderer", ROOT.parent / "hash_benchmark_report.py")
    module = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(module)
    return module


def platform_results():
    results = {}
    for platform in PLATFORMS:
        artifact = load_platform(platform)
        results[platform] = {
            "cpu": summarize(artifact),
            "throughput": summarize(artifact, throughput=True),
            "references": reference_summaries(platform, artifact),
        }
        if platform == "linux-gcc":
            with lzma.open(ROOT / "linux-gcc-confirmation.json.xz", "rt") as stream:
                confirmation = json.load(stream)
            if confirmation["provenance"]["binaries"] != artifact["provenance"]["binaries"]:
                raise ValueError("confirmation binary differs from the paired baseline/candidate")
            if signature(confirmation["runs"][0]["result"]["context"]) != signature(artifact["runs"][0]["result"]["context"]):
                raise ValueError("confirmation machine or compiler changed")
            results[platform]["confirmation"] = summarize(confirmation)
    return results


def chart_specs(results):
    labels = {"before": "Fambo before", "after": "Fambo after", **{algo: algo for algo in REFERENCES}}
    relative = {"unchanged": {}}
    for platform, values in results.items():
        paired = {"before": {}, "after": {}}
        relative[platform] = {}
        for name, before, after, _ in values["cpu"]:
            if not name.startswith("BmHash64<fambo>/"):
                continue
            length = name.rsplit("/", 1)[1]
            paired["before"][length] = {"best": before}
            paired["after"][length] = {"best": after}
            relative[platform][length] = {"best": after / before}
            relative["unchanged"][length] = {"best": 1.0}
        curves = dict(paired)
        for algo in REFERENCES:
            curves[algo] = {name.rsplit("/", 1)[1]: {"best": value[0]}
                            for name, value in values["references"].items()
                            if name.startswith(f"BmHash64<{algo}>/")}
            if len(curves[algo]) != 22:
                raise ValueError("reference curve requires the 22 measured exact sizes")
        common = {"algos": list(curves), "label_map": labels, "y_label": "CPU ns / hash",
                  "subtitle": "64 paired Fambo sizes; 22 reference sizes; mean best 3 of 9; lower is better"}
        yield f"{platform}-cpu.svg", {"data": curves, "title": f"Exact-size CPU cost - {PLATFORMS[platform]}", **common}
        small = {name: {size: cost for size, cost in sizes.items() if int(size) <= 128}
                 for name, sizes in curves.items()}
        yield f"{platform}-small.svg", {"data": small, "title": f"Small-key CPU cost - {PLATFORMS[platform]}", **common}
        for distribution in ("Short", "Web"):
            mixed = {"before": {}, "after": {}}
            for name, before, after, _ in values["throughput"]:
                if f"/{distribution}:" in name:
                    size = name.rsplit(":", 1)[1]
                    mixed["before"][size] = {"best": before}
                    mixed["after"][size] = {"best": after}
            for algo in REFERENCES:
                mixed[algo] = {name.rsplit(":", 1)[1]: {"best": value[1]}
                               for name, value in values["references"].items()
                               if name.startswith(f"BmHash64Throughput<{algo}>/{distribution}:")}
            if any(len(curve) != 9 for curve in mixed.values()):
                raise ValueError("each mixed-distribution curve requires all nine bounds")
            yield f"{platform}-{distribution.lower()}.svg", {
                "data": mixed, "algos": list(mixed), "label_map": labels,
                "title": f"{distribution} bounded throughput - {PLATFORMS[platform]}",
                "subtitle": "Same recorded corpus and compiler; mean best 3 of 9; higher is better",
                "linear_y": True, "y_label": "GiB / s", "x_label": "maximum key length",
            }
    relative["gcc-repeat"] = {name.rsplit("/", 1)[1]: {"best": after / before}
                              for name, before, after, _ in results["linux-gcc"]["confirmation"]}
    yield "relative-cost.svg", {
        "data": relative, "algos": list(relative),
        "title": "Fambo relative CPU cost across all 64 exact sizes",
        "subtitle": "After / before CPU cost: 1.0 is unchanged; below 1.0 is faster; mean best 3 of 9",
        "label_map": {"unchanged": "Unchanged", "macos": "macOS Clang", "linux-clang": "Linux Clang", "linux-gcc": "Linux GCC", "gcc-repeat": "GCC repeat"},
        "marker_algos": ("gcc-repeat",),
        "linear_y": True, "y_label": "After / before CPU cost",
    }


def render_charts(results, output):
    plot = renderer()._svg_plot
    for filename, specification in chart_specs(results):
        plot(path=str(output / filename), width=1080, height=560, **specification)


def full_report(results):
    markdown = renderer()._md_table
    parts = [
        "## Full size and distribution results", "",
        "All **64 exact sizes from 1 to 4,096 bytes** and all **nine Short plus nine Web bounds** are shown below.",
        "Before and after curves use the same retained binaries, compiler, machine, and architecture flags.",
        "Reference algorithms reuse matching measurements at 22 exact sizes and every distribution bound.",
        "Their curves connect those measured reference points.", "",
        "![Fambo relative CPU cost across the full 64-size sweep](fambo_tuning_20261228/relative-cost.svg)", "",
    ]
    extremes = []
    for platform, label in PLATFORMS.items():
        outside = [row for row in results[platform]["cpu"]
                   if row[0].startswith("BmHash64<fambo>/") and not row[0].endswith("/64")]
        name, before, after, change = max(outside, key=lambda row: abs(row[2] - row[1]))
        extremes.append([label, name.rsplit("/", 1)[1], f"{before:.3f}", f"{after:.3f}",
                         f"{after - before:+.3f}", f"{change:+.2f}%"])
    parts += ["Largest observed absolute CPU-time difference outside the 64-byte case:", "",
              markdown(["Profile", "Bytes", "Before ns", "After ns", "Change ns", "Time change"],
                       extremes, ["l", "r", "r", "r", "r", "r"]), "",
              "The documented shared-host timing resolution is about 0.2 ns; small percentage changes at tiny lengths",
              "can remain below that absolute resolution. All observations remain in the tables and curves.", ""]
    primary = {name: change for name, _, _, change in results["linux-gcc"]["cpu"]}
    confirmed = results["linux-gcc"]["confirmation"]
    parts += ["### Independent GCC confirmation", "",
              "A second nine-round paired run uses the same binaries and a different run-order seed at seven lengths.",
              "The 64-byte reduction repeats at 26.5%. Several bulk differences shrink or reverse between campaigns;",
              "the confirmed improvement is at 64 bytes. The marked GCC-repeat curve shows every confirmation point.", "",
              markdown(["Bytes", "Initial time change", "Confirmation time change"],
                       [[name.rsplit("/", 1)[1], f"{primary[name]:+.2f}%", f"{change:+.2f}%"]
                        for name, _, _, change in confirmed], ["r"] * 3), ""]
    for platform, label in PLATFORMS.items():
        values = results[platform]
        exact = sorted((row for row in values["cpu"] if row[0].startswith("BmHash64<fambo>/")),
                       key=lambda row: int(row[0].rsplit("/", 1)[1]))
        parts += [f"### {label}", "",
                  f"![Full exact-size CPU costs, {label}](fambo_tuning_20261228/{platform}-cpu.svg)", "",
                  f"![Small-key CPU costs, {label}](fambo_tuning_20261228/{platform}-small.svg)", "",
                  "<details>", "<summary>All 64 exact-size measurements, CPU ns/hash; negative change means less time</summary>", "",
                  markdown(["Bytes", "Before ns", "After ns", "Time change"],
                           [[name.rsplit("/", 1)[1], f"{before:.3f}", f"{after:.3f}", f"{change:+.2f}%"]
                            for name, before, after, change in exact], ["r"] * 4), "", "</details>", ""]
        comparison = []
        for name, before, after, _ in exact:
            size = name.rsplit("/", 1)[1]
            if f"BmHash64<mumbo>/{size}" in values["references"]:
                comparison.append([size, f"{before:.3f}", f"{after:.3f}",
                                   *[f"{values['references'][f'BmHash64<{algo}>/{size}'][0]:.3f}"
                                     for algo in REFERENCES]])
        parts += ["<details>", "<summary>Matched reference comparison at all 22 curated sizes, CPU ns/hash</summary>", "",
                  markdown(["Bytes", "Fambo before", "Fambo after", *REFERENCES], comparison, ["r"] * 9),
                  "", "</details>", ""]
        for distribution in ("Short", "Web"):
            mixed = sorted((row for row in values["throughput"] if f"/{distribution}:" in row[0]),
                           key=lambda row: int(row[0].rsplit(":", 1)[1]))
            parts += [f"#### {distribution} bounded throughput", "",
                      f"![{distribution} throughput, {label}](fambo_tuning_20261228/{platform}-{distribution.lower()}.svg)", "",
                      markdown(["Maximum bytes", "Before GiB/s", "After GiB/s", "Throughput change"],
                               [[name.rsplit(":", 1)[1], f"{before:.3f}", f"{after:.3f}", f"{change:+.2f}%"]
                                for name, before, after, change in mixed], ["r"] * 4), ""]
    return "\n".join(parts).rstrip()


def readme_charts():
    parts = ["### Fambo: complete native size sweeps", "",
             "The paired comparison covers 64 exact sizes and both bounded distributions on the same M5 and Zen 5 machines.",
             "The full curves include unchanged and regressing observations as well as improvements.",
             "Reference algorithms are measured with the same compiler and binary profile at the 22 curated sizes.", "",
             "The marked GCC-repeat series is an independent seven-size confirmation; the 64-byte improvement repeats.", "",
             "![Fambo relative CPU cost across all 64 sizes](measurements/fambo_tuning_20261228/relative-cost.svg)", ""]
    for platform, label in PLATFORMS.items():
        parts += [f"#### {label}", "", f"![Exact-size hash CPU cost, {label}](measurements/fambo_tuning_20261228/{platform}-cpu.svg)", ""]
    parts += ["[All size tables, small-key zooms, and Short/Web throughput charts](measurements/fambo_tuning_20261228.md#full-size-and-distribution-results)."]
    return "\n".join(parts)


def replace_region(document, begin, end, content):
    text = document.read_text()
    before, remainder = text.split(begin)
    _, after = remainder.split(end)
    document.write_text(before + begin + "\n\n" + content + "\n\n" + end + after)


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
    results = platform_results()
    headline = []
    csv_rows = []
    for platform, label in PLATFORMS.items():
        rows = results[platform]["cpu"]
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
        replace_region(document, BEGIN, END, rendered)
    with (ROOT / "throughput.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("platform", "benchmark", "baseline_gib_per_second", "candidate_gib_per_second", "throughput_change_percent"))
        for platform, values in results.items():
            writer.writerows((platform, *row) for row in values["throughput"])
    with (ROOT / "references.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("platform", "benchmark", "cpu_ns", "gib_per_second"))
        for platform, values in results.items():
            writer.writerows((platform, name, *cost) for name, cost in sorted(values["references"].items()))
    with (ROOT / "confirmation.csv").open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("benchmark", "baseline_cpu_ns", "candidate_cpu_ns", "time_change_percent"))
        writer.writerows(results["linux-gcc"]["confirmation"])
    render_charts(results, ROOT)
    replace_region(ROOT.with_suffix(".md"), DETAILS_BEGIN, DETAILS_END, full_report(results))
    replace_region(ROOT.parent.parent / "README.md", CHARTS_BEGIN, CHARTS_END, readme_charts())
    print(rendered)


if __name__ == "__main__":
    main()
