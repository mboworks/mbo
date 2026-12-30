# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Generate paired reduction charts and quality tables from retained captures."""

import hashlib
import importlib.util
import json
import lzma
from pathlib import Path
import re
import statistics

from capture import ALGORITHMS, TEMBO


ROOT = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location(
    "comparison", ROOT.parent / "fambo_comparison_20261229/generate.py")
COMPARISON = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(COMPARISON)
# Share the existing completeness, provenance, and aggregation checks while
# keeping this experiment's captures and algorithm selection independent.
COMPARISON.ROOT = ROOT
COMPARISON.ALGORITHMS = ALGORITHMS
COLORS = (*COMPARISON.COLORS, "#286d80", "#816e16", "#a3486a", "#25714e",
          "#664d91", "#a06930", "#395fa5", "#805f50")


def payload():
    quality = json.loads((ROOT / "quality/provenance.json").read_text())
    for platform in COMPARISON.PLATFORMS:
        with lzma.open(ROOT / f"{platform}-0.json.xz", "rt") as stream:
            provenance = json.load(stream)["provenance"]
        if provenance["algorithms"] != list(ALGORITHMS) or provenance["environment"] != {
                "MBO_HASH_BENCHMARK_FULL": "1", "MBO_HASH_BENCHMARK_TEMBO_LENGTH": "0",
                "MBO_HASH_BENCHMARK_TEMBO_REDUCTION": "1"}:
            raise ValueError("capture did not select the matched reduction experiment")
        if provenance["sources"]["mbo/hash/hash_tembo.h"] != quality["header_sha256"]:
            raise ValueError("quality and performance used different implementations")
    profiles = {name: COMPARISON.load_profile(name) for name in COMPARISON.PLATFORMS}
    if len({profile["revision"] for profile in profiles.values()}) != 1:
        raise ValueError("profiles must measure the same implementation revision")
    metadata = json.loads((ROOT.parent / 'fambo_search_20261230/algorithm_metadata.json').read_text())['algorithms']
    return {
        "schema_version": 1,
        "title": "Tembo lane reduction",
        "algorithms": list(ALGORITHMS),
        "profiles": profiles,
        'algorithm_metadata': {name: metadata[name] for name in ALGORITHMS},
        'scope_note': f'Focused Tembo reduction comparison: {len(ALGORITHMS)} algorithms and variants. Open All hash algorithms for the complete registry.',
        'complete_profile_map': {'macos': 'macos-all', 'linux-gcc': 'linux-gcc-all', 'linux-clang': 'linux-clang-all'},
        'complete_viewer_path': '../hash_visualizer.html',
        "default_selected": [name for name in ALGORITHMS if name not in ("rapidhash", "tembo_5_4_X")],
        "quality_note": (
            "_X selects XOR reduction. Ten XOR configurations pass 188/188; "
            "tembo_5_4_X fails SeedZeroes at the 1280-byte bound."),
        "groups": [
            {"label": "References", "algorithms": ["fambo", "rapidhash"]},
            {"label": "Multiply reduction", "algorithms": list(TEMBO)},
            {"label": "XOR reduction (5/4 fails SeedZeroes)", "algorithms": [f"{name}_X" for name in TEMBO]},
        ],
    }


def percent(profile, algorithm, workload, lower=1, upper=4096):
    points = {point["bytes"]: point["cpu_ns"]
              for point in profile["algorithms"][algorithm][workload]}
    xor = profile["algorithms"][f"{algorithm}_X"][workload]
    ratios = [point["cpu_ns"] / points[point["bytes"]]
              for point in xor if lower <= point["bytes"] <= upper]
    if not ratios:
        raise ValueError("empty comparison range")
    return 100 * (statistics.geometric_mean(ratios) - 1)


def chart_specs(platform, profile):
    algorithms = profile["algorithms"]
    for name, workload, metric in (("cpu", "exact", "cpu_ns"), ("relative", "exact", "cpu_ns"),
                                   ("short", "short", "gib_per_second"), ("web", "web", "gib_per_second")):
        if name == "relative":
            data = {}
            for algorithm in TEMBO:
                reference = {point["bytes"]: point[metric] for point in algorithms[algorithm][workload]}
                data[f"{algorithm}_X"] = {
                    str(point["bytes"]): {"best": 100 * point[metric] / reference[point["bytes"]]}
                    for point in algorithms[f"{algorithm}_X"][workload]}
            data["multiply"] = {size: {"best": 100} for size in next(iter(data.values()))}
        else:
            data = {algorithm: {str(point["bytes"]): {"best": point[metric]} for point in cases[workload]}
                    for algorithm, cases in algorithms.items()}
        yield f"{platform}-{name}.svg", {
            "data": data, "algos": list(data), "title": f"Tembo lane reduction: {name} - {profile['label']}",
            "subtitle": "XOR / matching multiply reduction; lower is less CPU time" if name == "relative" else
                        "Higher is more bytes per second" if metric == "gib_per_second" else "Lower is less CPU time",
            "y_label": "CPU time / multiply (%)" if name == "relative" else
                       "GiB / second" if metric == "gib_per_second" else "CPU ns / hash",
            "x_label": "Key length (bytes)" if workload == "exact" else "Maximum key length (bytes)",
            "linear_y": metric == "gib_per_second" or name == "relative", "palette": COLORS,
            "highlight": "tembo_7_4_X",
        }


def quality_rows():
    quality = ROOT / "quality"
    provenance = json.loads((quality / "provenance.json").read_text())
    with lzma.open(quality / "mbohash.cpp.xz", "rb") as stream:
        if hashlib.sha256(stream.read()).hexdigest() != provenance["plugin_sha256"]:
            raise ValueError("quality plugin does not match the measured source")
    results = json.loads((quality / "results.json").read_text())
    verification = json.loads((quality / "verification.json").read_text())
    focused = {entry["configuration"]: entry for entry in results["focused"]}
    complete = {entry["configuration"]: entry for entry in results["full"]}
    rows = []
    for algorithm in TEMBO:
        name = f"{algorithm}_X"
        entry = complete.get(name, focused[name])
        with lzma.open(quality / f"{entry['log']}.xz", "rt") as stream:
            log = stream.read()
        match = re.search(r"Overall result: (pass|fail).*?\(\s*(\d+)\s*/\s*(\d+) passed\)", log, re.IGNORECASE)
        if name in complete:
            if match is None or (match[1].lower() == "pass") != (entry["returncode"] == 0) or match[3] != "188":
                raise ValueError(f"inconsistent complete quality result: {name}")
            score = f"{match[2]}/{match[3]}"
        else:
            if not entry["returncode"]:
                raise ValueError(f"passing focused screen lacks a complete battery: {name}")
            score = "FAIL (focused)"
        codes = verification[name]
        rows.append([f"`{name}`", f"[{score}](tembo_reduction_20261229/quality/{entry['log']}.xz)",
                     f"`{codes['LE']}`", f"`{codes['BE']}`"])
    return rows


def report_text(data):
    parts = ["# Tembo lane reduction", "",
             "The fifth template argument selects multiply or XOR bulk-lane reduction. Multiply remains the default.",
             "The bulk loop, length mode, lane initialization, tail processing, and finalizer are identical within each pair.",
             "`_X` identifies XOR reduction; unsuffixed names use multiply reduction.", "",
             "## Quality", "",
             COMPARISON.table(["XOR configuration", "SMHasher3 result", "LE verification", "BE verification"], quality_rows()), "",
             "The existing [default configurations](tembo_quality_20261229.md) retain their 188/188 results and outputs.",
             "The new runs verify their existing LE and BE fingerprints before testing XOR configurations.",
             "Every XOR configuration is screened with Sanity, Permutation, and SeedZeroes; configurations passing",
             "that screen receive the complete battery. A focused failure is not a complete 188-test result.", "",
             "The five-lane XOR configuration fails SeedZeroes at the 1280-byte bound with its existing length mode",
             "disabled. Its performance measurements describe that exact failing configuration.", "",
             "## Interactive comparison", "",
             "[Open the reduction visualizer](https://mboworks.github.io/mbo/hash/tembo-20261229/) or save the",
             "[standalone HTML](tembo_reduction_20261229/visualizer.html) for offline use. Select a reduction,",
             "switch between CPU time and throughput, choose an absolute or relative scale, and highlight a line.", "",
             "Unsuffixed Tembo names are grouped under Multiply reduction; `_X` names are grouped under XOR reduction.",
             "The initial selection omits the failing five-lane XOR configuration; it remains available for explicit comparison.", "",
             "## Measurements", "",
             "Each machine/compiler profile measures 24 algorithms: eleven matched Tembo pairs, Fambo, and rapidhash.",
             "Each algorithm has 64 exact lengths from 1 through 4096 bytes, plus nine Short and nine Web bounds.",
             "There are **1968 cases per round, nine randomized rounds per profile**. All three profiles measure the",
             "same implementation revision. Builds and quality tests run separately from timing on each machine.", "",
             "CPU time is the mean fastest three samples; throughput is the mean highest three. Table percentages",
             "are geometric means of paired XOR/multiply CPU ratios at equally weighted measured sizes.",
             "Bulk exact includes lengths at least `16 * lanes`; >1 KiB includes lengths above 1024 bytes.",
             "Negative percentages mean XOR uses less CPU. Small differences can vary with compiler and code layout.", ""]
    for platform, profile in data["profiles"].items():
        rows = []
        for algorithm in TEMBO:
            window = int(algorithm.split("_")[1]) * 16
            values = [percent(profile, algorithm, "exact"), percent(profile, algorithm, "exact", window),
                      percent(profile, algorithm, "exact", 1025), percent(profile, algorithm, "short"),
                      percent(profile, algorithm, "web")]
            rows.append([f"`{algorithm}`", *(f"{value:+.2f}%" for value in values)])
        parts += [f"### {profile['label']}", "",
                  COMPARISON.table(["Configuration", "All exact", "Bulk exact", ">1 KiB exact", "Short mix", "Web mix"], rows), "",
                  f"![Paired CPU ratios](tembo_reduction_20261229/{platform}-relative.svg)", "",
                  f"![Absolute CPU time](tembo_reduction_20261229/{platform}-cpu.svg)", "",
                  f"![Short throughput](tembo_reduction_20261229/{platform}-short.svg)", "",
                  f"![Web throughput](tembo_reduction_20261229/{platform}-web.svg)", "",
                  f"[All cases as CSV](tembo_reduction_20261229/{platform}.csv) · "
                  f"[Profile JSON](tembo_reduction_20261229/{platform}-data.json)", ""]
    parts += ["Open an SVG directly in a browser to focus another line through its legend.",
              "The ratio charts compare each XOR configuration with its own multiply control. The absolute charts",
              "include both reductions, Fambo, and rapidhash from the same executable and timing campaign.", "",
              "## Reproduction and provenance", "",
              "- [Capture program](tembo_reduction_20261229/capture.py).",
              "- [Report generator](tembo_reduction_20261229/generate.py).",
              "- [Quality runner](tembo_reduction_20261229/quality.py).",
              "- [Quality provenance](tembo_reduction_20261229/quality/provenance.json).", "",
              "Raw rounds are retained in `{platform}-0..2.json.xz`, with command lines, toolchain context,",
              "executable hashes, and source hashes. `{platform}-sources.json.xz` retains the measured sources.",
              "The quality runner reuses built SMHasher3 libraries at the recorded revision, compiles the actual",
              "mbo plugin against the measured headers, pins LE/BE verification, and retains every test log.", ""]
    for profile in data["profiles"].values():
        parts.append(f"- {profile['label']}: `{profile['revision']}`, measured `{profile['measured']}`.")
    parts += ["", "```sh",
              "python3 mbo/hash/measurements/tembo_reduction_20261229/capture.py \\",
              "  --binary BINARY --output PREFIX --source CHECKOUT",
              "python3 mbo/hash/measurements/tembo_reduction_20261229/generate.py", "```", ""]
    return "\n".join(parts)


def generate(destination=ROOT, document=None):
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=True)
    document = Path(document) if document else destination.with_suffix(".md")
    data = payload()
    for platform, profile in data["profiles"].items():
        (destination / f"{platform}-data.json").write_text(COMPARISON.pretty_json(profile))
        (destination / f"{platform}.csv").write_text(COMPARISON.csv_text(profile))
        for filename, arguments in chart_specs(platform, profile):
            COMPARISON.REPORT._svg_plot(path=str(destination / filename), **arguments)
    (destination / "visualizer.html").write_text(COMPARISON.visualizer_html(data))
    document.write_text(report_text(data))


if __name__ == "__main__":
    generate()
