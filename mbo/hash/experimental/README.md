# mbo/hash/experimental

Research implementations, benchmark drivers and test sources for Tembo and the Fambo candidates.
This directory has no Bazel or CMake targets and is excluded from release archives. The sources
are available from a source checkout. Recorded measurements, quality logs, charts and the
[interactive viewer](../measurements/hash_all_20261231/visualizer.html) remain under
[`mbo/hash/measurements`](../measurements/README.md).

## Tembo API

Include `mbo/hash/experimental/hash_tembo.h` and use namespace
`mbo::hash::experimental::tembo`. The supported `mbo/hash/hash.h` umbrella does not export Tembo.

```cpp
#include "mbo/hash/experimental/hash_tembo.h"

using Hash = mbo::hash::experimental::tembo::Algorithm<5, 4>;
constexpr auto value = Hash::GetHash64("example", 5381);
```

## Research sources

| Directory                      | Contents                                                     |
| :----------------------------- | :----------------------------------------------------------- |
| `fambo_bulk_loop_20261231`     | Next6 loop, fold and prepared-operand experiments            |
| `fambo_dual_loop_20261231`     | Next6/Next7 dense drivers and implementation alternatives    |
| `fambo_finalists_20261230`     | Finalist and split-dispatch implementations                  |
| `fambo_fuse_20261231`          | Finalization, mixing and domain-separation experiments       |
| `fambo_search_20261230`        | Initial candidates, benchmark templates and workload helpers |
| `fambo_tembo_layout_20261231`  | Medium dispatch and bulk-unrolling alternatives              |
| `hash_remeasure_20261231`      | Constant-placement and registry benchmark sources            |
| `lane_hybrids_20261231`        | Per-lane mixing and loading experiments                      |
| `recorded`                     | Original umbrella, Tembo, registry and test sources          |
| `tembo5_optimization_20261231` | Tembo5 loader, short-path and loop alternatives              |

## Standalone workspace

Raw repetition captures, assembly dumps, runner logs and intermediate summaries are local
research evidence. They are not included in the checkout. All published numeric profiles,
metadata and provenance use the single compact Git LFS bundle documented in the
[measurement catalog](../measurements/hash_all_20261231/README.md#data-and-offline-use).
Fetch that bundle and run `bundle.py` to generate the viewer assets without compiling C++.

`prepare.py` creates an isolated workspace with the recorded include paths and original hash
registry. Algorithm and benchmark sources keep their recorded bytes; `sources.json` maps each original
path to its source here and records its digest. A formatting-only unit-test cleanup records its
current digest separately as `formatted_sha256`; the original digest remains recorded.
The original shared load header is an XZ snapshot, restored only in standalone workspaces. The normal checkout's supported headers and build
rules are not modified by workspace preparation.

The workspace uses the reproduction copies in `recorded/` for the original umbrella, Tembo API,
registry, shared load helpers and tests. The namespaced `hash_tembo.h` at this directory's root is a separate experimental
entry point; drivers for changes to that entry point include it directly.
Recorded headers keep their original logical guards, which the guard checker validates through
`sources.json`. Live experimental headers follow the normal physical-path guard rule.

```sh
python3 mbo/hash/experimental/prepare.py --output /tmp/mbo-hash-research
cd /tmp/mbo-hash-research
```

Use an empty output directory outside the checkout. The helper copies `mbo/` so benchmark and
report generators can write their outputs without modifying the checkout or retained evidence.
Git metadata is omitted. Other repository directories are linked for tool/dependency configuration. Edit research sources
in this directory, then prepare a fresh workspace. `experimental-workspace.json` records the
actual source digests staged in that workspace.

Compile a selected driver directly with the configured compiler and its existing Abseil and
Google Benchmark dependencies. Set `CPPFLAGS`, `LDFLAGS` and `LDLIBS` for those dependencies:

```sh
"${CXX:-c++}" -std=c++23 -O3 -I. ${CPPFLAGS:-} \
  mbo/hash/measurements/fambo_dual_loop_20261231/dense_benchmark.cc \
  ${LDFLAGS:-} ${LDLIBS:-} -o dense-benchmark
```

The measurement generators and capture tools retain their paths under `mbo/hash/measurements`
inside the prepared workspace. Full report regeneration additionally needs the local raw capture directories from the measurement
run. With those captures available, regenerate the dense report with:

```sh
python3 mbo/hash/measurements/fambo_dual_loop_20261231/generate_report.py
```

Experimental C++ tests, registry probes and benchmark executables are standalone work. Normal CI
checks the supported library, retained data catalog and viewer without compiling these variants.
Quality results belong to the exact recorded implementation and configuration. New hash values
require actual-source qualification; retained results do not qualify a modified algorithm.

## Tembo configuration

`tembo::Algorithm<kNumLanes, kNumConsts, kSecretLoopInit, kLengthMixing, kReduction>` selects
2–16 lanes of 16 bytes and 3–40 constants. `kSecretLoopInit` defaults to `false`;
`true` initializes the bulk lanes with additional constants.

`kLengthMixing` selects `tembo::SeedLengthMixing::kDisabled` or `kEnabled`.
It defaults to `kEnabled` above four lanes when `kSecretLoopInit` is `false`,
except for the measured five-lane/four-constant configuration. It defaults to
`kDisabled` otherwise. The selection is compile-time: `kEnabled` adds
the original input length to the initial state for inputs longer than 16 bytes.
`Algorithm::kSeedLengthMixing` exposes the selected value. The free
`tembo::GetHash64` template accepts the same fourth argument.

`kReduction` selects `tembo::LaneReduction::kMultiply` (the default) or `kXor`.
It combines the active bulk-lane states before the existing tail and finalizer.
`kMultiply` uses the established MUM reduction; `kXor` XORs the lane states.
`Algorithm::kLaneReduction` exposes the selected value. The free
`tembo::GetHash64` template accepts the same fifth argument. Reduction changes
apply only when a bulk window is processed. Quality results apply to each
complete configuration; an XOR configuration does not inherit the default's
SMHasher3 result.

```cpp
using WithInitialLength = mbo::hash::experimental::tembo::Algorithm<
    3, 4, false, mbo::hash::experimental::tembo::SeedLengthMixing::kEnabled>;
using WithoutInitialLength = mbo::hash::experimental::tembo::Algorithm<
    5, 4, false, mbo::hash::experimental::tembo::SeedLengthMixing::kDisabled>;
using XorReduction = mbo::hash::experimental::tembo::Algorithm<
    4, 4, false, mbo::hash::experimental::tembo::SeedLengthMixing::kDisabled,
    mbo::hash::experimental::tembo::LaneReduction::kXor>;
```

The [lane-reduction report](../measurements/tembo_reduction_20261229.md) provides
separate XOR quality results and matched macOS/Linux performance charts, with an
[interactive comparison](https://mboworks.github.io/mbo/hash/tembo-20261229/).

The quality table measures the default configurations with `kSecretLoopInit=false`.
The [Tembo variant report](../measurements/tembo_quality_20261229.md) compares all
11 working defaults by key-length range and Short/Web workload on macOS and Linux.
It includes full quality results and length-enabled/disabled comparisons for
the three defaults with initial length mixing disabled.
