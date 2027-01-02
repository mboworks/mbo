# Infrastructure and publishing

This applies the lessons from [proto PR 100](https://github.com/mboworks/proto/pull/100)
and xff PRs 835–848, excluding 841. Run `bazel test //...`,
`python3 -m unittest discover -s tools -p '*_test.py'`, and `pre-commit run --all-files`.

## Local clang-tidy

Build with `bazel build --config=clang-tidy //...`, then run
`./compile_commands-update.sh` before `pre-commit run clang-tidy --all-files`.
The enforcing hook is report-only. Missing prerequisites, stale compilation databases,
parse errors, and findings fail the check. The clang-tidy job also uses that compiler database
to run `mbo/container/experimental/frozen_compile_test.py`: a successful baseline compile,
negative construction diagnostics, and C++26 interface compilation.

`require_serial: true` gives one coordinator ownership of all workers; pre-commit filename
batching cannot multiply worker pools. The default is `max(1, min(2, CPUs - 1))`, further
limited by selected translation units. `CLANG_TIDY_JOBS=1` reduces contention; a positive
integer overrides the default, while `auto` selects it. CI explicitly uses its runner CPU count.
These are worker limits, not operating-system CPU or memory quotas. Independently launched
commands do not share a global limit. Interruptions terminate active children and prevent queued
work from starting. Source-only changes remain focused, while header/build changes retain
mbo's conservative full-sweep behavior and SMHasher exclusions.

LLVM 23's renamed checks retain the established policy in `.clang-tidy`: the HICPP signed-bitwise
exclusion uses its new `bugprone` name, and deprecated `zircon` aliases follow the existing
`fuchsia` exclusion. STYLE_CPP's per-initializer trailing-comma choice remains owned by
clang-format. Const analysis and the other correctness checks remain enabled; required implicit
conversions, generic move-only operations, and exception-injection tests document their narrow
exceptions at the relevant source locations.

## Build caches and CI

With `--config=clang`, the hermetic LLVM module selects Apple's native linker (`auto`)
for macOS ARM64 and x86_64, following [proto PR 118](https://github.com/mboworks/proto/pull/118).
The toolchain supplies the matching linker capabilities; `.bazelrc` does not override the
linker executable or allow unresolved symbols through `dynamic_lookup`. Linux retains
the toolchain's bundled LLD default. Both target and host configurations use Bazel's
`--macos_minimum_os=11.0` settings so Apple platform metadata and compile/link actions
agree on the deployment target.

The LLVM module uses a Git override while standalone runtime support awaits
a toolchains_llvm release. On Linux x86-64 and AArch64, the selected hermetic LLVM 23
package provides the compiler, linker, formatter and symbolizer.
Bazel downloads a glibc 2.28 sysroot and a compatible runtime for the
selected configuration. This keeps the same glibc baseline on newer hosts.
The base, ASan, UBSan, TSan and MSan packages contain the corresponding prebuilt
libraries. Fresh CI runners download these archives outside the saved Bazel
disk cache. Build tools use the base runtime.

The selector prefers compatible hermetic packages and falls back to official
LLVM if the platform has no matching runtime. macOS uses the SDK libc++. The pinned toolchain supplies its own Darwin configuration for
rules_cc. The packaged mbo module omits the development LLVM include, so
consumers using their own compiler do not inherit the override.

`bazel test --config=msan //...` enables MemorySanitizer on Linux x86_64.
The feature override selects instrumented libc++ and libc++abi with the same
LLVM 23 compiler used by the other sanitizer jobs. No sanitizer suppressions
are configured. Linux LLVM jobs and the Bazel compatibility matrix use
`ubuntu-24.04`. Regular GCC and CMake jobs continue to use `ubuntu-latest`.
The digest unit-test target uses four shards so its million-byte vectors retain the existing
small-test timeout under MSan. Every test case still runs; the timeout and sanitizer checks
are unchanged.

The standalone hash research workspace retains capture/source/quality validation and complete report
regeneration. Normal CI validates the retained catalog and viewer; experimental algorithm binaries
and their C++ tests are outside the standard build graph.

`bazel test --config=tsan //mbo/container/experimental/hamt:hamt_shared_node_test
//mbo/container/experimental/hamt:hamt_node_value_test
//mbo/container/experimental/hamt:hamt_source_domain_test` checks the three threaded ownership/refcount
targets on Linux with LLVM 23. The required `thread-sanitizer` job runs only those targets and
uses the normal bounded compiled-output cache policy under the separate `tsan-llvm23` namespace.
TSan stops on the first reported race; no suppressions are configured. Hermetic Clang builds also
enable `-Wthread-safety`. This validates reference ownership, not unsynchronized publication or
mutation of HAMT containers, which continue to require the documented external synchronization.

Two additional optimized Bazel jobs use distribution Clang/LLD 22 and the distribution's default
standard library: one on the `ubuntu-26.04` host, and one in the official `ubuntu:26.10` container
on that host. Both run the full existing test suite, differential hashing, and disabled-mangling
checks through the reusable runner and participate in `done`. They do not add sanitizer, coverage,
or tidy matrix entries. The container covers Ubuntu 26.10 userspace on the host's kernel.
Distribution LLD handles both target and build-tool links; the Ubuntu 26.10 binutils 2.47
linker crashed while linking the MoPe build tool in the initial validation run.
MoPe uses `clang-format` from the pinned `toolchains_llvm` distribution for every compiler,
including GCC and distribution Clang. These jobs do not install or select another formatter.
The formatting action uses the `@llvm_toolchain_llvm//:clang-format` executable target and
its runfiles so the formatter and its declared dependencies are available inside Bazel sandboxes.
Containers use Docker's init process to reap the Bazel server before cache upload. They
explicitly shut down Bazel after tests so PRs also exercise process reaping.
Container bootstrap installs its Git/LFS, GitHub CLI, Python, and package tooling before checkout;
the setup action installs Bazelisk 1.30.0 in the container and uses the repository Bazel pin. Compiler
probes reject a different compiler family or Clang major version. Cache namespaces include the
Ubuntu userspace release, compiler mode/version, and existing build/dependency axes.

Cache only compiled outputs: Bazel disk caches and the CMake job's ccache directory. Bazel keys separate OS, architecture, compiler/version, Bazel
version, build configuration, dependency hash, run, and attempt. Only main saves generations;
PRs and releases restore main caches. Legacy main prefixes provide a migration fallback.
Do not upload extracted LLVM distributions or downloaded module repositories.

Hash research implementations, including Tembo and Fambo candidates, live under
[`mbo/hash/experimental`](../mbo/hash/experimental/README.md). They have no normal Bazel or CMake
C++ build/test targets. Bazel ignores the directory; CMake discovery and clang-tidy scope selection
also exclude it. The supported hash umbrella and its test/benchmark registry do not include Tembo.
Release archives exclude these research sources.
Raw 2026-12-31 repetition captures, assembly dumps, runner logs and intermediate summaries
remain local research evidence. Normal CI and Pages publishing use the published measurement
data and provenance without those raw archives.

The standalone workspace helper restores the recorded include layout and original registry without
changing the checkout. Full SMHasher3, differential campaigns, experimental C++ tests, benchmark
compilation, timing sweeps and study-specific source/regeneration checks run there. Existing
qualification, captured source bytes, logs and measurements remain retained evidence.

Normal CI keeps data-only catalog validation/regeneration, the viewer's model/browser tests and the
supported library checks. Catalog/viewer tests do not compile research variants or execute timing
campaigns. Matched compiler/optimization measurements and all selectable sample means remain
available from the recorded data; no measurements are discarded by the build separation.

The default Bazel version is 9.3.2; the minimum supported release and compatibility rung is
Bazel 9.2.0. Bazel 8's dependency-metadata patches and root-only compatibility overrides are
removed, so development and downstream builds resolve the same published dependency metadata.
The registry presubmit supplies both macOS deployment-target flags at 11.0, matching native
archive-consumer builds; dependencies do not inherit the root module's `.bazelrc` settings.
Its Ubuntu 24.04 tasks install Clang/libc++ 23 from the LLVM APT repository, scoped by `signed-by`,
and explicitly select that compiler and standard library for compilation and linking rather than
the image's unsupported defaults. macOS uses Apple Clang. Both platforms exercise the same targets
with Bazel 9.2 and 9.x; GCC remains covered by main CI and independent archive-consumer jobs.

Release coverage and the separate release build/test job both explicitly select the pinned
hermetic LLVM toolchain. The reusable packaging workflow does not inherit the coverage runner's
compiler selection, so its `bazel_test_command` must retain `--config=clang`. The BCR source
template references the uploaded `mbo-<tag>.tar.gz`, whose `mbo-<version>/` prefix matches
`strip_prefix`; the publisher computes its integrity from that archive. Generated installation
instructions link to tag-pinned module files and require consumers to select their own compiler
and C++23 flags. The checkout-only development module is not a standalone consumer template.
The metadata template preserves the maintainer's numeric GitHub ID, required by registry validation.

The required `release-artifacts` matrix packages committed HEAD using the real release-preparation
script in a disposable clone, then extracts and validates that tarball. Independent native-toolchain
Bazel consumers run on Linux with 9.2.0 and 9.3.2 and on macOS with 9.3.2; independent CMake
consumers run on both platforms. They exercise new public containers and string APIs without
inheriting mbo's `.bazelrc`, toolchain, or root overrides. The archive stores version metadata as
`VERSION.txt`, never `VERSION`, which would shadow `<version>` on case-insensitive filesystems.
The dev-only `bazelmod/BUILD.bazel` is excluded so recursive external queries do not load Hedron.
Checkout-only `.bazelrc`, `.bazelignore`, the compilation-database launcher and its target list
are excluded. The reusable LLVM and development module declarations remain available; the latter
also provides CMake's test-only xxHash reference URL. Patching does not retain `.orig` backups.
Bazel verification traverses the dependency closure of every non-test target in the extracted
archive, so dangling dependencies in that closure fail. The CMake consumer
links the overall `mbo::mbo` target and executes its public-container/string checks.
Every `measurements` directory is excluded recursively at any depth, including raw captures,
LFS pointers, charts, viewers, generators and reports. Website-only `release-site.json`, tools
and standalone hash research are also excluded. Archive validation rejects measurement files,
even empty measurement directories, and website publication metadata before extraction. A fixture
exercises the real packager against all five current measurement locations and a synthetic future
location while checking that adjacent public headers survive. CMake generation ignores measurement
packages, and the dependency guard covers measurement labels across all libraries. Measurements
remain available from the repository and published website rather than the library source tarball.
`tools/release_archive.py` owns the exclusion policy used by both packaging and extraction checks.
During packaging, relative Markdown links and inline code paths to excluded content become links
to the matching source tag; excluded chart images use tag-pinned raw URLs. Public links remain
local. Generated viewers recorded in the publication manifest use the matching versioned website
snapshot, since those HTML files are absent from Git. Missing source targets without a generated-file
entry fail packaging. The root archive README explains that commands using omitted tooling require
a checkout.
Before packaging and again after extraction, verification checks every retained Markdown link,
including reference links and HTML resources, for a local target. It rejects local Bazel labels
and input paths, C++ includes, known CMake source-directory paths and shell Bazel labels that
resolve into excluded content. Fenced documentation examples, external repositories and test
fixture strings are not local dependencies. These static checks complement the native consumer
builds; they do not execute every documented development command or validate remote URLs/anchors.
Run `python3 tools/release_artifact.py` locally on committed changes; use `--archive PATH` to
validate an existing or downloaded release. These jobs do not tag, upload, or publish releases.
`tools/trigger_release.sh`, including its dry run, requires the latest main-push CI run for the
exact prospective tag commit to have succeeded, including the aggregate `done` gate. A green PR
run, older main commit, or older successful run cannot substitute for that validation.
`--norewind_lost_inputs` keeps cached-action output checks enabled when CI cache
trimming evicts individual CAS blobs, so missing outputs cause a rebuild. Repository
downloads use 20 connector attempts and 20 downloader retries, with connector retry
backoff capped at five seconds.

Before upload, stop the correct Bazel server and synchronously trim largest files first,
oldest first at equal size. The starting limit is 600,000,000 uncompressed bytes and a compressed
entry must be strictly below 700,000,000 bytes. These conservative initial budgets replace the
old policy that discarded an entire upload above 500 MiB. They are not measured optimal sizes
for mbo. A read-only inventory on 2026-09-17 found 108 entries totaling 7,933,025,070
bytes; the largest main build cache was macOS ASan at 344,079,951 compressed bytes.
Compressed sizes do not establish uncompressed payload needs. Use the one-day cache measurement artifacts, final job inventory, and Bazel disk-cache
hit statistics to decide whether configuration-specific budgets should change. The inventory
uses 10 GB as a planning budget, not a claim about account-specific limits.

Retire old main generations only after the exact usable replacement appears in the inventory.
Missing, empty, oversized, equal-age, or newer generations do not authorize retirement.
Trusted main-only maintenance removes closed-PR/tag caches, superseded generations, and
oversized entries. A cache API failure defers immediate retirement.

Coverage starts alongside lint. Every existing matrix job remains in the final required gate.
The existing GCC, Clang, macOS, sanitizer, and Bazel compatibility matrix stays intact.

The `cmake-gcc` job builds all CMake library, command-line, and benchmark targets
with GCC 15 on Ubuntu and runs the existing C++ tests through CTest. Builds and tests use all
runner CPUs through `CMAKE_BUILD_PARALLEL_LEVEL` and `CTEST_PARALLEL_LEVEL`. It also repeats the glob
test to verify fresh temporary directories on repeated invocations. A second configuration
enables compiler exceptions and checks requirement exceptions and disabled hash mangling,
including the optional wrappers and Stringify option validation. A separate consumer project verifies
`add_subdirectory` and the transitive C++23, include, and link requirements of `mbo::mbo`.
This job participates in `done`; it does not replace any Bazel, sanitizer, lint, or coverage gate.
The default, exception/configuration, and consumer builds use CMake's C/C++ compiler launchers
with ccache. PRs restore main generations; only successful main jobs save them. CMake keys use a
separate `cmake-ccache-v1` family partitioned by OS, architecture, GCC version, dependency/build-adapter
hash, run, and attempt. Compiler-content checks protect reuse when an installed compiler changes.
The ccache limit is 500 MB; saving synchronously cleans the cache and rejects a payload at or above
600,000,000 bytes. The shared compressed entry ceiling remains 700,000,000 bytes. Retirement requires
an exact usable main replacement and preserves other cache families, configurations, and newer runs.
One-day cache measurements feed the existing final storage report.

A clean rebuild of the configuration test must produce actual direct or preprocessed cache hits.
The job summary separates the initial library/binary/test build counters from the cache-verification
and alternate-build counters. CMake build trees and fetched dependencies remain local and are
excluded from uploads.

## Preparation profiles

Experimental HAMT production headers are included in the `container` coverage category through
its recursive glob. HAMT integration tests use the generic StringInterner from `mbo/strings`.
Manual HAMT benchmarks are listed explicitly for clang-tidy; benchmark translation units remain
excluded from coverage reporting by `coverage_policy.json`.

The reusable coverage runner serves main, PRs, and releases. The supplemental exception-policy
targets include the experimental frozen containers' construction and lookup failures,
the experimental circular buffer's checked operations and its deque integration,
the shared value-pop suite across all sequence endpoints, Json array pop requirements, and
the optional wrappers' checked access and assignment, and Stringify option validation. The
value-pop exception tests disable optional return-value elision to exercise the single-move
contract. Its primary and exception-policy
coverage invocations write separate `coverage-preparation.json.gz` and
`coverage-exceptions-preparation.json.gz` traces. Later `bazel info` calls do not overwrite them.
The `coverage-preparation-profile` artifact retains both for seven days, even after failure.
Missing traces warn without hiding the underlying coverage failure.

The traces include repository fetches, Starlark repository functions, Starlark builtins, and
fetch events. Compare their durations with elapsed time, action critical path, executed actions,
and cache hits before deciding that downloading, extraction, analysis, or compilation dominates.
xff's timing improvements are evidence for measuring these phases, not predicted mbo speedups.

## Coverage and publishing

Both Pages publishers temporarily pin the patched `deploy-pages` action from
[upstream PR 455](https://github.com/actions/deploy-pages/pull/455) to address
[issue 451](https://github.com/actions/deploy-pages/issues/451), observed in
[coverage publication run 52519791756](https://github.com/mboworks/mbo/actions/runs/52519791756).
Artifact discovery makes up to five attempts when the requested artifact is absent, with delays
of 1, 2, 4, and 8 seconds. Duplicate matches, service errors, and deployment failures retain their
existing failure behavior. Per-attempt artifact names keep reruns separate. Replace the commit pin
with an official upstream release once it includes the fix.

The trusted coverage publisher archives every identified report and attempt before replacing a
target URL, including late reports that cannot replace a newer latest report. Aggregate history,
policy and patch data, and original run metadata remain indefinitely; detailed LCOV source pages
expire seven days after original completion. Shared compressed page bases and manifests retain
recent source views without duplicating each full HTML tree. Main stays first; merged
PRs and releases follow by actual merge/tag timestamps, while open and unknown reports follow by
workflow creation time. Closed-unmerged PRs are omitted from the overview while direct reports
remain. Aggregation ancestry is provenance and is verified for squashed parents without changing
measured identities. Replacement freshness is independent: an older slow run cannot overwrite a
newer report.

Both publishers compact the retained tree before committing, then measure the complete deployment
after artwork installation. `storage-report.json` records section totals; 200 MB warns and a 9 GB
payload guard stops packaging. The supported Pages site limit remains 1 GB. Publication snapshots
are fetched shallowly, source ancestry uses `blob:none`, and historical Git objects are not rewritten.
See [published site storage](site-storage.md) for retention, browser requirements, and validation.

Both Pages publishers copy the [hash speed viewer](https://mboworks.github.io/mbo/hash/) and the
earlier Fambo and Tembo comparisons from their trusted `main` checkout into the deployment copy.
Every Pages refresh picks up the current measurements without a release. The release builder
resolves these live links to the standalone HTML files from the tag, so a release keeps its own
measurements. The live paths and corresponding files are listed in `tools/hash_viewers.py`.
The complete catalog stores all 195 profiles in one approximately 15 MiB Git LFS bundle,
`mbo/hash/measurements/hash_all_20261231/measurements.json.gz`. A separate approximately 6 MiB
`ranges.json.gz` retains extrema for 29 exactly identified captures, including every dense configuration.
The mean bundle contains compact numerical
means, original view metadata, provenance and import/publication digests. Raw repetitions,
runner/build logs, assembly and intermediate exports stay local. `bundle.py` generates ignored
browser assets from this source without compiling C++. CI and both Pages publishers fetch only
this measurement bundle in addition to the existing quality bundles where required.

CPU-target comparisons use adjacent HTML pages. Generated views share gzip data files through
native browser decompression. Both publishers stage one shared copy under `hash/data/` and
rebase only the deployment copies' data paths. Architecture routes and bookmarks are preserved.
Tagged releases generate their own assets and retain their relative directory structure through
`release-site.json`. Generated assets must match the tracked `generated-files.json` checksum
manifest, which also supplies their publication mappings without listing hashed filenames in
`release-site.json`. Gzip checksums cover decompressed content and all wrapper bytes, so zlib transport differences do not
change content identities. Missing files, mismatched content, arbitrary untracked inputs and symlinks remain errors. Offline use requires keeping the generated directory structure together.

Both full-site publishers add shared MBO Works favicons to the staged deployment copy only.
Retained release snapshots remain unchanged. The README uses the shared logo at 64 by 64 pixels.
Release tags remain numeric semantic versions and existing immutable release/BCR flows remain
in place. No dependency or toolchain pins change as part of this infrastructure adaptation.

## Documentation browser tests

The release-site test job provisions Node 22 and the Playwright version pinned in
`tools/coverage_web/package-lock.json`. One Chromium installation covers both the retained
coverage viewer and the Fambo comparison visualizer. `npm test` checks the hash viewer's
model, offline operation, hosted URLs, algorithm and metric controls, bookmarks, line
highlighting, tooltips, and SVG/CSV exports. The Bazel measurement test independently checks
the retained catalog's data, provenance, metadata and reproducible viewer files. Study-specific
source checks and report regeneration run in the standalone research workspace.
Configuration comparison tests verify the twenty-run cohort, strict point-win counts,
per-capture filters, subset/group selection, sample means, empty selections, breakdowns,
table exports, independent CPU/point-win/configuration-win ranking and bookmarks. Compact
payloads use at most five significant digits, capped at four decimal places. Point wins use the
published values; rounding can turn very close measurements into ties. Original full-precision
evidence remains local. Measurement loading uses
at most two concurrent configuration requests and discards stale comparison updates.
Panel checks cover independent collapse/expansion, recovered chart width, keyboard operation,
bookmarked panel states and mobile layout. Both desktop panels have bounded vertical scrolling
and sticky headings/fold controls outside their control cards, with matching opaque backgrounds. Their viewport offset follows the View toolbar's measured height,
including wrapping after a resize. Narrow layouts retain normal page scrolling. Panel scroll positions
are appended to the saved scroll list so older entries keep their existing indices.
The left controls use 336 px and dropdowns use 13 px text. Viewer preferences persist in a compact
one-year cookie, with browser-storage fallback for direct files. Explicit URL state takes precedence.
Tests cover all controls and selections, details/breakdown expansion, scrolling, reloads and return visits.
Every generated HTML/data companion remains below 500 KiB. Data-only Bazel tests materialize
viewers in temporary directories and verify all 1,626,574 points, metadata, recorded means,
publication digests and deterministic regeneration directly from the LFS source. The complete
catalog and regeneration targets have medium size; regeneration renders the entire catalog twice
and compares every output, which exceeds the small-test 60-second budget on hosted macOS runners.
Optional centered weighted smoothing has 3/5/9/17/33-point scales and affects the chart/SVG only.
The Measurement range selector independently chooses Off, Highlight only, Reference only or Both;
line smoothing does not enable or disable bands. Bands use 18% opacity. Curve, legend and table
hover/focus move the temporary highlight and band together; leaving or cancelling restores the saved choice.
Highlight/Both axes include all displayed ranges and stay fixed during hover; Reference-only uses
reference bounds. This also covers large displays that exceed
JavaScript argument-count limits. They retain all-sample
min–max bounds, with the same reference normalization and smoothing as the curves. Historical profiles
without raw-archive identities stay line-only. Tests verify source checksums, complete repetitions,
outward bound rounding, raw rankings/CSV, curve hovering, hover/focus band replacement/restoration and saved smoothing/band settings.
Relative reference bands are gray around 100%, including hidden reference curves. Fastest uses
the winning algorithm at each coordinate. Independent upper/lower limits offer 5/10/20/50/100 percent
or unrestricted; clipping changes only the plot. Logarithmic axes keep a positive floor at a
100-percent lower limit. Tests cover both metrics/scales, asymmetric caps, gray hidden/fastest
references, saved limits, tooltip values and complete CSV data.
A View selector above both panels directly switches between algorithms on one configuration,
the workload table and one algorithm across configurations. Draw and Measurement range are shared
across chart modes, while smoothing remains independent. The pinned algorithm is remembered even
when the algorithm chart or table is active. Older URLs and cookies retain their displayed drawing
behavior. Tests switch all modes with panels collapsed, verify smoothed lines and bands, and check
reloads and pin restoration.
The workload table selects Top 1 through Top 20, All candidates or Custom selection. The candidate
source is either all matching algorithms or a captured pool of checked algorithms. Selecting fewer
entries retains that pool for later expansion. Ranking workload/criterion, filters, configurations
and sample means recompute the selection; manual algorithm/group changes restore Custom selection.
Fastest uses the same eligible candidate pool for chart and table references. Ranked results are
reused when updating the checked selection; saved UI encodes restricted candidate names by index.
Tests cover growth/shrinkage, CPU and throughput, all ranking criteria, mixtures, restricted pools,
manual overrides, chart/checkbox synchronization and persistent state.
The workload table also opens a pinned, single-algorithm chart across checked configurations.
Table algorithm-name clicks pin the algorithm and update the View header selector; the adjacent
details icon opens the configuration breakdown. Hover/focus previews another algorithm and header
selection without persisting it. Algorithm legend clicks save the highlight; hover previews it and
leaving restores the saved choice. Tests verify pointer/keyboard activation, highlight persistence,
hover restoration, reloads and the separate details action. Lines/Bands/Both and a
configuration focus are saved in the URL and compact cookie; Back restores the prior chart/layout.
Per-configuration references preserve the full selected algorithm pool for Fastest. Curves use
stable cohort colors, and hover focuses curves, bands and legends together with stationary axes.
The table's selected row follows the header Algorithm and its temporary preview, independently of
the algorithm Highlight selector. Algorithm/configuration Highlight selectors expose previews with
saved-choice indicators. SVG legends are keyboard buttons; Enter/Space persists the selection and
restores focus after redraw. Other control edits cannot persist a temporary highlight.
Ranked selection replaces an excluded pin with the highest-ranked remaining algorithm and a notice.
Chart workload and Ranking workload are named separately; ranking may follow the chart workload.
Chart byte bounds apply only to the plotted workload. Comparison byte range has separate minimum/
maximum sliders and number fields, defaulting to the capture's absolute measured limits. Sliders
step through measured sizes; explicit fields accept arbitrary byte bounds. The comparison range
filters every workload's coordinates before gains, point/configuration wins and ranking are
computed. Mixed coordinates represent recorded maximum-length bounds; their input distributions
are unchanged. Empty workloads show No measurements and do not enter overall statistics; counts
include only configurations with measurements. Full range restores live capture endpoints.
Bounds persist in bookmarks/cookies, and CSV reports the actual comparison limits with blank
unavailable statistics. Model/browser tests cover all workloads, missing coordinates, inclusive
boundaries, independent chart limits, ranking, keyboard/crossing handles, reset and reloads.
Bands-only falls back to Lines with a message when bounds are missing, retaining saved drawing
preferences. Confidence averaging/smoothing overrides apply while confidence bands are enabled;
turning bands off restores stored preferences. Panel folding explicitly exposes a focused chart
in table-only mode and restores the prior table state on reopening, including across reloads.
Reset view restores controls, panels, details and scroll positions and persists the default state.
The sticky View banner uses shared grid rows for labels, selectors and Reset, with its explanation
on a separate full-width row. Narrow layouts stack Algorithm beneath View/Reset. Geometry tests
verify aligned controls, wrapping explanations, stable preview heights and mobile widths.
X axis separately selects logarithmic (default) or linear byte spacing. Linear ticks use clean
integer intervals and measured endpoints. Curves, bands and hover geometry share the chosen
transform; rankings, measured values and CSV stay unchanged. Bookmarks/cookies retain the X
choice independently of Y scale. Model/browser tests cover proportional spacing, hover, degenerate
single-point ranges, SVG labels, view switches, bare-URL restoration and reset.
Duplicate all-entry presets are hidden. Focused model/browser tests cover these state transitions.
Relative configuration charts normalize each capture against its own reference at each size.
Lines and Lines and bands show a gray reference curve for every checked capture. In relative mode
they coincide at 100%; absolute mode retains captured CPU/throughput means. Reference curves use
the same averaging, smoothing, byte limits and axes as target curves. Hovering a target curve, band
or configuration legend, or saving a configuration highlight, emphasizes its matching reference
in darker gray. The shared 100% line does not arbitrarily pick a capture. Leaving restores the
saved emphasis or all-gray references. Bands-only hides both target and reference curves.
Reference curves contribute to absolute axis bounds and matching tooltips, while rankings and
measurement CSVs continue to contain only target algorithm rows. SVG exports include the curves.
A faint gray reference envelope uses the smallest normalized lower bound and largest upper bound
across checked configurations with recorded reference bounds, including captures with no target
measurements in the current range. Raw bounds remain available in tooltips; the displayed envelope
encloses each capture's smoothed bounds. Missing bounds create gaps and per-size contributor counts
identify coverage. The envelope uses 6% opacity and remains present during hover. A hovered or saved
configuration highlight adds its matching reference band at 18% opacity; leaving restores the saved
highlight or the envelope alone. Reference-only mode also follows hover. The envelope describes
configuration spread, including in confidence mode; it is not a pooled confidence interval.
SVG and tooltips include both reference layers; measured CSV values and rankings stay unchanged.
Sample choices unavailable in a capture
are excluded explicitly. A bounded three-entry cache retains projected chart views; configuration
loading continues to use the existing two-request limit. Browser tests cover pin/preview restoration,
subsets, drawing modes, reloads and configuration emphasis; model tests check captured means,
matched references, empty/filtered choices and per-configuration CSV provenance.
Historical self-contained pages use lossless gzip transport if template compaction alone exceeds
the 500 KiB budget. Regeneration checks preserve all wrapper bytes and decompressed data while
allowing compressor implementations to produce different deflate streams.
Band statistic offers observed min/max and browser-calculated pointwise Student-t intervals at
90%, 95% or 99% confidence. The separate statistics LFS bundle retains CPU/throughput standard
errors and counts for 29 profiles. Extraction verifies original archive/provenance identities and
every repetition before computing `sample_stddev / sqrt(11)`; it stores no raw repetitions or
interval endpoints. Standard errors round upward at 0.0001% of the primary mean. The browser
uses `mean +/- t(level,10) * standard_error` and adds half of the mean's encoded decimal unit to
cover its display precision. Existing means and min/max sources are unchanged; scoped LFS fetching
includes the new file. Confidence levels can change using the already-loaded statistics.
Confidence charts use all-sample means and no length smoothing. Workload comparisons always use
the selected Average of policy, independently of chart bands or confidence level. Controls and
Workload comparison both expose synchronized Average of selectors; inline notes explain the chart
exception. Table summaries and CSVs record their actual averaging choice without a CI label or
filename suffix. Confidence level controls only pointwise chart intervals, not confidence in wins.
Returning to min/max charts restores the selected average and stored smoothing preference.
Controls, bookmarks and cookies retain all choices. Chart CSV/SVG exports record effective
averaging and `ci90`/`ci95`/`ci99`.
The model assumes independent, approximately normal repetitions. Relative intervals hold the
recorded reference mean fixed and do not claim bounds for a performance ratio. Signed limits
survive export; automatic axes use linear scale if needed and explicit log axes clip at their
visible floor. Unsupported captures disable confidence selection. Tests cover known standard
errors, full capture identities, upward coding, three confidence levels, mean policy, ranking,
reference normalization, restored preferences, offline loading and opaque panel headers.
The visualizer adds no client library dependency or separate browser provisioning step.

## Contributor rules

`AGENTS.md` describes contributor obligations; `GIT_RULES.md` owns branch and PR operations.
`STYLE_CPP.md` and `STYLE_SH.md` own language conventions. This rollout corrects stale lint
instructions without replacing mbo's detailed C++ rules or bashtest-specific shell test policy.
