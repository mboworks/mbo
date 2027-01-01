# Fambo finalist decision

[Interactive profiles](https://mboworks.github.io/mbo/hash/#profile=finalists-macos-generic)
([offline HTML](../hash_visualizer.html#profile=finalists-macos-generic)).

## Decision summary

The six-lane hash remains the general-purpose direction. Its output-equivalent unroll-one backend
is the stronger Zen5 choice; four-window scheduling retains the better M5 balance. FamboNext7
remains the strongest fixed M5 balanced candidate. The primary common-build difference between
FamboNext6 and FamboNext7 is small; repeat and median tables are part of the decision.

A second algorithm would serve large buffers, rather than the mixed Web distribution. Eight lanes
provide the portable bulk compromise; twelve lanes give the larger M5 bulk gain with a larger
Zen5 penalty. Adding a separate public short-key name is not supported by a distinct measured
latency contract here. Public names and promotion remain a subsequent API decision.

| Candidate         | M5 CPU vs inline Fambo | Zen5 CPU vs inline Fambo | Overall CPU vs inline Fambo | Overall bulk CPU vs inline Fambo |
| ----------------- | ---------------------: | -----------------------: | --------------------------: | -------------------------------: |
| `fambo12_bulk`    |                 -2.52% |                   +1.27% |                      -0.64% |                          -26.47% |
| `fambo6_dispatch` |                 -5.00% |                   +0.12% |                      -2.47% |                          -22.09% |
| `fambo6_u1`       |                 -2.07% |                   -2.61% |                      -2.34% |                          -23.49% |
| `fambo8_bulk`     |                 -5.51% |                   +3.80% |                      -0.96% |                          -26.70% |
| `fambo_next6`     |                 -5.64% |                   +0.22% |                      -2.75% |                          -23.89% |
| `fambo_next7`     |                 -6.34% |                   +1.09% |                      -2.70% |                          -25.33% |

Overall weights M5 and Zen5 equally; Zen5 weights GCC and Clang equally. CPU combines Exact,
Short and Web equally. Bulk uses only the eight exact lengths from 8 KiB through 1 MiB.
Every row uses one fixed kernel across all input lengths. Negative values use less CPU.

### One hash identity with scheduling per target

| Target                | Six-lane backend | Primary CPU vs inline Fambo | Repeat CPU vs inline Fambo |
| --------------------- | ---------------: | --------------------------: | -------------------------: |
| M5 Pro / Clang 23.1.5 |    `fambo_next6` |                      -5.64% |                     -6.25% |
| Zen5 / GCC 15.2       |      `fambo6_u1` |                      -4.72% |                     -4.86% |
| Zen5 / Clang 23.1.7   |      `fambo6_u1` |                      -0.46% |                     -0.51% |

These are the measured complete-kernel choices for the same six-lane hash values. This table
describes a possible target selector, not a separately benchmarked selector facade. Both backends
are checked for output equivalence. Any promoted facade should retain that identity and confirm
its generated call sites. A per-length mixture of the fastest algorithms is not reported.

[Detailed cross-algorithm comparison, losing size bands and sensitivity checks](COMPARISON.md).

## Candidate identities

| Name              | Bulk lanes | Loop unroll |                          Hash identity |
| ----------------- | ---------: | ----------: | -------------------------------------: |
| `fambo12_bulk`    |         12 |           4 |                        new bulk output |
| `fambo6_dispatch` |          6 |           2 | FamboNext6; fixed medium prefix counts |
| `fambo6_u1`       |          6 |           1 |           FamboNext6; loop layout only |
| `fambo8_bulk`     |          8 |           4 |                        new bulk output |
| `fambo_next6`     |          6 |           4 |           qualified six-lane candidate |
| `fambo_next7`     |          7 |           4 |         qualified seven-lane candidate |

All candidates retain the MBO secret table, small-input packing, parallel medium-prefix products,
length injection, and final consolidation. Eight- and twelve-lane candidates change bulk outputs.
The twelve-lane candidate cycles eight table entries and salts the additional initial states with
existing table entries multiplied by distinct odd integers. It does not add new secret constants.

Unrolling, explicit medium dispatch, and a separated bulk function were screened as output-preserving
backend choices. The independent confirmation retains the strongest medium and loop alternatives.
A compiler-specific backend can preserve values; selecting a different lane count by CPU cannot.

[All layout screens and rejected alternatives](SCREENS.md).

## Qualification

| Candidate         |    SMHasher3 | LE verification | BE verification |
| ----------------- | -----------: | --------------: | --------------: |
| `fambo12_bulk`    | PASS 188/188 |        FC5AE984 |        7BCF7C40 |
| `fambo6_dispatch` | PASS 188/188 |        963E8F95 |        1B1FD9F6 |
| `fambo6_u1`       | PASS 188/188 |        963E8F95 |        1B1FD9F6 |
| `fambo8_bulk`     | PASS 188/188 |        2D299501 |        831E87D9 |
| `fambo_next6`     | PASS 188/188 |        963E8F95 |        1B1FD9F6 |
| `fambo_next7`     | PASS 188/188 |        A4560A7D |        8521574E |

Both six-lane layout variants also pass complete actual-source runs. Their outputs match FamboNext6
in the retained cross-compiler differential comparisons and twenty compile-time/runtime standalone inputs.
Full statistical campaigns remain offline. Source snapshots identify the exact measured and qualified code.

The offline [layout proofs](proofs/index.json) compare 2,097,664 output-preserving cases per compiler:
all lengths 0–4096, sixteen alignments, four seeds, and eight backend alternatives. They also retain
identical fingerprints for eight- and twelve-lane outputs across all three compilers.
These differential checks use one deterministic byte pattern; the full SMHasher battery is separate.
The [probe](verify_layouts.py) retains exact compiler commands and source/binary hashes.

The [current-source checks](proofs/current-index.json) retain the same layout and bulk fingerprints
with bounds-safe constant-table access and explicit binary-load pointers. Captured timings and
full qualification logs retain their original source hashes. Verification executables are byte-identical
to the original builds on all three compilers.

## Measurements

`tembo4_inline` uses four lanes with XOR reduction; `tembo5_inline` uses five lanes with multiply
reduction. Both call the existing Tembo kernels with forced inlining. Current Fambo is measured
through the public API, the previous facade control and a direct inline control.

Each profile measures 72 exact lengths from 1 byte to 1 MiB and 18 bounded Short/Web workloads.
Nine repetitions are randomly interleaved. The main run uses a 0.02-second minimum; seed and
independent registration-order checks use 0.01 seconds. Screens use 0.005 seconds.
CPU is the mean fastest three repetitions; throughput is the mean highest three. CSVs retain medians
and full-sample coefficients of variation. Size bands weight sampled lengths equally.
All builds use generic `-O2`; no per-CPU output selection is used. Mac Clang uses libc++;
Zen5 GCC/Clang use libstdc++. Builds and statistical tests run separately from timings on each host.
Short/Web measurements are mixed-length throughput workloads. Web has median 45 bytes and p90 120 bytes;
it is not a substitute for the separate 8 KiB–1 MiB hot-cache exact-size measurements.

## M5 Pro / Clang 23.1.5 / constant seed 5381

| Candidate         | Exact CPU vs inline Fambo | Short CPU vs inline Fambo | Web CPU vs inline Fambo |
| ----------------- | ------------------------: | ------------------------: | ----------------------: |
| `fambo12_bulk`    |                   -10.24% |                    -0.50% |                  +3.73% |
| `fambo6_dispatch` |                   -10.21% |                    -5.56% |                  +1.12% |
| `fambo6_u1`       |                    -9.10% |                    +1.47% |                  +1.82% |
| `fambo8_bulk`     |                   -10.88% |                    -4.65% |                  -0.70% |
| `fambo_next6`     |                   -10.72% |                    -4.90% |                  -1.04% |
| `fambo_next7`     |                   -12.59% |                    -4.90% |                  -1.16% |

![relative measurements](candidates-macos-generic-relative.svg)

![medium measurements](candidates-macos-generic-medium.svg)

![bulk measurements](candidates-macos-generic-bulk.svg)

![web measurements](candidates-macos-generic-web.svg)

## M5 Pro / Clang 23.1.5 / constant seed 0

| Candidate         | Exact CPU vs inline Fambo | Short CPU vs inline Fambo | Web CPU vs inline Fambo |
| ----------------- | ------------------------: | ------------------------: | ----------------------: |
| `fambo12_bulk`    |                    -9.37% |                    -1.28% |                  +3.41% |
| `fambo6_dispatch` |                    -9.73% |                    -5.22% |                  +0.35% |
| `fambo6_u1`       |                    -7.92% |                    -0.75% |                  +1.22% |
| `fambo8_bulk`     |                    -9.88% |                    -4.45% |                  -1.17% |
| `fambo_next6`     |                    -9.32% |                    -4.58% |                  -1.62% |
| `fambo_next7`     |                   -11.60% |                    -4.55% |                  -1.45% |

## M5 Pro / Clang 23.1.5 / opaque seed 5381

| Candidate         | Exact CPU vs inline Fambo | Short CPU vs inline Fambo | Web CPU vs inline Fambo |
| ----------------- | ------------------------: | ------------------------: | ----------------------: |
| `fambo12_bulk`    |                    -8.15% |                    -4.91% |                  -0.75% |
| `fambo6_dispatch` |                    -8.88% |                    -5.20% |                  -1.92% |
| `fambo6_u1`       |                    -7.28% |                    -3.43% |                  -0.69% |
| `fambo8_bulk`     |                    -7.72% |                    -5.06% |                  -1.63% |
| `fambo_next6`     |                    -8.34% |                    -4.79% |                  -2.31% |
| `fambo_next7`     |                    -9.40% |                    -4.96% |                  -2.16% |

## M5 Pro / Clang 23.1.5 / independent reversed registration

| Candidate         | Exact CPU vs inline Fambo | Short CPU vs inline Fambo | Web CPU vs inline Fambo |
| ----------------- | ------------------------: | ------------------------: | ----------------------: |
| `fambo12_bulk`    |                   -11.30% |                    -2.00% |                  +3.43% |
| `fambo6_dispatch` |                   -10.92% |                    -5.95% |                  -0.71% |
| `fambo6_u1`       |                    -9.16% |                    -0.88% |                  +0.73% |
| `fambo8_bulk`     |                   -11.10% |                    -5.13% |                  -1.49% |
| `fambo_next6`     |                   -11.43% |                    -5.22% |                  -1.85% |
| `fambo_next7`     |                   -13.10% |                    -5.22% |                  -2.09% |

## Zen5 / GCC 15.2 / constant seed 5381

| Candidate         | Exact CPU vs inline Fambo | Short CPU vs inline Fambo | Web CPU vs inline Fambo |
| ----------------- | ------------------------: | ------------------------: | ----------------------: |
| `fambo12_bulk`    |                    +8.10% |                    -4.93% |                  -0.64% |
| `fambo6_dispatch` |                    +0.01% |                    -2.11% |                  +0.99% |
| `fambo6_u1`       |                    -6.90% |                    -4.05% |                  -3.17% |
| `fambo8_bulk`     |                    +9.57% |                    -0.67% |                  +2.01% |
| `fambo_next6`     |                    +5.60% |                    -3.91% |                  -2.83% |
| `fambo_next7`     |                    +0.66% |                    -4.77% |                  -2.30% |

![relative measurements](candidates-linux-gcc-generic-relative.svg)

![medium measurements](candidates-linux-gcc-generic-medium.svg)

![bulk measurements](candidates-linux-gcc-generic-bulk.svg)

![web measurements](candidates-linux-gcc-generic-web.svg)

## Zen5 / GCC 15.2 / constant seed 0

| Candidate         | Exact CPU vs inline Fambo | Short CPU vs inline Fambo | Web CPU vs inline Fambo |
| ----------------- | ------------------------: | ------------------------: | ----------------------: |
| `fambo12_bulk`    |                    +5.18% |                    -3.57% |                  +2.92% |
| `fambo6_dispatch` |                    +0.05% |                    -2.70% |                  +0.67% |
| `fambo6_u1`       |                    -6.94% |                    -3.92% |                  -3.61% |
| `fambo8_bulk`     |                    +5.16% |                    -2.28% |                  +0.94% |
| `fambo_next6`     |                    +5.76% |                    -3.94% |                  -2.61% |
| `fambo_next7`     |                    +0.74% |                    -4.76% |                  -3.32% |

## Zen5 / GCC 15.2 / opaque seed 5381

| Candidate         | Exact CPU vs inline Fambo | Short CPU vs inline Fambo | Web CPU vs inline Fambo |
| ----------------- | ------------------------: | ------------------------: | ----------------------: |
| `fambo12_bulk`    |                    +6.07% |                    -3.55% |                  +1.28% |
| `fambo6_dispatch` |                    +1.70% |                    -5.00% |                  +1.61% |
| `fambo6_u1`       |                    -4.42% |                    -2.49% |                  -1.00% |
| `fambo8_bulk`     |                   +10.77% |                    +6.87% |                  +8.43% |
| `fambo_next6`     |                    -0.57% |                    -4.05% |                  -1.56% |
| `fambo_next7`     |                    +1.19% |                    -3.86% |                  -0.57% |

## Zen5 / GCC 15.2 / independent reversed registration

| Candidate         | Exact CPU vs inline Fambo | Short CPU vs inline Fambo | Web CPU vs inline Fambo |
| ----------------- | ------------------------: | ------------------------: | ----------------------: |
| `fambo12_bulk`    |                    +9.16% |                    -4.68% |                  -0.86% |
| `fambo6_dispatch` |                    +0.04% |                    -2.22% |                  +1.00% |
| `fambo6_u1`       |                    -6.90% |                    -4.21% |                  -3.43% |
| `fambo8_bulk`     |                    +9.90% |                    -0.59% |                  +1.94% |
| `fambo_next6`     |                    +6.17% |                    -3.79% |                  -2.54% |
| `fambo_next7`     |                    +0.77% |                    -4.74% |                  -3.26% |

## Zen5 / Clang 23.1.7 / constant seed 5381

| Candidate         | Exact CPU vs inline Fambo | Short CPU vs inline Fambo | Web CPU vs inline Fambo |
| ----------------- | ------------------------: | ------------------------: | ----------------------: |
| `fambo12_bulk`    |                    -2.31% |                    +0.65% |                  +7.42% |
| `fambo6_dispatch` |                    -2.92% |                    +1.06% |                  +3.82% |
| `fambo6_u1`       |                    -5.94% |                    +1.55% |                  +3.27% |
| `fambo8_bulk`     |                    +0.63% |                    +3.05% |                  +8.63% |
| `fambo_next6`     |                    -1.91% |                    +0.88% |                  +3.85% |
| `fambo_next7`     |                    -0.69% |                    +5.23% |                  +9.05% |

![relative measurements](candidates-linux-clang-generic-relative.svg)

![medium measurements](candidates-linux-clang-generic-medium.svg)

![bulk measurements](candidates-linux-clang-generic-bulk.svg)

![web measurements](candidates-linux-clang-generic-web.svg)

## Zen5 / Clang 23.1.7 / constant seed 0

| Candidate         | Exact CPU vs inline Fambo | Short CPU vs inline Fambo | Web CPU vs inline Fambo |
| ----------------- | ------------------------: | ------------------------: | ----------------------: |
| `fambo12_bulk`    |                    -2.27% |                    +1.01% |                  +7.51% |
| `fambo6_dispatch` |                    -2.39% |                    +0.45% |                  +3.43% |
| `fambo6_u1`       |                    -5.94% |                    +1.53% |                  +3.21% |
| `fambo8_bulk`     |                    +2.03% |                    +3.45% |                  +8.64% |
| `fambo_next6`     |                    -1.85% |                    +1.09% |                  +3.85% |
| `fambo_next7`     |                    -0.68% |                    +5.43% |                  +9.10% |

## Zen5 / Clang 23.1.7 / opaque seed 5381

| Candidate         | Exact CPU vs inline Fambo | Short CPU vs inline Fambo | Web CPU vs inline Fambo |
| ----------------- | ------------------------: | ------------------------: | ----------------------: |
| `fambo12_bulk`    |                    +1.35% |                    +2.17% |                  +8.47% |
| `fambo6_dispatch` |                    -5.92% |                    +0.46% |                  +4.20% |
| `fambo6_u1`       |                    -4.82% |                    +1.62% |                  +3.70% |
| `fambo8_bulk`     |                    -0.59% |                    +4.48% |                  +7.98% |
| `fambo_next6`     |                    -5.78% |                    +2.07% |                  +4.09% |
| `fambo_next7`     |                    -1.20% |                    +4.34% |                  +9.93% |

## Zen5 / Clang 23.1.7 / independent reversed registration

| Candidate         | Exact CPU vs inline Fambo | Short CPU vs inline Fambo | Web CPU vs inline Fambo |
| ----------------- | ------------------------: | ------------------------: | ----------------------: |
| `fambo12_bulk`    |                    -2.08% |                    +0.70% |                  +7.34% |
| `fambo6_dispatch` |                    -6.43% |                    -0.19% |                  +3.47% |
| `fambo6_u1`       |                    -5.91% |                    +1.27% |                  +3.37% |
| `fambo8_bulk`     |                    +1.82% |                    +3.80% |                  +9.11% |
| `fambo_next6`     |                    -1.93% |                    +1.27% |                  +4.29% |
| `fambo_next7`     |                    -0.63% |                    +5.49% |                 +10.36% |

## Reproduction

```sh
python3 mbo/hash/measurements/fambo_finalists_20261230/generate_report.py
python3 mbo/hash/measurements/fambo_search_20261230/generate_report.py
```

The first command rebuilds this study, charts, CSVs, and distilled profiles. The second incorporates
the profiles into the existing complete-registry viewer. Raw captures, exact commands, compiler and
binary hashes, immutable source snapshots, and qualification logs are retained alongside the reports.
The benchmark generator reuses the existing benchmark template and size/workload definitions.
Full 188-test qualification and performance campaigns are offline operations; standalone checks cover
twenty representative inputs and validates existing evidence and generated artifacts.
