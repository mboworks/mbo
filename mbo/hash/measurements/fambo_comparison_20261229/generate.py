# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Generate matched Fambo comparison charts, tables, and the offline visualizer."""

import base64
import csv
import gzip
import hashlib
import importlib.util
import io
import json
import lzma
import math
from pathlib import Path
import re
import statistics

from capture import ALGORITHMS


ROOT = Path(__file__).resolve().parent
MEASUREMENTS = ROOT.parent
SPEC = importlib.util.spec_from_file_location("hash_report", MEASUREMENTS / "hash_benchmark_report.py")
REPORT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(REPORT)
PLATFORMS = {"macos": "M5 Pro / Clang 23.1.5", "linux-gcc": "Zen 5 / GCC 15.2.0",
             "linux-clang": "Zen 5 / Clang 23.1.7"}
RANGES = ((1, 16), (17, 32), (33, 64), (65, 128), (129, 256), (257, 512), (513, 1024), (1025, 4096))
CASE = re.compile(r"BmHash64(?P<mixed>Throughput)?<(?P<algo>[^>]+)>/(?P<key>.+)")
COLORS = ("#245bd6", "#bf3e33", "#14806b", "#bd7800", "#7e4ec4", "#00879c", "#b83a81", "#516079",
          "#6e8c16", "#8e5a20", "#111827", "#a44b24", "#19704b", "#68569d", "#a22d55", "#246b80")
CONTEXT_KEYS = ("host_name", "num_cpus", "compiler_name", "compiler_version", "compiler_version_extra",
                "standard_library", "standard_library_version", "standard_library_release", "cplusplus",
                "library_version", "library_build_type")


def summarize(runs):
    if sorted(run["round"] for run in runs) != list(range(9)):
        raise ValueError("expected nine distinct rounds")
    groups, signatures = {}, set()
    for run in runs:
        context = run["result"]["context"]
        signatures.add(tuple(context.get(key) for key in CONTEXT_KEYS))
        for row in run["result"]["benchmarks"]:
            if row.get("run_type") != "iteration":
                continue
            match = CASE.fullmatch(row["run_name"])
            if not match or match["algo"] not in ALGORITHMS:
                raise ValueError("unexpected comparison algorithm or case")
            if row.get("error_occurred") or row["time_unit"] != "ns" or not all(
                    math.isfinite(row[key]) and row[key] > 0 for key in ("cpu_time", "bytes_per_second")):
                raise ValueError("invalid benchmark observation")
            samples = groups.setdefault(row["run_name"], {})
            if run["round"] in samples:
                raise ValueError("duplicate observation")
            samples[run["round"]] = (row["cpu_time"], row["bytes_per_second"])
    if len(signatures) != 1:
        raise ValueError("machine, compiler, or standard library changed during capture")
    result = {name: {"exact": [], "short": [], "web": []} for name in ALGORITHMS}
    for name, samples in groups.items():
        if sorted(samples) != list(range(9)):
            raise ValueError("each case requires nine matched observations")
        match = CASE.fullmatch(name)
        key = match["key"]
        workload, size = (key.split(":")[0].lower(), int(key.split(":")[1])) if match["mixed"] else ("exact", int(key))
        if workload not in ("exact", "short", "web"):
            raise ValueError("unknown workload")
        point = {"bytes": size,
                 "cpu_ns": round(statistics.fmean(sorted(value[0] for value in samples.values())[:3]), 9),
                 "gib_per_second": round(statistics.fmean(sorted((value[1] for value in samples.values()), reverse=True)[:3]) / 1024**3, 9)}
        result[match["algo"]][workload].append(point)
    return result


def check_complete(algorithms):
    reference = None
    for name in ALGORITHMS:
        dimensions = {}
        for workload, expected in (("exact", 64), ("short", 9), ("web", 9)):
            points = algorithms[name][workload]
            points.sort(key=lambda point: point["bytes"])
            sizes = tuple(point["bytes"] for point in points)
            if len(set(sizes)) != expected:
                raise ValueError(f"{name}: incomplete {workload} sizes")
            if workload == "exact" and (sizes[0] != 1 or sizes[-1] != 4096):
                raise ValueError("exact sizes must cover 1 through 4096 bytes")
            dimensions[workload] = sizes
        if reference is not None and reference != dimensions:
            raise ValueError("comparison algorithms have different workloads or sizes")
        reference = dimensions


def load_profile(platform):
    parts = []
    for part in range(3):
        with lzma.open(ROOT / f"{platform}-{part}.json.xz", "rt") as stream:
            parts.append(json.load(stream))
    provenance = parts[0]["provenance"]
    if any(part["provenance"] != provenance for part in parts):
        raise ValueError("provenance changed between capture shards")
    with lzma.open(ROOT / f"{platform}-sources.json.xz", "rt") as stream:
        snapshots = json.load(stream)
    if provenance["sources"] != {name: hashlib.sha256(text.encode()).hexdigest() for name, text in snapshots.items()}:
        raise ValueError("source snapshots do not match recorded hashes")
    runs = [run for part in parts for run in part["runs"]]
    algorithms = summarize(runs)
    check_complete(algorithms)
    return {"label": PLATFORMS[platform], "revision": provenance["revision"], "measured": provenance["started"],
            "binary_sha256": provenance["binary_sha256"],
            "context": {key: runs[0]["result"]["context"].get(key) for key in CONTEXT_KEYS},
            "distributions": {key: value for key, value in runs[0]["result"]["context"].items() if key.startswith("throughput_dists:")},
            "algorithms": algorithms}


def payload():
    profiles = {platform: load_profile(platform) for platform in PLATFORMS}
    if len({profile["revision"] for profile in profiles.values()}) != 1:
        raise ValueError("profiles must measure the same implementation revision")
    metadata = json.loads((MEASUREMENTS / 'fambo_search_20261230/algorithm_metadata.json').read_text())['algorithms']
    return {"schema_version": 1, "algorithms": list(ALGORITHMS), "profiles": profiles,
            'algorithm_metadata': {name: metadata[name] for name in ALGORITHMS},
            'scope_note': f'Focused Fambo comparison: {len(ALGORITHMS)} algorithms and variants. Open All hash algorithms for the complete registry.',
            'complete_profile_map': {'macos': 'macos-all', 'linux-gcc': 'linux-gcc-all', 'linux-clang': 'linux-clang-all'},
            'complete_viewer_path': '../hash_visualizer.html',
            "quality_note": "Tembo entries use the current defaults that pass 188/188 quality tests.", "groups": [
        {"label": "Fambo", "algorithms": ["fambo"]},
        {"label": "MBO references", "algorithms": ["dumbo", "mumbo"]},
        {"label": "Tembo defaults", "algorithms": [name for name in ALGORITHMS if name.startswith("tembo_")]},
        {"label": "Other references", "algorithms": ["rapidhash", "xxh3"]},
    ]}


def csv_text(profile):
    output = io.StringIO(newline="")
    writer = csv.writer(output, lineterminator="\n")
    writer.writerow(["algorithm", "workload", "bytes", "cpu_ns", "gib_per_second"])
    for name, workloads in profile["algorithms"].items():
        for workload, points in workloads.items():
            for point in points:
                writer.writerow([name, workload, point["bytes"], point["cpu_ns"], point["gib_per_second"]])
    return output.getvalue()


def pretty_json(value):
    text = json.dumps(value, indent=2)
    pattern = re.compile(r'\[\n\s*(?:"(?:[^"\\]|\\.)*"|[0-9.]+)(?:,\n\s*(?:"(?:[^"\\]|\\.)*"|[0-9.]+))*\n\s*\]')

    def compact(match):
        candidate = json.dumps(json.loads(match[0]))
        prefix = text[text.rfind("\n", 0, match.start()) + 1:match.start()]
        return candidate if len(prefix) + len(candidate) <= 80 else match[0]

    return pattern.sub(compact, text) + "\n"


def chart_specs(platform, profile):
    algorithms = profile["algorithms"]
    for name, workload, metric in (("cpu", "exact", "cpu_ns"), ("relative", "exact", "cpu_ns"),
                                   ("short", "short", "gib_per_second"), ("web", "web", "gib_per_second")):
        reference = {point["bytes"]: point[metric] for point in algorithms["fambo"][workload]}
        data = {algo: {str(point["bytes"]): {"best": 100 * point[metric] / reference[point["bytes"]]
                                           if name == "relative" else point[metric]} for point in cases[workload]}
                for algo, cases in algorithms.items()}
        yield f"{platform}-{name}.svg", {
            "data": data, "algos": list(ALGORITHMS), "title": f"Fambo comparisons: {name} - {profile['label']}",
            "subtitle": "Fambo = 100%; lower is less CPU time" if name == "relative" else
                        "Higher is more bytes per second" if metric == "gib_per_second" else "Lower is less CPU time",
            "y_label": "CPU time / Fambo (%)" if name == "relative" else "GiB / second" if metric == "gib_per_second" else "CPU ns / hash",
            "x_label": "Key length (bytes)" if workload == "exact" else "Maximum key length (bytes)",
            "linear_y": metric == "gib_per_second" or name == "relative", "palette": COLORS, "highlight": "fambo",
        }


def table(headers, rows):
    return REPORT._md_table(headers, rows, ["l"] + ["r"] * (len(headers) - 1))


def range_rows(profile):
    rows = []
    for lower, upper in RANGES:
        means = {name: statistics.geometric_mean(point["cpu_ns"] for point in cases["exact"] if lower <= point["bytes"] <= upper)
                 for name, cases in profile["algorithms"].items()}
        best = min(means, key=means.get)
        tembo = min((name for name in means if name.startswith("tembo_")), key=means.get)
        rows.append([f"{lower}-{upper}", f"{means['fambo']:.3f}", f"`{best}` ({means[best]:.3f})",
                     f"`{tembo}` ({means[tembo]:.3f})", f"{100 * (means['fambo'] / means[best] - 1):+.2f}%"])
    return rows


def report_text(data):
    parts = ["# Fambo comparisons", "",
             "Matched measurements of Fambo, all 11 working Tembo defaults, Dumbo, Mumbo, rapidhash, and XXH3.", "",
             "## Interactive comparison", "",
             "[Open the visualizer](https://mboworks.github.io/mbo/hash/fambo-20261229/) or save the",
             "[standalone HTML](fambo_comparison_20261229/visualizer.html) for offline use.", "",
             "- Select a machine/compiler and any subset of algorithms.",
             "- Compare absolute CPU time or throughput, or values relative to a chosen algorithm or the fastest selected variant.",
             "- Switch between exact lengths and the Short/Web mixed-length distributions; restrict the displayed size range.",
             "- Highlight one line, choose a linear or logarithmic axis, and export the displayed SVG or CSV.",
             "- Bookmark the URL to preserve the selection.", "",
             "## Measurements", "",
             "Each profile contains 16 algorithms at 64 exact lengths from 1 through 4096 bytes, plus nine Short and",
             "nine Web bounds: **1312 cases in each of nine randomized rounds**. Every algorithm in a profile uses",
             "the same executable, compiler, seeds, and input generator. CPU time is the mean fastest three samples;",
             "throughput is the mean highest three. Builds and quality tests run separately from timing campaigns.", "",
             "Range means weight the measured lengths equally. The fastest result describes these sampled lengths,",
             "rather than every possible workload; small gaps can change with compiler, code layout, and timing variation.",
             "This comparison changes no hash implementation, default, seed, or verification value.", ""]
    for platform, profile in data["profiles"].items():
        parts += [f"### {profile['label']}", "",
                  table(["Key bytes", "Fambo ns/hash", "Fastest ns/hash", "Fastest Tembo ns/hash", "Fambo extra CPU"], range_rows(profile)), "",
                  f"![Absolute CPU time](fambo_comparison_20261229/{platform}-cpu.svg)", "",
                  f"![CPU time relative to Fambo](fambo_comparison_20261229/{platform}-relative.svg)", "",
                  f"![Short mixed throughput](fambo_comparison_20261229/{platform}-short.svg)", "",
                  f"![Web mixed throughput](fambo_comparison_20261229/{platform}-web.svg)", "",
                  f"[All 1312 cases as CSV](fambo_comparison_20261229/{platform}.csv) · "
                  f"[Profile JSON](fambo_comparison_20261229/{platform}-data.json)", ""]
    parts += ["Download a chart SVG and open it in a browser to choose another highlighted line through its legend.",
              "Embedded Markdown previews show Fambo in the foreground and the comparison curves in gray.", "",
              "## Reproduction and provenance", "",
              "- [Capture program](fambo_comparison_20261229/capture.py).",
              "- [Report and visualizer generator](fambo_comparison_20261229/generate.py).",
              "- [Visualizer dataset manifest](fambo_comparison_20261229/data.json).",
              "- [Visualizer source](visualizer/viewer.mjs).", "",
              "The `{platform}-0..2.json.xz` files retain the nine raw rounds, command lines, toolchain context,",
              "executable hash, and source hashes. Each `{platform}-sources.json.xz` retains the corresponding source snapshots.", ""]
    for platform, profile in data["profiles"].items():
        parts.append(f"- {profile['label']}: `{profile['revision']}`, measured `{profile['measured']}`.")
    parts += ["", "Build `//mbo/hash:hash_benchmark` in optimized mode, then capture each profile:", "", "```sh",
              "python3 mbo/hash/measurements/fambo_comparison_20261229/capture.py \\",
              "  --binary BINARY --output PREFIX --source CHECKOUT", "```", "",
              "Regenerate the report, charts, dataset, and standalone HTML from the retained captures:", "", "```sh",
              "python3 mbo/hash/measurements/fambo_comparison_20261229/generate.py", "```", "",
              "The existing [Tembo quality report](tembo_quality_20261229.md) provides complete 188/188 results for",
              "the measured Tembo defaults. The [hash library quality table](../README.md#quality-smhasher3) covers the references.", ""]
    return "\n".join(parts)


def visualizer_html(data):
    source = MEASUREMENTS / "visualizer"
    template = (source / "template.html").read_text()
    style = (source / "style.css").read_text().strip()
    payload = json.dumps(data, separators=(",", ":")).replace("<", "\\u003c")
    script = (source / "viewer.mjs").read_text().strip().replace("</script", "<\\/script")

    def render(markup):
        return markup.replace("/*__STYLE__*/", style).replace('"__DATA__"', payload).replace("/*__SCRIPT__*/", script)

    html = render(template)
    if len(html.encode()) >= 500 * 1024:
        # Compact only template indentation before inserting data and JavaScript.
        # Keep all captured values and embedded string literals unchanged.
        template = re.sub(r'  <body>.*?</body>', lambda match: '  <!-- prettier-ignore -->\n  '
            + '\n'.join(line.lstrip() for line in match[0].splitlines()), template, flags=re.DOTALL)
        html = render(template)
    if len(html.encode()) >= 500 * 1024:
        # Lossless transport compression keeps larger historical pages within
        # the publication budget without dropping measurements or precision.
        payload = base64.b64encode(gzip.compress(payload.encode(), mtime=0)).decode()
        template = template.replace('id="measurement-data" type="application/json"',
            'id="measurement-data" type="application/json" data-encoding="gzip-base64"')
        html = render(template)
    return html


def generate(destination=ROOT, document=None, viewer=None):
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=True)
    document = Path(document) if document else destination.with_suffix(".md")
    viewer = Path(viewer) if viewer else destination / "visualizer.html"
    data = payload()
    manifest = {**data, "profiles": {platform: f"{platform}-data.json" for platform in data["profiles"]}}
    (destination / "data.json").write_text(pretty_json(manifest))
    for platform, profile in data["profiles"].items():
        (destination / f"{platform}-data.json").write_text(pretty_json(profile))
        (destination / f"{platform}.csv").write_text(csv_text(profile))
        for filename, arguments in chart_specs(platform, profile):
            REPORT._svg_plot(path=str(destination / filename), **arguments)
    viewer.write_text(visualizer_html(data))
    document.write_text(report_text(data))


if __name__ == "__main__":
    generate()
