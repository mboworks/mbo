# mbo/hash measurements

Dev-only tooling to run `//mbo/hash:hash_benchmark`, store the results with full
provenance, render the README performance tables, and plot ns-vs-length curves.
This is a **pure development dependency**: the whole `mbo/hash/measurements`
directory is stripped from release archives (`release_prep.sh` EXCLUDES), so it is
never part of any published/BCR offering and consumers of the library never pull
any of it in (including any heavier plotting dependencies). It is an ordinary dev
package of the `mboworks_mbo` module - built and tested in dev/CI - and a
pre-commit guard forbids anything outside it from depending on it, so the release
strip can never leave a dangling reference.
The same release exclusion applies to every measurement directory across the repository,
including container, experimental-container, memory and strings results. Archive validation rejects
measurement directories and files, including LFS pointers, before extraction. Independent Bazel
and CMake consumers build and run from the real packaged archive on Linux and macOS; Bazel also
traverses every non-test target's dependency closure and CMake links the overall `mbo::mbo` target.

This is a living design doc - update it when the layout or policy changes.

Experimental C++ implementations, drivers and tests live in
[`mbo/hash/experimental`](../experimental/README.md). They have no normal Bazel or CMake targets.
Prepare the standalone workspace documented there before running study-specific source checks,
benchmark generators or report regeneration. Captures and viewer data remain at their recorded
paths here; the retained catalog and browser checks continue to run in normal CI.
Raw repetition captures, assembly dumps, runner logs and intermediate summaries for the
2026-12-31 studies remain local research evidence. Published measurement data and provenance
use the compact mean and observed-range Git LFS bundles in the [catalog](hash_all_20261231/README.md#data-and-offline-use).
CI prepares viewer assets from that bundle; generated browser files and exports are ignored by Git.

The [complete interactive viewer](hash_all_20261231/visualizer.html) includes a configuration comparison
mode. Select any subset of the twenty dense configurations and use the existing algorithm/group,
quality, capability and license filters to choose entries. The right-side table reports Exact, Web
and Short improvement, individual point-win percentages and configuration wins. Select an algorithm
name to select it in the View header; use its details icon for the configuration breakdown.
Download the table as CSV. Choose the ranking workload
and rank by CPU improvement, individual point wins or configuration wins. Hover a table row
to highlight its curve and legend temporarily. The focused configuration chart is optional. Bookmarks retain the selected configurations and averaging policy.
Both desktop side panels place an opaque heading and fold button outside their control cards and
scroll independently with the heading fixed at the top,
below the View selector. Saved UI restores both panel scroll positions; narrow layouts use page scrolling.
Chevron buttons collapse either side panel into an edge rail to give the chart more width;
bookmarks also retain those panel states. Optional 3/5/9/17/33-point smoothing changes only the chart;
rankings, tooltips and CSV retain measured values. Measurement-range shading shows observed min–max
for the displayed reference and highlighted algorithm where raw repetitions are retained. Relative
bounds use the same reference mean; smoothing applies equally to the line and bounds. Hovering
a curve, legend or comparison row moves its highlight and band together; leaving restores the saved
selection. Measurement range independently selects Off, Highlight only, Reference only or Both;
line smoothing does not enable or disable bands. Relative views show enabled reference bands in gray,
even when their algorithm curve is hidden. Independent percentage limits above and below 100%
clip only the plot; tooltips, rankings and CSV retain every measurement.

The View selector above the panels switches directly between algorithms on one configuration,
the workload comparison table, and one algorithm across configurations. The last view has an
Algorithm selector. Draw, Measurement range and smoothing are shared across views; enabling bands
once keeps them enabled when switching. Smoothing itself does not enable bands.
X axis independently selects the existing logarithmic spacing or linear byte spacing. Linear
views use clean integer ticks. Both axis choices persist across views, bookmarks and saved UI;
SVG exports record the selected scales. Axis spacing does not change measured values, rankings,
comparison wins, smoothing weights or CSV data.

Ranked selection in the workload table chooses Top 1 through Top 20 or All candidates using the
current ranking workload and metric. It updates checked algorithms and chart curves. Candidates
can include all matching algorithms or a saved pool of checked algorithms. Increasing the count
restores candidates; manual algorithm/group changes return to Custom selection. Bookmarks and
saved UI preserve ranked selection and its pool.
When ranking removes the pinned algorithm, Algorithm changes to the highest-ranked remaining entry
with a visible message. Chart workload and Ranking workload have separate selectors; the latter can
Follow chart workload. Chart byte bounds apply only to the plotted workload;
the comparison table has its own independent range, described below.

Comparison byte range provides minimum/maximum sliders and number fields. It defaults to the
absolute measured minimum and maximum; Full range restores those endpoints. Sliders step through
recorded sizes, while number fields accept any whole-byte bound. The range limits improvements,
point wins, configuration wins and ranking across every table workload. Exact uses key lengths;
Short and Web use recorded maximum-length bounds without changing their input distributions.
Missing workloads show No measurements; overall statistics use only available workloads and
configurations, with measured configuration counts shown explicitly. Bookmarks and saved UI retain
the comparison bounds independently of chart bounds. Full-range endpoints follow the selected
capture's limits. Table CSV exports the resolved `minimum_comparison_bytes` and
`maximum_comparison_bytes` and leaves unavailable statistics blank.

Click an algorithm name in the workload table to pin its chart across checked configurations
and select it in the View header. Hover previews the chart and header selection temporarily. Choose Lines, Bands or Lines and bands; each configuration has its own color.
Hover or focus another algorithm row to preview it, then leave to restore the pin.
Click an algorithm legend entry to save its highlight; hover only previews it. Configuration
curve, band and legend hover emphasize that configuration. Relative values use each capture's
own reference; Fastest considers the eligible ranked candidate pool or selected algorithms. Gray reference shading follows
the focused configuration. Back restores the prior view and layout. Bookmarks and
saved UI retain the pin, drawing mode and configuration focus. Chart CSV includes every displayed
configuration and its provenance; the workload-table CSV remains available separately.
The workload table's selected row follows the header Algorithm, including temporary previews;
it is independent of the algorithm Highlight selector. Highlight selectors also follow hover or
keyboard focus temporarily and identify the saved choice. Enter or Space on a focused legend
entry saves its highlight. Editing other controls does not save a preview.
Bands-only falls back to Lines with a message when the requested bounds are missing, retaining
the band preference for captures with ranges. The complete catalog shows one Select all action.
Folding the right panel from table-only mode explicitly enables its focused chart and updates
the View label; reopening restores table-only mode, including after reload. Reset view in the sticky header restores
default controls and panels, closes details, clears scroll positions and saves the reset state.

Band statistic separately selects observed Min-max or a pointwise confidence interval for the
all-repetition mean. Confidence level selects 90%, 95% or 99%; the browser calculates the endpoints
from the existing mean, repetition count and retained standard error. Confidence mode temporarily
uses all eleven repetitions and disables length smoothing while bands are enabled;
turning bands off or returning to Min-max restores those
preferences. The Student-t interval is `mean +/- t(level,10) * standard_error` and assumes independent,
approximately normal repetitions. Relative bounds use a fixed reference mean rather than a ratio
confidence interval. Standard errors and provenance for 29 captures are retained in the compact
Git LFS `statistics.json.gz` bundle. Captures without these data disable the option.

## Fambo/Tembo development candidates

The [candidate report](fambo_search_20261230.md) contains the qualified implementations,
full 1..4096-byte measurements, mixed workloads, and charts for M5 and Zen5. All four
candidates pass 188/188. The [design](fambo_search_20261230/DESIGN.md) records considered
optimizations and rejections. These candidates do not replace the released Fambo API.

The subsequent [comparison](fambo_comparison_20261230.md) evaluates the candidates against
other algorithms with equal entry-point controls. Open the
[interactive visualizer](https://mboworks.github.io/mbo/hash/) to select algorithms,
highlight a line, compare absolute/relative CPU time or throughput, and export SVG/CSV.

## Analysis reports

- [Complete measurement catalog](hash_all_20261231/README.md): every retained interactive
  capture, with independent machine/compiler, CPU-target, optimization, averaging and
  measurement-set selection. Captures keep their own data and metadata.
- [Explicit CPU-target measurements](hash_targets_20261231/README.md): all 59 algorithms,
  `apple-m1`/`apple-m5` on M5 and `x86-64-v1/v2/v3/v4` on Zen5, with matched `-O2`/`-O3`
  builds, selectable sample means, target-impact tables and complete size sweeps.
- [Fresh eleven-sample measurements](hash_remeasure_20261231/README.md): complete registry,
  matched `-O2`/`-O3` builds, dense constant-placement and caller experiments, with average best
  3/5/7/9 or all 11 selectable in the viewer. Reports also retain the median.
- [Fambo comparisons](fambo_comparison_20261229.md): matched current Fambo,
  Tembo, and reference measurements, with a configurable offline visualizer.
- [FamboNext6 bulk-loop experiments](fambo_bulk_loop_20261231/README.md): output-preserving
  counters, unrolling, deferred folds and prepared operands, with dense M5 confirmation,
  independent registration order and measured assembly.
- [FamboNext6/Next7 dense experiments](fambo_dual_loop_20261231/README.md): all 59 registry
  entries plus 60 output-preserving implementations at 459 exact lengths, with twenty
  CPU-target/optimization profiles and longer same-executable finalist confirmations.
- [Fambo tuning on macOS and Linux](fambo_tuning_20261228.md): size sweeps,
  comparative charts, raw measurements, and independent confirmation.
- [Per-lane constant loading and multiplication-free lanes](lane_hybrids_20261231/README.md):
  output-preserving load policies, matched kernel controls, and retained failed quality experiments.
- [Tembo lane reduction](tembo_reduction_20261229.md): paired multiply/XOR
  performance charts, separate quality results, and Fambo/rapidhash references.
- [Tembo variant selection and quality](tembo_quality_20261229.md): comparisons
  among all working defaults, rankings by key-length range and workload, and
  length-enabled/disabled measurements on macOS and Linux.

## Why this exists

The `mbo/hash/README.md` numbers are sub-nanosecond and are taken on a shared
developer machine. A single median run is dominated by run-to-run contention
noise: a change smaller than ~0.2 ns is invisible, and medians of two runs can
even invert the true ordering. So we:

- Historical reports aggregate by the **mean of the k fastest repetitions**
  (`k = reps/3`, so 3 of 9). The fresh eleven-sample study provisionally uses
  7 of 11 and also provides best 3/11, best 5/11, best 9/11, the all-sample mean and median.
  Selecting lower CPU observations reduces exposure to stalls but can favor
  transient low observations; it does not establish an uncontended cost or
  statistical confidence. All raw observations remain available.
- Apply google/benchmark's own precautions (below).
- Store the **full run context** so a number is always attributable to a
  specific machine, load, toolchain, and source revision.

## Layout

```text
mbo/hash/measurements/
  README.md                    # this design doc
  BUILD.bazel                  # dev-only targets: the quality-table verify test (stripped from releases)
  run_measurements.py          # per-machine runner: one full sweep + smhasher -> a data bundle (nothing else)
  hash_benchmark_report.py     # run / store / tables / plot / smhasher / bundle / publish / verify / quality / consistency (stdlib only)
  hash_algorithms.json         # manual/editorial SOT for the quality tables (role, notice, seeded, starlark, ...; NOT measured data)
  quality_sh_test.sh           # bazel test: the README quality tables match hash_algorithms.json x a bundle, and bundles agree
  build_smhasher3.sh           # reproducible SMHasher3 build (clone + fixes + install plugin + container gcc)
  smhasher3/mbohash.cpp        # in-house mumbo/jumbo and dumbo SMHasher3 registration (includes the real headers)
  charts/<slug>_<cc>_*.svg     # published per-machine charts (committed; rendered by `publish`, verifiable)
  data/<slug>_<cc>_*.tgz       # per-machine measurement bundles, Git LFS, flat (see "Data storage")
```

The C++ benchmark itself (`mbo/hash/hash_benchmark.cc`,
`//mbo/hash:hash_benchmark`) stays in the main module - it is tightly coupled to
the hash internals and is already `testonly` + `tags = ["manual"]`, so it is
dev-only but not shipped. Only the orchestration/storage/reporting lives here.

## What is captured (provenance)

Every stored dataset records, from google/benchmark's `context` plus a few
augmentations, enough to know exactly what produced it:

- **date/time** of the measurement.
- **git revision** of the measured source and whether the tree was dirty - a
  number is meaningless without the exact code it measured.
- **host name**, **CPU count**, **CPU nominal MHz**, **CPU brand/model**, cache
  sizes.
- **OS / kernel** (uname).
- **compiler** name, semantic version, vendor version string, and Apple build
  identifier when present (the benchmark is built `-c opt`).
- requested **C++ standard**, the actual `__cplusplus` value, and the standard
  library implementation/version.
- available macOS deployment-target and SDK macros.
- **Bazel version**, exact benchmark command, configs, and explicit target/host
  compiler options.
- **load average** at measurement time (so a noisy run is identifiable).
- **`cpu_scaling_enabled`**: if frequency scaling is on (it is, on macOS), the
  absolute numbers are unreliable; the tool records it and warns. The min
  aggregate mitigates but does not eliminate this.
- benchmark **parameters**: repetitions, min-time, warmup-time, whether random
  interleaving was on, and the aggregate used (best-`k` mean) with its `k`.

## Methodology / precautions

- Build `-c opt`.
- **9 repetitions** by default: google/benchmark's `tools/compare.py` recommends
  at least 9 for its Mann-Whitney U-test, so two stored raw datasets can be
  compared for statistical significance (`compare.py benchmarks a.json b.json`).
- **`--benchmark_enable_random_interleaving`**: interleaves the repetitions of
  every case, spreading each case across the run so thermal drift and "first
  case runs cold" bias do not accrue to whichever benchmark ran first.
- **`--benchmark_min_warmup_time`**: warm caches and CPU frequency before timing.
- Aggregate by the **best-`k` mean** (see above); we also keep `best_cv` (spread
  of those `k`) plus the full-set min / median / mean per case for transparency.
- Fixed RNG seeds in the benchmark give identical key bytes per length across
  runs (so only timing varies). Throughput is hot-cache (the same key is reused
  in the loop) by design; the latency benchmark serializes a dependency chain
  over a fixed 1024-key set - the cost profile a hash table actually pays.

## Statistics stored per case

Per (width, algorithm, length): `best` (the headline mean of the fastest `k`),
`best_cv` (coefficient of variation **of those `k` samples** - how stable the
estimate is; a full-set CV would just re-report the contention we excluded),
plus `min`, `median`, `mean` (full-set, for context) and the repetition count.
The README tables use `best`; `best_cv` flags a case whose fast tail is itself
noisy and worth re-measuring.

## Data storage, commit policy, contributions

Authoritative numbers cannot come from CI (shared, virtualized runners with CPU
scaling on - see "CI"), so measurements are contributed from real machines
(Apple M5 Pro, AMD Zen5, Intel, ...). Each run produces a fair amount of data:
the raw google/benchmark JSON gzips to ~123 KB (fast) / ~340 KB (full), the
distilled canonical JSON is ~38 KB / ~100 KB, plus the per-algorithm SMHasher3
logs. Across several machines that accumulates, so:

- **Per-machine bundle, Git LFS**
  (`data/<slug>_<cores>c_<compiler>_<gitsha8>_<stamp>.tgz`): one
  gzipped tarball per run holds the _whole_ dataset - the canonical
  `results.json`, the raw `*_raw.json.gz` (for `compare.py` U-tests), and the
  `smhasher.json` + per-algorithm logs. It is Git-LFS-tracked (`.gitattributes`),
  so the blobs stay out of the main pack; unpack to inspect or A/B. Keep the
  current bundle per machine (replace on re-measure); LFS history retains olds.
- **Published charts + tables, plain git** (`charts/<slug>_<compiler>_{64,128}.svg`
  - the hash README perf section): rendered by `hash_benchmark_report.py publish`
    from a SELECTED set of committed bundles - one labeled block per machine. Charts
    carry the machine identifier (subtitle); the tables are the curated `kReadmeSizes`
    subset extracted from the FULL dataset via the `readme_sizes` the benchmark emits
    into its own context (no separate fast run, no second size list to drift). And -
    the point - _verifiable_: `verify` re-renders from the same bundles (a manifest
    publish leaves in the README) and diffs, so every figure is provably from
    committed data and cannot be hand-edited (`_svg_plot` is deterministic). This is
    the ONLY thing that writes to the tree; the measurement run writes nothing but
    the bundle, so it stays authoritative and several runs can go back-to-back.
- The loose run outputs in `data/` are staging only and git-ignored; `bundle`
  packs them into the `.tgz`. This directory is dev-only and stripped from release
  archives, so it never enters a published/BCR offering (the release archive
  carries LFS pointer files here, which is harmless).

## Regenerate / contribute a machine

Two decoupled steps: each machine produces a data bundle (that is ALL the run
writes to the tree, so it stays authoritative and runs can go back-to-back), then
a single `publish` renders the README from the machines you choose.

**1. Measure, per machine** (repo root, clean `main` for authoritative provenance):

```sh
# ALWAYS add the machine's `opt_<machine>` config (defined in .bazelrc): without
# -march/-mcpu the benchmark measures generic codegen, which understates
# SIMD-heavy competitors (xxh3 +27% at 1 KiB under znver5) and can hide
# target-specific pathologies (mumbo is 2x slower under clang znver5 >= 1 KiB).
mbo/hash/measurements/run_measurements.py --config clang --config opt_zen5 --jobs 4      # AMD Zen 5
mbo/hash/measurements/run_measurements.py --config clang --config opt_apple_m5 --jobs 4  # Apple M5
# faster: in-house family only, or perf only
mbo/hash/measurements/run_measurements.py --algos mumbo,jumbo,dumbo --jobs 1
mbo/hash/measurements/run_measurements.py --skip-smhasher
```

New machine: add a `common:opt_<machine> --copt=-march=...` (or `-mcpu=...`)
entry to `.bazelrc` first. The `--config` values are recorded in the dataset
context, so the tuning target is part of the bundle's provenance.

ONE full perf sweep runs first and alone (SMHasher3 would contend for CPU and
skew the sub-ns numbers), then the battery (`--jobs` at once; pass/fail is
load-independent, so that only trades cores for wall-clock). SMHasher3 is built
and run in a container (`build_smhasher3.sh`, via `docker run`). The run packs a
per-machine Git-LFS bundle and prints its path - commit it:

```sh
git add mbo/hash/measurements/data/<bundle>.tgz
git lfs push origin HEAD && git push
```

**2. Publish, once** - render the README from the bundles you want to feature:

```sh
mbo/hash/measurements/hash_benchmark_report.py publish \
    --bundles data/<m1>.tgz data/<m2>.tgz data/<m3>.tgz
git add mbo/hash/README.md mbo/hash/measurements/charts
```

`publish` cuts the marker region in the hash README and re-appends one labeled
block per bundle (charts + curated tables), in the listed order; `--bundles` is
the selection. `verify` (no args, from the repo root) re-checks every featured
bundle against the committed charts, reading the machine list back from the
README's manifest.

The pipeline steps are also usable individually: `run` (perf -> canonical JSON),
`bundle` (pack a run), `tables` / `plot` (render from any canonical JSON _or_ a
bundle `.tgz` directly - given positionally or via `--results`/`--bundle`),
`publish`, `verify`. `plot --kind` selects the curves: `throughput` (the 64- and
128-bit one-shot charts, default), `latency` (the mixed-length latency curve, now
that it sweeps the full size set), or `all`. `plot --scale` selects the axes:
`log-log` (default - ns spans ~4 decades, so a linear y crushes the fast
algorithms) or `linear-log` (linear y, log x, to read absolute ns gaps in a
narrow range); x is always log since lengths are sampled geometrically.

### Highlighting one algorithm

Download a generated SVG and open it directly in a browser. Hover over a legend
entry, focus it with Tab, or select it with a click or Enter to show its line in
bold color above the muted comparison lines. A selected entry persists after
the pointer moves away. **Reset focus** restores the exported chart. The SVGs
use CSS and fragment links; they contain no scripts or external dependencies.
Markdown image previews remain static.

For a focused image that also works in previews and exported documents, pass
`--highlight ALGORITHM` to `plot`. The algorithm keeps its color and is drawn
last with a thicker line; the remaining lines are gray. Only chart sections
containing that algorithm are rendered. An absent algorithm is an error.

```sh
python3 mbo/hash/measurements/hash_benchmark_report.py plot results.json \
  --kind all --highlight fambo --out /tmp/fambo.svg
```

The same option accepts Tembo names such as `tembo_5_4` and applies to the
available latency and Short/Web throughput sections. Original measured values,
axis ranges, and relative-cost calculations remain unchanged.

`MBO_HASH_BENCHMARK_TEMBO_REDUCTION=1` registers the 11 optional XOR-reduction
configurations with `_X` suffixes, alongside the default multiply-reduction
configurations. The length-mixing default remains the same for each pair.
Combine this setting with `MBO_HASH_BENCHMARK_FULL=1` for the full size sweep.

### Configurable comparison

The [hash comparison viewer](https://mboworks.github.io/mbo/hash/) indexes
[every retained interactive capture](hash_all_20261231/README.md). Its
[dense comparison](fambo_dual_loop_20261231/README.md) measures 119 algorithm and
implementation entries at 459 exact lengths across twenty explicit CPU-target configurations:
`apple-m1`/`apple-m5` on M5 and `x86-64-v1/v2/v3/v4` on Zen5 with GCC and Clang,
each at `-O2` and `-O3`. Select the average best 3/5/7/9 or all eleven samples.
Machine/compiler, CPU target, optimization, averaging and measurement set have separate
selectors. Earlier nine-sample captures retain their recorded best-three mean.
The complete reports provide precise CSVs, protocol details and reproduction commands. The
[candidate comparison](hash_visualizer.html) retains its separate focused profiles.

Controls select 64-bit only, 128-bit only, or both; recorded SMHasher PASS/FAIL or
unknown results; Starlark, streaming and constexpr support; seed/key mode;
algorithm/reference license; and additional third-party notice requirements.
Algorithm groups remain distinct. Hidden selections survive width and capability
changes. CPU/throughput, absolute/relative values, highlighting, bookmarks, and
SVG/CSV exports remain available.

Each group checkbox enables or disables its visible algorithms. A gray mixed
state marks a partially selected group. Filtered-out selections are preserved.
The focused Fambo and Tembo viewers include the recorded capability and quality
metadata and link to the complete viewer with the machine and selection retained.

The [catalog HTML](hash_all_20261231/visualizer.html) and every adjacent
`measurements-*.data.js` file open offline without a server or client-library download.
Keep the files and `viewer-files.json` together. Only the selected capture's files load;
they use native browser gzip decompression. The
[catalog generator](fambo_dual_loop_20261231/generate_catalog.py) preserves each original
profile and its recorded capability/quality metadata. The
[dense report generator](fambo_dual_loop_20261231/generate_report.py) rebuilds that study
from retained summaries bound to the complete raw captures.
Full statistical campaigns stay offline; standalone candidate checks use twenty
representative inputs. The existing browser job verifies controls and exports
through `tools/coverage_web` using its existing Chromium installation.

The [earlier focused comparison](https://mboworks.github.io/mbo/hash/fambo-20261229/) and
[Tembo reduction comparison](https://mboworks.github.io/mbo/hash/tembo-20261229/) retain
independent datasets.

The [Fambo finalist decision study](fambo_finalists_20261230/README.md) adds twelve
confirmation profiles with **72 exact sizes through 1 MiB**, plus Short/Web workloads.
Select the **Fambo finalists** profile group to compare current Fambo, Tembo4/5, the
six/seven-lane candidates, output-preserving backend alternatives, and wider bulk
candidates. Seed zero, opaque seed and independent registration-order profiles remain
separate. The [comparison report](fambo_finalists_20261230/COMPARISON.md) includes the
facade-inlining measurements, qualification, size bands, charts and precise CSVs.

The [Fambo/Tembo layout study](fambo_tembo_layout_20261231/README.md) adds **114 exact
sizes through 1 MiB**, including dispatch/window boundaries, and twelve confirmation
profiles. Its [focused viewer](https://mboworks.github.io/mbo/hash/fambo-layout-20261231/)
compares separated medium dispatch, independent bulk unrolling, Tembo5 layouts and
qualified five-lane Fambo. Separate [screen profiles](fambo_tembo_layout_20261231/screens.html)
retain the full Tembo-family and rejected masked-medium experiments. The
[alias design](fambo_tembo_layout_20261231/FAMBO_ALIASING.md) records the proposed immutable
dated identities, shared C++/Starlark selection and optional Starlark port requirements.

The [FamboFuse finalizer study](fambo_fuse_20261231/README.md) compares one-product
finalizers with FamboNext6, current Fambo, Tembo5, and rapid. Its
[standalone viewer](fambo_fuse_20261231/visualizer.html) provides **116 exact sizes
through 1 MiB**, Short/Web mixtures, nine repetitions, and explicit full/focused
quality status. Source snapshots, constant/mixing screens, rejected recipes, and
finalizer assembly remain in the study.

The [Tembo5 implementation study](tembo5_optimization_20261231/README.md) retains
primary and reversed-registration runs for five output-preserving optimizations at
**137 exact sizes through 1 MiB**. Its [combined viewer](tembo5_optimization_20261231/visualizer.html)
includes the complete registry and qualified FamboFuse profiles. Hover a curve or
legend to temporarily override the saved highlight; moving away restores it.

## SMHasher3 quality (`smhasher`)

`hash_benchmark_report.py smhasher --algos all --smhasher3 <path>` runs the
SMHasher3 battery over a set of algorithms (default `all`, which **includes the
legacy `dumbo`**) and stores a pass/fail + failing-family summary as JSON with
the same provenance, plus each run's full log under `data/`.

It drives a **built SMHasher3 executable** (`--smhasher3`). `build_smhasher3.sh`
is the reproducible build: it clones SMHasher3 at the pinned commit, applies the
two documented fixes (missing `<cstdlib>` in `lib/AEStest.cpp`; replace
`-march=native`), and builds it with gcc in a container - matching the
methodology in `../README.md`. The third-party algorithms are SMHasher3
built-ins and work immediately. The injected mbo plugin is compiled as C++23,
matching the language mode used for the same headers in the Bazel build.

The in-house `mumbo`/`jumbo` and `dumbo`, `fambo` are registered by
`smhasher3/mbohash.cpp`,
which `#include`s the ACTUAL `mbo/hash` headers (so the real implementation is
verified, not a transcription). `build_smhasher3.sh` copies the headers + plugin
into the tree and registers the source, so one script run yields a SMHasher3
that recognizes `mumbo-64` / `jumbo-128` and `dumbo-64`. Registration names live
in `_SMHASHER_NAMES` and match `SMHasher3 --list`.

Last verified run (2026-07): **mumbo-64/jumbo-128** and **dumbo-64** all PASS
188/188 (dumbo redesigned into a compact single-lane MUM hash).

### Generated quality tables (`quality`, `consistency`)

The two SMHasher3 tables in `../README.md` (the "Algorithm overview" and the
"Results" table) are GENERATED, not hand-edited. `hash_benchmark_report.py quality
--bundle <bundle>` renders both between their `<!-- BEGIN/END ... -->` markers,
merging `hash_algorithms.json` (the manual/editorial columns) with the measured
verdict/score/failures re-parsed from the bundle's logs (the stored `smhasher.json`
predates parser fixes, so the LOGS are the truth). `quality --check` verifies the
committed tables without writing - the `quality_sh_test` bazel test / CI gate.

Two names the committed bundles have no real data for (`FNV-1a-64` /
`MurmurHash3-128`, run under invalid short names) are supplied by a hardcoded
`_MISSING_MEASURED` stopgap, warned about on every render; delete each once a
bundle carries the real measurement.

`hash_benchmark_report.py consistency` cross-checks that all bundles from the same
source git SHA report identical measurements (a SMHasher3 verdict is a property of
the algorithm, not the machine), so a divergent or broken run is caught.

## Output filenames

Loose staging files the tool writes are prefixed `YYYYMMDD_HHMMSS_` (local wall
clock, one stamp per invocation) so runs never overwrite each other. The
committed artifact is the per-machine bundle
`data/<slug>_<cores>c_<compiler>_<gitsha8>_<stamp>.tgz` - the slug
derived from the dataset's own `uname` + CPU brand, the `compiler` reported by the
benchmark binary (`clang-NN` / `gcc-NN`, so GCC and Clang builds on one machine
stay distinct), the SHA from its provenance - so a bundle is self-identifying and
collision-free across machines and toolchains.

## Comparison charts

Multiple measurement bundles can be compared graphically using the `diff-charts`
sub command of the `hash_benchmark_report.py` tool. Example:

```sh
./mbo/hash/measurements/hash_benchmark_report.py diff-charts --bundles mbo/hash/measurements/data/linux*.tgz --algos mumbo dumbo rapidhash
```
