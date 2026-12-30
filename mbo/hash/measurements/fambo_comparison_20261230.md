# Qualified Fambo candidate comparison

This comparison follows [Fambo/Tembo candidate analysis](fambo_search_20261230.md).
It compares qualified implementations in the same executables and workloads.

Negative percentages mean less CPU than the equally inlined rapidhash reference. A fixed algorithm is used across all lengths;
there is no per-length best-of selection. Size-range tables expose where a candidate loses.

Both original API entries and wrappers that force the unchanged reference kernels to inline are measured.
The primary baseline is `rapid_inline`. Input string metadata is escaped before timing for every algorithm.
These controls prevent outlining and input specialization from creating a false algorithm speedup.

## Primary aggregate

The lowest measured candidate aggregate is **`fambo_next6`** under the weighting below.

Each machine has equal weight. Zen5 combines GCC and Clang equally. Exact, Short, and Web CPU ratios
also have equal weight. This primary ranking uses generic fixed-seed builds; targeted and opaque-seed
profiles are reported independently. It does not claim a win at every length.
The small M5 margins are near ties; this aggregate is not a significance test or an application guarantee.

| Candidate           | M5 CPU vs inline rapid | Zen5 CPU vs inline rapid | Overall CPU vs inline rapid |
| ------------------- | ---------------------: | -----------------------: | --------------------------: |
| `fambo_next6`       |                 -0.75% |                   -4.58% |                      -2.68% |
| `fambo_next7`       |                 -0.78% |                   -3.20% |                      -2.00% |
| `fambo_next7_add`   |                 -0.32% |                   -2.61% |                      -1.47% |
| `fambo_next7_scale` |                 -0.13% |                   -2.09% |                      -1.12% |

## Median sensitivity

The same primary weighting applied to median CPU samples checks sensitivity to the fastest-three estimator.
Small M5 margins should be read alongside this table and the per-case variation in the CSV.

| Candidate           | M5 median CPU vs inline rapid | Zen5 median CPU vs inline rapid |
| ------------------- | ----------------------------: | ------------------------------: |
| `fambo_next6`       |                        -1.01% |                          -4.55% |
| `fambo_next7`       |                        -1.07% |                          -3.19% |
| `fambo_next7_add`   |                        -0.77% |                          -2.58% |
| `fambo_next7_scale` |                        -0.36% |                          -2.09% |

## M5 Pro / Clang 23.1.5 / generic

| Algorithm           | Exact CPU vs inline rapid | Short CPU vs inline rapid | Web CPU vs inline rapid |
| ------------------- | ------------------------: | ------------------------: | ----------------------: |
| `fambo`             |                   +52.88% |                   +45.56% |                 +32.45% |
| `fambo_inline`      |                   +10.27% |                    +2.10% |                  +1.81% |
| `fambo_next6`       |                    +1.15% |                    -3.38% |                  +0.03% |
| `fambo_next7`       |                    +0.82% |                    -3.36% |                  +0.26% |
| `fambo_next7_add`   |                    +1.42% |                    -3.43% |                  +1.12% |
| `fambo_next7_scale` |                    +1.57% |                    -3.32% |                  +1.45% |
| `rapid_inline`      |                    +0.00% |                    +0.00% |                  +0.00% |
| `rapidhash`         |                   +37.01% |                   +35.62% |                 +59.65% |
| `tembo4_inline`     |                    +7.41% |                    +2.62% |                  +1.70% |
| `tembo5_inline`     |                    +7.40% |                    +2.29% |                  +1.44% |
| `tembo7_inline`     |                    +4.91% |                    +2.53% |                  +1.87% |

| Key bytes | fambo_next6 | fambo_next7 | fambo_next7_add | fambo_next7_scale |
| --------- | ----------: | ----------: | --------------: | ----------------: |
| 1-16      |      -7.22% |      -7.30% |          -6.95% |            -7.08% |
| 17-32     |      +3.74% |      +3.29% |          +2.08% |            +1.82% |
| 33-64     |      +6.70% |      +9.00% |         +11.30% |           +15.15% |
| 65-128    |      +2.58% |      +4.88% |          +4.85% |            +5.32% |
| 129-256   |      +3.69% |      +3.95% |          +5.29% |            +3.82% |
| 257-512   |      +5.89% |      +3.04% |          +5.64% |            +3.91% |
| 513-1024  |      +2.83% |      -2.85% |          -1.44% |            -2.48% |
| 1025-4096 |      +0.62% |      -1.44% |          -1.09% |            -1.33% |

![Exact CPU time](fambo_search_20261230/comparison-macos-generic-cpu.svg)

![Relative CPU](fambo_search_20261230/comparison-macos-generic-relative.svg)

![Short mixed throughput](fambo_search_20261230/comparison-macos-generic-short.svg)

![Web mixed throughput](fambo_search_20261230/comparison-macos-generic-web.svg)

## M5 Pro / Clang 23.1.5 / apple-m5

| Algorithm           | Exact CPU vs inline rapid | Short CPU vs inline rapid | Web CPU vs inline rapid |
| ------------------- | ------------------------: | ------------------------: | ----------------------: |
| `fambo`             |                   +52.86% |                   +47.22% |                 +33.79% |
| `fambo_inline`      |                    +9.27% |                    +1.82% |                  +2.04% |
| `fambo_next6`       |                    +0.24% |                    -3.39% |                  -0.03% |
| `fambo_next7`       |                    -0.17% |                    -3.32% |                  +0.68% |
| `fambo_next7_add`   |                    +1.04% |                    -3.20% |                  +1.38% |
| `fambo_next7_scale` |                    +0.80% |                    -3.22% |                  +1.73% |
| `rapid_inline`      |                    +0.00% |                    +0.00% |                  +0.00% |
| `rapidhash`         |                   +36.34% |                   +37.14% |                 +33.15% |
| `tembo4_inline`     |                    +8.07% |                    +1.44% |                  +1.15% |
| `tembo5_inline`     |                    +6.83% |                    +2.58% |                  +1.83% |
| `tembo7_inline`     |                    +4.40% |                    +2.02% |                  +2.06% |

| Key bytes | fambo_next6 | fambo_next7 | fambo_next7_add | fambo_next7_scale |
| --------- | ----------: | ----------: | --------------: | ----------------: |
| 1-16      |      -7.32% |      -6.98% |          -6.81% |            -7.30% |
| 17-32     |      +2.04% |      +4.21% |          +4.58% |            +2.23% |
| 33-64     |      +4.26% |      +4.34% |          +8.83% |           +12.51% |
| 65-128    |      +1.82% |      +2.76% |          +4.51% |            +3.07% |
| 129-256   |      +5.64% |      +1.67% |          +3.94% |            +3.58% |
| 257-512   |      +1.27% |      +0.56% |          +1.31% |            +0.46% |
| 513-1024  |      +2.82% |      -2.05% |          -1.97% |            -1.76% |
| 1025-4096 |      +0.18% |      -1.73% |          -1.28% |            -1.12% |

## M5 Pro / Clang 23.1.5 / runtime seed

| Algorithm           | Exact CPU vs inline rapid | Short CPU vs inline rapid | Web CPU vs inline rapid |
| ------------------- | ------------------------: | ------------------------: | ----------------------: |
| `fambo`             |                   +32.78% |                   +37.58% |                 +28.82% |
| `fambo_inline`      |                    +8.53% |                    +1.03% |                  +0.77% |
| `fambo_next6`       |                    +2.11% |                    -5.09% |                  -2.75% |
| `fambo_next7`       |                    +0.42% |                    -5.33% |                  -2.81% |
| `fambo_next7_add`   |                    +1.36% |                    -5.19% |                  -2.29% |
| `fambo_next7_scale` |                    +2.15% |                    -5.20% |                  -2.12% |
| `rapid_inline`      |                    +0.00% |                    +0.00% |                  +0.00% |
| `rapidhash`         |                   +19.39% |                   +24.16% |                 +19.78% |
| `tembo4_inline`     |                    +6.90% |                    +0.11% |                  -0.91% |
| `tembo5_inline`     |                    +8.12% |                    +1.05% |                  +0.47% |
| `tembo7_inline`     |                    +3.43% |                    +2.21% |                  +3.00% |

| Key bytes | fambo_next6 | fambo_next7 | fambo_next7_add | fambo_next7_scale |
| --------- | ----------: | ----------: | --------------: | ----------------: |
| 1-16      |      -4.64% |      -5.27% |          -4.61% |            -4.28% |
| 17-32     |      +9.03% |      +5.35% |          +9.52% |            +8.98% |
| 33-64     |      +7.65% |      +7.56% |          +7.74% |           +12.92% |
| 65-128    |      +0.21% |      +0.04% |          +0.80% |            +1.60% |
| 129-256   |      +1.20% |      +0.31% |          +0.84% |            +0.94% |
| 257-512   |      +2.50% |      +0.35% |          +0.32% |            +0.29% |
| 513-1024  |      +3.56% |      -1.47% |          -1.64% |            -1.65% |
| 1025-4096 |      +1.49% |      -1.34% |          -1.23% |            -1.20% |

## Zen5 / GCC 15.2 / generic

| Algorithm           | Exact CPU vs inline rapid | Short CPU vs inline rapid | Web CPU vs inline rapid |
| ------------------- | ------------------------: | ------------------------: | ----------------------: |
| `fambo`             |                   +49.74% |                   +65.91% |                 +35.48% |
| `fambo_inline`      |                    -5.59% |                    -3.59% |                  -0.07% |
| `fambo_next6`       |                    +2.12% |                    -8.66% |                  -4.43% |
| `fambo_next7`       |                    -4.60% |                    -8.18% |                  -3.45% |
| `fambo_next7_add`   |                    -3.79% |                    -8.34% |                  -2.62% |
| `fambo_next7_scale` |                    -2.75% |                    -8.11% |                  -2.58% |
| `rapid_inline`      |                    +0.00% |                    +0.00% |                  +0.00% |
| `rapidhash`         |                   +34.97% |                   +51.71% |                 +30.91% |
| `tembo4_inline`     |                    -5.35% |                    -3.52% |                  -1.21% |
| `tembo5_inline`     |                    -9.12% |                    -8.09% |                  -6.90% |
| `tembo7_inline`     |                    -5.27% |                    +0.06% |                  +2.21% |

| Key bytes | fambo_next6 | fambo_next7 | fambo_next7_add | fambo_next7_scale |
| --------- | ----------: | ----------: | --------------: | ----------------: |
| 1-16      |      -1.84% |      -7.79% |          -6.78% |            -3.04% |
| 17-32     |     +15.82% |     -17.90% |         -17.91% |           -17.88% |
| 33-64     |      +5.53% |      -3.69% |          +0.27% |            +1.83% |
| 65-128    |      +0.78% |      -0.39% |          -0.19% |            -0.12% |
| 129-256   |      +0.56% |      +1.71% |          +1.90% |            +1.70% |
| 257-512   |      -0.57% |      +1.43% |          +1.36% |            +1.50% |
| 513-1024  |      +3.44% |      +3.20% |          +3.25% |            +3.26% |
| 1025-4096 |      -7.16% |      +2.11% |          +2.11% |            +2.01% |

![Exact CPU time](fambo_search_20261230/comparison-linux-gcc-generic-cpu.svg)

![Relative CPU](fambo_search_20261230/comparison-linux-gcc-generic-relative.svg)

![Short mixed throughput](fambo_search_20261230/comparison-linux-gcc-generic-short.svg)

![Web mixed throughput](fambo_search_20261230/comparison-linux-gcc-generic-web.svg)

## Zen5 / GCC 15.2 / znver5

| Algorithm           | Exact CPU vs inline rapid | Short CPU vs inline rapid | Web CPU vs inline rapid |
| ------------------- | ------------------------: | ------------------------: | ----------------------: |
| `fambo`             |                   +34.80% |                   +42.53% |                 +23.22% |
| `fambo_inline`      |                    -8.21% |                   -19.71% |                 -12.58% |
| `fambo_next6`       |                    -3.85% |                    -9.82% |                  -3.84% |
| `fambo_next7`       |                    -5.24% |                   -10.82% |                  -2.77% |
| `fambo_next7_add`   |                    -1.95% |                   -10.77% |                  -1.46% |
| `fambo_next7_scale` |                    -1.99% |                   -10.65% |                  -1.56% |
| `rapid_inline`      |                    +0.00% |                    +0.00% |                  +0.00% |
| `rapidhash`         |                   +33.89% |                   +45.08% |                 +23.02% |
| `tembo4_inline`     |                    -9.09% |                   -18.68% |                 -11.93% |
| `tembo5_inline`     |                   -10.24% |                    -8.43% |                 -10.46% |
| `tembo7_inline`     |                    -8.08% |                   -17.42% |                 -12.83% |

| Key bytes | fambo_next6 | fambo_next7 | fambo_next7_add | fambo_next7_scale |
| --------- | ----------: | ----------: | --------------: | ----------------: |
| 1-16      |     -11.09% |     -18.08% |          -6.30% |            -6.48% |
| 17-32     |      -2.76% |      -2.68% |          -2.64% |            -2.82% |
| 33-64     |      -1.41% |      -1.26% |          +1.88% |            +1.75% |
| 65-128    |      -0.15% |      +0.55% |          +0.79% |            +0.88% |
| 129-256   |      -0.81% |      -1.37% |          -1.15% |            -1.14% |
| 257-512   |      +0.37% |      -1.72% |          -1.77% |            -1.68% |
| 513-1024  |      +1.83% |      -1.03% |          -1.06% |            -1.08% |
| 1025-4096 |      -6.17% |      -1.56% |          -1.67% |            -1.49% |

## Zen5 / GCC 15.2 / runtime seed

| Algorithm           | Exact CPU vs inline rapid | Short CPU vs inline rapid | Web CPU vs inline rapid |
| ------------------- | ------------------------: | ------------------------: | ----------------------: |
| `fambo`             |                   +31.19% |                   +54.36% |                 +25.45% |
| `fambo_inline`      |                    -6.10% |                    -6.28% |                  -2.53% |
| `fambo_next6`       |                    -4.84% |                   -10.15% |                  -4.01% |
| `fambo_next7`       |                    -2.54% |                    -9.62% |                  -2.91% |
| `fambo_next7_add`   |                    -3.93% |                   -10.17% |                  -3.06% |
| `fambo_next7_scale` |                    -3.75% |                    -9.64% |                  -3.06% |
| `rapid_inline`      |                    +0.00% |                    +0.00% |                  +0.00% |
| `rapidhash`         |                   +17.63% |                   +30.50% |                 +17.37% |
| `tembo4_inline`     |                    -7.53% |                    -6.38% |                  -3.86% |
| `tembo5_inline`     |                    -6.81% |                    -9.66% |                  -8.18% |
| `tembo7_inline`     |                    -8.64% |                    -4.08% |                  -2.25% |

| Key bytes | fambo_next6 | fambo_next7 | fambo_next7_add | fambo_next7_scale |
| --------- | ----------: | ----------: | --------------: | ----------------: |
| 1-16      |     -16.21% |     -16.23% |         -16.54% |           -16.35% |
| 17-32     |      -2.16% |      +6.59% |          -0.72% |            -0.79% |
| 33-64     |      +0.32% |      -0.04% |          -1.73% |            -0.54% |
| 65-128    |      -1.55% |      -1.11% |          -1.16% |            -1.23% |
| 129-256   |      -0.85% |      +0.79% |          +0.72% |            +0.82% |
| 257-512   |      -0.56% |      +0.44% |          +0.49% |            +0.39% |
| 513-1024  |      +3.74% |      +2.74% |          +2.70% |            +2.58% |
| 1025-4096 |      -5.95% |      +1.32% |          +1.40% |            +1.33% |

## Zen5 / Clang 23.1.7 / generic

| Algorithm           | Exact CPU vs inline rapid | Short CPU vs inline rapid | Web CPU vs inline rapid |
| ------------------- | ------------------------: | ------------------------: | ----------------------: |
| `fambo`             |                   +35.62% |                   +33.87% |                 +17.05% |
| `fambo_inline`      |                    +5.46% |                    -8.78% |                  -7.07% |
| `fambo_next6`       |                    -1.85% |                    -9.18% |                  -5.00% |
| `fambo_next7`       |                    +3.05% |                    -5.41% |                  -0.23% |
| `fambo_next7_add`   |                    +4.84% |                    -5.32% |                  +0.10% |
| `fambo_next7_scale` |                    +6.62% |                    -5.36% |                  +0.26% |
| `rapid_inline`      |                    +0.00% |                    +0.00% |                  +0.00% |
| `rapidhash`         |                   +34.48% |                   +38.59% |                 +21.88% |
| `tembo4_inline`     |                    -1.20% |                    -9.91% |                  -9.74% |
| `tembo5_inline`     |                    +2.01% |                    -8.89% |                  -6.29% |
| `tembo7_inline`     |                    -1.39% |                    -7.14% |                  -3.33% |

| Key bytes | fambo_next6 | fambo_next7 | fambo_next7_add | fambo_next7_scale |
| --------- | ----------: | ----------: | --------------: | ----------------: |
| 1-16      |      -3.32% |      +6.12% |         +14.08% |           +21.29% |
| 17-32     |      -1.58% |      +1.25% |          +1.65% |            +3.42% |
| 33-64     |      +0.75% |      +3.89% |          +5.20% |            +6.08% |
| 65-128    |      -0.53% |      +5.06% |          +4.91% |            +4.08% |
| 129-256   |      -2.79% |      +1.99% |          +2.26% |            +1.84% |
| 257-512   |      -2.88% |      +0.97% |          +0.90% |            +0.90% |
| 513-1024  |      +3.38% |      +0.51% |          -0.13% |            +0.57% |
| 1025-4096 |      -5.91% |      +0.20% |          -0.15% |            +0.21% |

![Exact CPU time](fambo_search_20261230/comparison-linux-clang-generic-cpu.svg)

![Relative CPU](fambo_search_20261230/comparison-linux-clang-generic-relative.svg)

![Short mixed throughput](fambo_search_20261230/comparison-linux-clang-generic-short.svg)

![Web mixed throughput](fambo_search_20261230/comparison-linux-clang-generic-web.svg)

## Zen5 / Clang 23.1.7 / znver5

| Algorithm           | Exact CPU vs inline rapid | Short CPU vs inline rapid | Web CPU vs inline rapid |
| ------------------- | ------------------------: | ------------------------: | ----------------------: |
| `fambo`             |                   +14.65% |                   +41.41% |                 +20.63% |
| `fambo_inline`      |                   -14.87% |                    -2.37% |                  -4.29% |
| `fambo_next6`       |                   -15.84% |                    -1.41% |                  -2.67% |
| `fambo_next7`       |                   -16.24% |                    -1.65% |                  -1.11% |
| `fambo_next7_add`   |                   -16.12% |                    -1.35% |                  -0.91% |
| `fambo_next7_scale` |                   -16.10% |                    -1.27% |                  -0.81% |
| `rapid_inline`      |                    +0.00% |                    +0.00% |                  +0.00% |
| `rapidhash`         |                   +19.71% |                   +54.91% |                 +29.75% |
| `tembo4_inline`     |                   +19.69% |                    -2.76% |                 +16.01% |
| `tembo5_inline`     |                    +9.93% |                    -0.38% |                  +9.06% |
| `tembo7_inline`     |                    +3.66% |                    -1.53% |                  +3.43% |

| Key bytes | fambo_next6 | fambo_next7 | fambo_next7_add | fambo_next7_scale |
| --------- | ----------: | ----------: | --------------: | ----------------: |
| 1-16      |      -4.71% |     -15.33% |         -15.20% |           -15.40% |
| 17-32     |      +0.71% |      +2.02% |          +1.98% |            +1.92% |
| 33-64     |      -2.30% |      +2.93% |          +3.91% |            +3.98% |
| 65-128    |      -1.42% |      +1.11% |          +1.16% |            +1.61% |
| 129-256   |     -14.89% |     -12.76% |         -12.90% |           -12.81% |
| 257-512   |     -28.34% |     -25.79% |         -25.78% |           -25.86% |
| 513-1024  |     -33.54% |     -36.20% |         -36.30% |           -36.21% |
| 1025-4096 |     -52.24% |     -49.40% |         -49.40% |           -49.39% |

## Zen5 / Clang 23.1.7 / runtime seed

| Algorithm           | Exact CPU vs inline rapid | Short CPU vs inline rapid | Web CPU vs inline rapid |
| ------------------- | ------------------------: | ------------------------: | ----------------------: |
| `fambo`             |                   +17.53% |                   +11.12% |                  +5.37% |
| `fambo_inline`      |                    +0.61% |                    -6.53% |                  -7.21% |
| `fambo_next6`       |                    -2.34% |                    -5.71% |                  -3.43% |
| `fambo_next7`       |                    +3.03% |                    -2.31% |                  +1.43% |
| `fambo_next7_add`   |                    +3.48% |                    -2.40% |                  +1.35% |
| `fambo_next7_scale` |                    +3.48% |                    -2.11% |                  +1.52% |
| `rapid_inline`      |                    +0.00% |                    +0.00% |                  +0.00% |
| `rapidhash`         |                   +15.30% |                   +19.53% |                 +11.12% |
| `tembo4_inline`     |                    -1.60% |                    +0.56% |                  -7.19% |
| `tembo5_inline`     |                    -0.12% |                    -6.93% |                  -6.53% |
| `tembo7_inline`     |                    -0.92% |                    -5.62% |                  -4.20% |

| Key bytes | fambo_next6 | fambo_next7 | fambo_next7_add | fambo_next7_scale |
| --------- | ----------: | ----------: | --------------: | ----------------: |
| 1-16      |      -5.78% |      +0.76% |          +3.55% |            +3.57% |
| 17-32     |      -0.18% |      +5.36% |          +5.88% |            +5.60% |
| 33-64     |      +0.14% |      +8.72% |          +6.40% |            +7.03% |
| 65-128    |      +0.66% |      +5.78% |          +6.16% |            +6.05% |
| 129-256   |      -3.68% |      +1.69% |          +1.65% |            +1.60% |
| 257-512   |      -3.56% |      +0.73% |          +0.78% |            +0.66% |
| 513-1024  |      +2.29% |      -0.64% |          -0.63% |            -0.76% |
| 1025-4096 |      -6.28% |      -0.68% |          -0.59% |            -0.67% |

## Implementation breakdown

The implementation comparison is documented in [COMPARISON.md](fambo_search_20261230/COMPARISON.md).

[Interactive comparison](fambo_search_20261230/visualizer.html). Full commands and raw measurements are
retained with the [candidate analysis](fambo_search_20261230.md#reproduction).
