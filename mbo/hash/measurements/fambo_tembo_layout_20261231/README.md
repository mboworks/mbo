# Fambo and Tembo dispatch/layout study

Chart and CSV links open the corresponding viewer selection. Use its SVG/CSV export controls. Raw repetitions, assembly and runner logs remain local research evidence.

[Interactive confirmations](https://mboworks.github.io/mbo/hash/fambo-layout-20261231/)
([offline HTML](visualizer.html)); [exploratory screens](screens.html).

## Scope

Separate medium-prefix dispatch from long-loop unrolling; compare Tembo5 implementation layouts;
test five-lane Fambo values; and check the Tembo family for avoidable wrapper and layout costs.
Public Fambo keeps its current values and selection. The local [alias design](FAMBO_ALIASING.md)
covers immutable dated identities, build-time defaults and optional Starlark ports.

## Confirmation results

The lowest balanced CPU row is `fambo_next6` in the main comparison and
`fambo_next6` in the independent reversed-registration run. The seed controls below
retain their own complete measurements. Small margins describe these sampled workloads.

Negative percentages use less CPU than the six-lane candidate in the same executable. Each row
is a complete fixed implementation. Exact, Short and Web receive equal geometric weight;
Exact uses the original 72 lengths so extra boundary samples do not change the aggregate.

| Implementation       | M5 Pro / Clang 23.1.5 | Zen5 / GCC 15.2 | Zen5 / Clang 23.1.7 | Balanced CPU |
| -------------------- | --------------------: | --------------: | ------------------: | -----------: |
| `fambo6_dispatch_u4` |                +0.60% |          +4.72% |              -0.23% |       +1.40% |
| `fambo6_u1`          |                +2.95% |          -1.11% |              +0.25% |       +1.25% |
| `fambo_api`          |                +6.08% |          +4.60% |              +0.15% |       +4.20% |
| `fambo_next5_u1`     |                +4.08% |          -1.82% |              -0.18% |       +1.50% |
| `fambo_next5_u4`     |                +1.28% |          -0.39% |              +1.73% |       +0.97% |
| `fambo_next6`        |                +0.00% |          +0.00% |              +0.00% |       +0.00% |
| `fambo_next7`        |                -0.48% |          +0.97% |              +5.17% |       +1.27% |
| `tembo5_api`         |                +4.60% |          -0.90% |              +1.27% |       +2.37% |
| `tembo5_flat_u4`     |                +4.97% |          +4.77% |              +0.64% |       +3.82% |

Balanced CPU gives M5 and Zen5 equal weight; GCC and Clang split the Zen5 half. It compares
one fixed implementation across every size. It does not select the fastest algorithm per input.

### Independent registration and estimator checks

| Implementation       | M5 repeat | GCC repeat | Clang repeat | Balanced primary median |
| -------------------- | --------: | ---------: | -----------: | ----------------------: |
| `fambo6_dispatch_u4` |    +1.69% |     +4.84% |       -0.02% |                  +1.29% |
| `fambo6_u1`          |    +3.54% |     -1.33% |       +0.12% |                  +1.21% |
| `fambo_api`          |    +6.96% |     +4.24% |       +0.02% |                  +4.51% |
| `fambo_next5_u1`     |    +4.64% |     -1.97% |       +0.10% |                  +1.48% |
| `fambo_next5_u4`     |    +0.91% |     -0.40% |       +3.16% |                  +0.84% |
| `fambo_next6`        |    +0.00% |     +0.00% |       +0.00% |                  +0.00% |
| `fambo_next7`        |    -0.21% |     +0.85% |       +5.09% |                  +1.19% |
| `tembo5_api`         |    +6.17% |     -1.10% |       +1.14% |                  +2.76% |
| `tembo5_flat_u4`     |    +5.00% |     +2.51% |       +4.11% |                  +4.24% |

| Implementation       | Balanced seed 5381 | Balanced seed zero | Balanced opaque seed | Balanced repeat |
| -------------------- | -----------------: | -----------------: | -------------------: | --------------: |
| `fambo6_dispatch_u4` |             +1.40% |             +1.49% |               +1.88% |          +2.03% |
| `fambo6_u1`          |             +1.25% |             +1.42% |               +0.79% |          +1.45% |
| `fambo_api`          |             +4.20% |             +4.26% |               +5.19% |          +4.51% |
| `fambo_next5_u1`     |             +1.50% |             +1.73% |               +0.60% |          +1.81% |
| `fambo_next5_u4`     |             +0.97% |             +0.82% |               +0.16% |          +1.14% |
| `fambo_next6`        |             +0.00% |             +0.00% |               +0.00% |          +0.00% |
| `fambo_next7`        |             +1.27% |             +1.43% |               +1.10% |          +1.35% |
| `tembo5_api`         |             +2.37% |             +2.47% |               +2.11% |          +3.05% |
| `tembo5_flat_u4`     |             +3.82% |             +3.61% |               +3.23% |          +4.15% |

Narrow differences require these repeat checks. Identical short-input arithmetic can produce
different code layouts in complete functions. These measurements do not establish significance.

## Tembo organization

The production change marks `tembo::Algorithm::GetHash64` with the existing force-inline macro.
The arithmetic, defaults, constraints and hash values remain unchanged. Old-facade controls call
the unchanged free kernel through the previous unannotated wrapper. Disassembly is bound to
each timed binary; the records identify actual kernel calls rather than assuming inlining.

The initial dispatch screen predates the annotation: its `tembo5_api` entry uses the old wrapper.
Confirmations use the annotated API and an explicit `tembo5_old_facade` control together.
Forced inlining can enlarge call-site code; the retained assembly identifies that tradeoff.

| Compiler              | Lanes | API CPU vs old facade | API bulk CPU vs old facade |
| --------------------- | ----: | --------------------: | -------------------------: |
| M5 Pro / Clang 23.1.5 |     3 |               -25.75% |                     -1.43% |
| M5 Pro / Clang 23.1.5 |     4 |               -25.95% |                     -0.03% |
| M5 Pro / Clang 23.1.5 |     5 |               -25.69% |                     -0.09% |
| M5 Pro / Clang 23.1.5 |     6 |               -27.40% |                     +0.16% |
| M5 Pro / Clang 23.1.5 |     7 |               -27.34% |                     +0.01% |
| M5 Pro / Clang 23.1.5 |     8 |               -27.88% |                     -0.15% |
| M5 Pro / Clang 23.1.5 |    12 |               -33.05% |                     -0.63% |
| M5 Pro / Clang 23.1.5 |    16 |               -33.65% |                     -0.31% |
| Zen5 / GCC 15.2       |     3 |               -25.09% |                     -0.06% |
| Zen5 / GCC 15.2       |     4 |               -30.46% |                     +0.09% |
| Zen5 / GCC 15.2       |     5 |               -30.39% |                     -0.02% |
| Zen5 / GCC 15.2       |     6 |               -28.20% |                     -0.16% |
| Zen5 / GCC 15.2       |     7 |               -28.83% |                     +0.23% |
| Zen5 / GCC 15.2       |     8 |               -27.87% |                     +0.69% |
| Zen5 / GCC 15.2       |    12 |               -31.38% |                     -3.26% |
| Zen5 / GCC 15.2       |    16 |               -31.11% |                     +0.81% |
| Zen5 / Clang 23.1.7   |     3 |               -22.88% |                     -0.08% |
| Zen5 / Clang 23.1.7   |     4 |               -26.70% |                     +0.11% |
| Zen5 / Clang 23.1.7   |     5 |               -26.73% |                     -0.17% |
| Zen5 / Clang 23.1.7   |     6 |               -27.13% |                     -0.11% |
| Zen5 / Clang 23.1.7   |     7 |               -28.37% |                     -0.12% |
| Zen5 / Clang 23.1.7   |     8 |               -27.74% |                     +0.39% |
| Zen5 / Clang 23.1.7   |    12 |               -28.78% |                     -0.20% |
| Zen5 / Clang 23.1.7   |    16 |               -27.64% |                     -1.74% |

The equivalent pack-based layout separately retains every lane initialization salt, multiply
reduction tree, tail constant and exact-window boundary. It does not show a consistent family-wide
benefit against the existing inline kernels. Compile-time branches disappear during specialization;
source length alone does not measure runtime overhead. The production kernel stays organized as-is.

| Compiler              | Lanes | Flat CPU vs inline kernel | Flat bulk CPU vs inline kernel |
| --------------------- | ----: | ------------------------: | -----------------------------: |
| M5 Pro / Clang 23.1.5 |     3 |                    -0.56% |                         -0.80% |
| M5 Pro / Clang 23.1.5 |     4 |                    +0.52% |                         +0.04% |
| M5 Pro / Clang 23.1.5 |     5 |                    -4.45% |                         +0.24% |
| M5 Pro / Clang 23.1.5 |     6 |                    -0.23% |                         +0.00% |
| M5 Pro / Clang 23.1.5 |     7 |                    -0.40% |                         -0.13% |
| M5 Pro / Clang 23.1.5 |     8 |                    +0.13% |                         -0.01% |
| M5 Pro / Clang 23.1.5 |    12 |                    -0.19% |                         -0.01% |
| M5 Pro / Clang 23.1.5 |    16 |                    +0.25% |                         -0.97% |
| Zen5 / GCC 15.2       |     3 |                    +2.06% |                         +0.03% |
| Zen5 / GCC 15.2       |     4 |                    +0.55% |                         -0.25% |
| Zen5 / GCC 15.2       |     5 |                    +0.11% |                         +0.05% |
| Zen5 / GCC 15.2       |     6 |                    -0.09% |                         +0.12% |
| Zen5 / GCC 15.2       |     7 |                    +0.16% |                         +0.01% |
| Zen5 / GCC 15.2       |     8 |                    -0.19% |                         -0.41% |
| Zen5 / GCC 15.2       |    12 |                    -0.46% |                         +3.10% |
| Zen5 / GCC 15.2       |    16 |                    +1.13% |                         +0.07% |
| Zen5 / Clang 23.1.7   |     3 |                    -0.03% |                         +0.00% |
| Zen5 / Clang 23.1.7   |     4 |                    +1.18% |                         -0.00% |
| Zen5 / Clang 23.1.7   |     5 |                    +0.52% |                         +0.15% |
| Zen5 / Clang 23.1.7   |     6 |                    -0.08% |                         -0.03% |
| Zen5 / Clang 23.1.7   |     7 |                    -1.00% |                         -0.11% |
| Zen5 / Clang 23.1.7   |     8 |                    +2.46% |                         +0.03% |
| Zen5 / Clang 23.1.7   |    12 |                    -0.05% |                         +0.12% |
| Zen5 / Clang 23.1.7   |    16 |                    -1.32% |                         -0.07% |

## Cross-applied changes

| Entries                        |                       Values |                                     Implementation choice |
| ------------------------------ | ---------------------------: | --------------------------------------------------------: |
| `fambo5_mask_u1/u4`            | new five-lane Fambo identity |            fixed masked medium prefixes; one/four windows |
| `fambo6_dispatch_u1/u4`        |                   FamboNext6 | explicit medium counts; independent one/four-window loops |
| `fambo6_mask_u1/u4`            |                   FamboNext6 |            fixed masked medium prefixes; one/four windows |
| `fambo7_dispatch_u4`           |                   FamboNext7 |                      explicit medium counts; four windows |
| `fambo7_mask_u4`               |                   FamboNext7 |                fixed masked medium prefixes; four windows |
| `fambo_next5_u1/u4`            | new five-lane Fambo identity |             five lanes, eight constants, one/four windows |
| `tembo5_api/inline/old_facade` |           Tembo 5/4 multiply |           annotated API, direct control, previous wrapper |
| `tembo5_dispatch_u1/u4`        |           Tembo 5/4 multiply |           explicit medium counts below the 80-byte window |
| `tembo5_flat_u1/u2/u4`         |           Tembo 5/4 multiply |     equivalent pack-based loops with one/two/four windows |
| `tembo5_lean_u4`               |           Tembo 5/4 multiply |        equivalent Fambo small loader and four-window loop |
| `tembo5_mask_u1/u4`            |           Tembo 5/4 multiply |        fixed masked serial medium steps; one/four windows |

- Explicit Fambo medium dispatch is measured independently with one- and four-window bulk loops;
  the existing two-window variant remains a control in the complete screen.
- The five-lane prototypes apply the smaller bulk lane count to the Fambo seed, parallel medium
  prefixes and XOR reduction. They retain the documented MBO table and require a new output identity.
- Tembo5 receives equivalent one/two/four-window scheduling, explicit medium dispatch and the
  Fambo small loader. Each is compared with the existing inline kernel before any production change.
- Fixed masked prefixes are tried in both the parallel Fambo and serial Tembo medium paths.
  Extra products lose clearly on M5; the exact-size and mixed-workload losses remain recorded.
- The proven facade annotation applies to the entire Tembo family. Broad kernel reorganization
  and a new public Fambo selection are deferred because the measurements do not establish a
  consistent layout improvement across these compilers.

## Qualification

| Actual source    |    SMHasher3 | LE verification | BE verification |
| ---------------- | -----------: | --------------: | --------------: |
| `fambo_next5_u1` | PASS 188/188 |        2CEBCBE2 |        052304AD |
| `fambo_next5_u4` | PASS 188/188 |        2CEBCBE2 |        052304AD |
| `tembo5_flat_u1` | PASS 188/188 |        609CCC01 |        1F75691F |

The five-lane hashes change long-input values and need their own full qualification. Unroll one
and four preserve one identity and are both registered from their actual sources. Full logs,
pinned verification values, source snapshots and the pinned SMHasher revision remain in `quality/`.
Other layouts preserve the six/seven-lane or Tembo identities and have differential proof evidence.
A failed candidate is retained as evidence and cannot become the selected implementation.

The [offline proof index](../hash_all_20261231/README.md#data-and-offline-use) retains three campaigns on each compiler:
13,376,704 original layout comparisons; 18,883,968 comparisons including masked layouts;
and 983,920 additional comparisons of the five XOR configurations used by the family screen.
Inputs include affine, zero and incremental byte patterns, every length from 0 through 4096,
four seeds, unaligned starts and large inputs through 1 MiB. The original/masked campaigns use
sixteen offsets for the Fambo/Tembo5 layout comparisons and four offsets for generic family checks.
The added XOR campaign also uses four offsets. Probe archives, source snapshots, compiler commands
and source/binary hashes remain bound to each result. Standalone checks use twenty representative inputs.

## Measurement method

Each profile measures 114 exact lengths from 1 byte to 1 MiB plus nine Short and nine Web mixtures.
The additional points cover one byte below, at and above selected 64–1024-byte dispatch/window
boundaries. The exact manifest retains every sampled length. Complete
observations remain available even when the aggregate uses only the original 72 exact lengths.
Every case has nine randomly interleaved repetitions. Main confirmations use 0.02 seconds per
sample; seed-zero, opaque-seed and reversed-registration confirmations use 0.01 seconds.
Screens use 0.005 seconds. CPU is the mean fastest three samples; throughput uses the highest
three. CSVs retain nine-decimal metrics, medians and full-sample coefficients of variation.

All builds use generic `-O2`, cached compilers and the same workload generator. Confirmations
and second-stage screens use Google Benchmark 1.10.0 on all hosts. The initial Linux screen
and generic family screen used cached 1.9.5; their comparisons are exploratory within one binary.
Their absolute timings are not merged with the 1.10.0 captures. The Linux 1.10.0 library was
built from cached upstream source; exact commands and source/library hashes are retained.

M5 uses libc++; Zen5 GCC and Clang use libstdc++. Compilation and quality checks finish before
timings on the same host. Raw captures retain platform context, commands, load, source snapshots
and compiler/binary/library hashes. Results describe these machines and sampled workloads.

[Rejected alternatives and complete screens](SCREENS.md).
[Subsequent reference comparison](COMPARISON.md).

## M5 Pro / Clang23.1.5 / generic

[relative measurements](visualizer.html#profile=macos-generic&workload=exact)

[medium measurements](visualizer.html#profile=macos-generic&workload=exact&minimum=17&maximum=64)

[bulk measurements](visualizer.html#profile=macos-generic&workload=exact&minimum=8192&maximum=1048576)

[web measurements](visualizer.html#profile=macos-generic&workload=web)

## Zen5 / GCC15.2 / generic

[relative measurements](visualizer.html#profile=linux-gcc-generic&workload=exact)

[medium measurements](visualizer.html#profile=linux-gcc-generic&workload=exact&minimum=17&maximum=64)

[bulk measurements](visualizer.html#profile=linux-gcc-generic&workload=exact&minimum=8192&maximum=1048576)

[web measurements](visualizer.html#profile=linux-gcc-generic&workload=web)

## Zen5 / Clang23.1.7 / generic

[relative measurements](visualizer.html#profile=linux-clang-generic&workload=exact)

[medium measurements](visualizer.html#profile=linux-clang-generic&workload=exact&minimum=17&maximum=64)

[bulk measurements](visualizer.html#profile=linux-clang-generic&workload=exact&minimum=8192&maximum=1048576)

[web measurements](visualizer.html#profile=linux-clang-generic&workload=web)

## Reproduction

```sh
python3 mbo/hash/measurements/fambo_tembo_layout_20261231/generate_report.py
```

Charts, HTML, CSVs and distilled profiles derive from retained observations. Headers and the
bounded benchmark generator retain implementation experiments; archived sources retain the
exact screen programs. Standalone checks cover twenty input cases, registry coverage, proof/source
integrity and generated artifact equality. Full statistical and performance campaigns stay offline.
