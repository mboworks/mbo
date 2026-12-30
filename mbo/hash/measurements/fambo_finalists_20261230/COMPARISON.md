# Fambo finalist comparison

This comparison follows the independent [candidate study](README.md).

## Primary aggregate

Negative percentages use less CPU than equally inlined rapidhash. Each machine has equal weight;
Zen5 GCC and Clang have equal weight, as do Exact, Short, and Web within each profile.
This aggregate is a decision aid, not a significance test or a guarantee at every length.

| Candidate         | M5 CPU | Zen5 CPU | Overall CPU |
| ----------------- | -----: | -------: | ----------: |
| `fambo12_bulk`    | +2.97% |   -2.69% |      +0.10% |
| `fambo6_dispatch` | +0.35% |   -3.80% |      -1.74% |
| `fambo6_u1`       | +3.44% |   -6.42% |      -1.61% |
| `fambo8_bulk`     | -0.19% |   -0.26% |      -0.22% |
| `fambo_next6`     | -0.33% |   -3.70% |      -2.03% |
| `fambo_next7`     | -1.07% |   -2.86% |      -1.97% |

## Repeat and estimator sensitivity

| Candidate         | M5 repeat | Zen5 repeat | M5 median | Zen5 median |
| ----------------- | --------: | ----------: | --------: | ----------: |
| `fambo12_bulk`    |    +0.34% |      -2.23% |    +3.12% |      -2.92% |
| `fambo6_dispatch` |    -2.22% |      -4.39% |    +0.51% |      -3.97% |
| `fambo6_u1`       |    +0.64% |      -6.26% |    +3.58% |      -6.47% |
| `fambo8_bulk`     |    -2.26% |      +0.45% |    -0.02% |      -0.45% |
| `fambo_next6`     |    -2.53% |      -3.16% |    -0.38% |      -4.46% |
| `fambo_next7`     |    -3.22% |      -2.49% |    -1.01% |      -3.54% |

The independent run reverses benchmark registration order in a separate executable. Differences can
include code layout and scheduling as well as timing variation. Common short-input arithmetic does
not imply identical generated code; read narrow margins alongside this sensitivity table.

## Structural comparison

The earlier [comparison breakdown](../fambo_search_20261230/COMPARISON.md) describes seed preparation,
short-byte packing, remainder dependencies and final products in the existing reference and MBO code.
This study changes the MBO lane count or backend layout and keeps reference calls unchanged.

Candidate code and constants retain the project Apache-2.0 license. The existing MIT reference
retains its attribution in the root [NOTICE](../../../../NOTICE). Viewer license and notice filters
continue to distinguish the two. All additional candidates are one-shot, 64-bit, constexpr-compatible
seeded algorithms; their streaming and Starlark capabilities remain false.

| Component         |                                          Fambo finalists |                      Existing rapidhash reference |
| ----------------- | -------------------------------------------------------: | ------------------------------------------------: |
| Bulk recurrence   |        one folded widening product per 16 bytes per lane | one folded widening product per 16 bytes per lane |
| Bulk lanes        |                              six, seven, eight or twelve |                                             seven |
| Bulk reduction    |                                                      XOR |                                               XOR |
| Constants         | documented MBO table; additional twelve-lane state salts |                      existing reference constants |
| Loop layout       |  one, two or four windows; dispatch alternative uses two |                          existing two-window loop |
| Medium dependency |             parallel prefix products, then consolidation |                   existing serial remainder chain |
| Output identity   |            fixed per algorithm across compilers and CPUs |                        unchanged reference output |

A wider lane count changes recurrence depth, remainder length and live state. It does not reduce
the asymptotic one-product-per-16-byte work. Loop unrolling and dispatch can change scheduling,
code size and register allocation without changing those products or the resulting hash values.
No hardware-counter experiment attributes an exact runtime fraction to those mechanisms here.
The medium dispatch variant also uses two-window unrolling; the screen retains the corresponding
unroll-only controls. Its results should not be read as an isolated branch-cost measurement.

## Facade inlining

`fambo_api` is the production Algorithm facade after adding the force-inline annotation. The
`fambo_facade_control` reproduces its previous unannotated entry, calling the unchanged kernel.
`fambo_inline` forces the kernel directly inline. All three retain exactly the same hash values.

| Profile                                    | API vs old facade | API vs direct inline | Old facade vs direct inline |
| ------------------------------------------ | ----------------: | -------------------: | --------------------------: |
| M5 Pro / Clang 23.1.5 / constant seed 5381 |           -26.03% |               +0.48% |                     +35.85% |
| Zen5 / GCC 15.2 / constant seed 5381       |           -30.03% |               +0.92% |                     +44.23% |
| Zen5 / Clang 23.1.7 / constant seed 5381   |           -25.80% |               +1.95% |                     +37.39% |

The [M5](codegen/macos-generic.json), [Zen5 GCC](codegen/linux-gcc-generic.json), and
[Zen5 Clang](codegen/linux-clang-generic.json) records bind disassembly to each timed binary hash.
They retain exact benchmark-entry assembly and count calls to hash kernels. The annotated API and
direct controls have no kernel calls. M5 still outlines the old facade. Different layouts of fully
inlined code can still differ; zero calls does not imply identical instruction sequences.

## M5 Pro / Clang 23.1.5 / constant seed 5381

| Algorithm              | Exact CPU | Short CPU | Web CPU |
| ---------------------- | --------: | --------: | ------: |
| `fambo12_bulk`         |    +2.59% |    +0.81% |  +5.57% |
| `fambo6_dispatch`      |    +2.63% |    -4.32% |  +2.91% |
| `fambo6_u1`            |    +3.90% |    +2.81% |  +3.62% |
| `fambo8_bulk`          |    +1.86% |    -3.39% |  +1.05% |
| `fambo_api`            |   +13.42% |    +2.15% |  +3.21% |
| `fambo_facade_control` |   +51.16% |   +42.49% | +37.19% |
| `fambo_inline`         |   +14.30% |    +1.32% |  +1.77% |
| `fambo_next6`          |    +2.04% |    -3.65% |  +0.71% |
| `fambo_next7`          |    -0.10% |    -3.64% |  +0.59% |
| `rapid_inline`         |    +0.00% |    +0.00% |  +0.00% |
| `tembo4_inline`        |   +11.21% |    +1.48% |  +1.05% |
| `tembo5_inline`        |    +8.44% |    +2.22% |  +2.01% |

| Key bytes    | fambo_next6 | fambo_next7 | fambo6_u1 | fambo6_dispatch | fambo8_bulk | fambo12_bulk |
| ------------ | ----------: | ----------: | --------: | --------------: | ----------: | -----------: |
| 1–16         |      -7.44% |      -7.15% |    -1.30% |          -5.55% |      -7.08% |       -7.01% |
| 17–32        |      +3.88% |      +2.14% |    +4.03% |          -0.78% |      +2.35% |       +0.53% |
| 33–64        |      +7.33% |      +6.81% |    +8.51% |          +2.24% |      +6.91% |      +15.98% |
| 65–512       |      +3.76% |      +2.86% |    +2.36% |          +8.06% |      +9.54% |      +15.45% |
| 513–4096     |      +1.78% |      -1.69% |    +4.55% |          +3.41% |      +2.79% |       -2.13% |
| 8192–1048576 |      +8.17% |      -1.51% |   +10.60% |          +9.38% |      -5.76% |       -9.89% |

[Precise CSV](macos-generic.csv).

![relative measurements](comparison-macos-generic-relative.svg)

![medium measurements](comparison-macos-generic-medium.svg)

![bulk measurements](comparison-macos-generic-bulk.svg)

![web measurements](comparison-macos-generic-web.svg)

## M5 Pro / Clang 23.1.5 / constant seed 0

| Algorithm              | Exact CPU | Short CPU | Web CPU |
| ---------------------- | --------: | --------: | ------: |
| `fambo12_bulk`         |    +0.98% |    +0.05% |  +4.76% |
| `fambo6_dispatch`      |    +0.59% |    -3.95% |  +1.65% |
| `fambo6_u1`            |    +2.60% |    +0.59% |  +2.54% |
| `fambo8_bulk`          |    +0.42% |    -3.17% |  +0.11% |
| `fambo_api`            |   +12.11% |    +2.13% |  +1.88% |
| `fambo_facade_control` |   +49.46% |   +40.66% | +29.09% |
| `fambo_inline`         |   +11.42% |    +1.34% |  +1.30% |
| `fambo_next6`          |    +1.04% |    -3.30% |  -0.34% |
| `fambo_next7`          |    -1.50% |    -3.27% |  -0.17% |
| `rapid_inline`         |    +0.00% |    +0.00% |  +0.00% |
| `tembo4_inline`        |   +11.12% |    +2.13% |  +0.36% |
| `tembo5_inline`        |    +7.42% |    +2.35% |  +1.06% |

| Key bytes    | fambo_next6 | fambo_next7 | fambo6_u1 | fambo6_dispatch | fambo8_bulk | fambo12_bulk |
| ------------ | ----------: | ----------: | --------: | --------------: | ----------: | -----------: |
| 1–16         |      -6.94% |      -7.67% |    -0.65% |          -7.11% |      -7.13% |       -7.05% |
| 17–32        |      +1.72% |      -2.03% |    -0.07% |          -3.11% |      -1.67% |       -1.75% |
| 33–64        |      +2.51% |      +2.18% |    +3.20% |          -2.67% |      +2.35% |      +12.53% |
| 65–512       |      +2.61% |      +2.10% |    +1.50% |          +5.36% |      +7.91% |      +11.39% |
| 513–4096     |      +1.96% |      -1.67% |    +4.39% |          +2.83% |      +3.04% |       -2.14% |
| 8192–1048576 |      +8.38% |      -1.39% |   +11.08% |          +9.28% |      -5.63% |       -9.73% |

[Precise CSV](macos-zero.csv).

## M5 Pro / Clang 23.1.5 / opaque seed 5381

| Algorithm              | Exact CPU | Short CPU | Web CPU |
| ---------------------- | --------: | --------: | ------: |
| `fambo12_bulk`         |    +2.52% |    -4.29% |  -0.28% |
| `fambo6_dispatch`      |    +1.71% |    -4.58% |  -1.46% |
| `fambo6_u1`            |    +3.49% |    -2.79% |  -0.22% |
| `fambo8_bulk`          |    +3.00% |    -4.44% |  -1.17% |
| `fambo_api`            |   +11.57% |    +2.46% |  +2.91% |
| `fambo_facade_control` |   +34.72% |   +26.88% | +18.78% |
| `fambo_inline`         |   +11.62% |    +0.66% |  +0.47% |
| `fambo_next6`          |    +2.31% |    -4.17% |  -1.85% |
| `fambo_next7`          |    +1.13% |    -4.34% |  -1.70% |
| `rapid_inline`         |    +0.00% |    +0.00% |  +0.00% |
| `tembo4_inline`        |   +10.82% |    +1.02% |  +0.64% |
| `tembo5_inline`        |    +7.78% |    +0.92% |  +0.90% |

| Key bytes    | fambo_next6 | fambo_next7 | fambo6_u1 | fambo6_dispatch | fambo8_bulk | fambo12_bulk |
| ------------ | ----------: | ----------: | --------: | --------------: | ----------: | -----------: |
| 1–16         |      -5.36% |      -4.76% |    -2.97% |          -5.27% |      -4.44% |       -4.59% |
| 17–32        |      +5.78% |      +8.39% |    +5.99% |          +3.37% |     +10.96% |       +9.64% |
| 33–64        |      +8.61% |      +8.71% |    +7.81% |          +1.75% |      +8.09% |       +8.00% |
| 65–512       |      +1.22% |      +1.19% |    +0.79% |          +2.07% |      +6.92% |      +11.76% |
| 513–4096     |      +1.94% |      -1.25% |    +5.14% |          +3.26% |      +2.28% |       -2.38% |
| 8192–1048576 |      +8.33% |      -1.44% |   +11.03% |          +9.18% |      -5.78% |      -10.07% |

[Precise CSV](macos-runtime.csv).

## M5 Pro / Clang 23.1.5 / independent reversed registration

| Algorithm              | Exact CPU | Short CPU | Web CPU |
| ---------------------- | --------: | --------: | ------: |
| `fambo12_bulk`         |    +0.82% |    -2.09% |  +2.35% |
| `fambo6_dispatch`      |    +1.25% |    -6.04% |  -1.74% |
| `fambo6_u1`            |    +3.26% |    -0.97% |  -0.32% |
| `fambo8_bulk`          |    +1.05% |    -5.21% |  -2.51% |
| `fambo_api`            |   +13.75% |    -0.05% |  -1.31% |
| `fambo_facade_control` |   +49.43% |   +40.09% | +29.28% |
| `fambo_inline`         |   +13.67% |    -0.09% |  -1.04% |
| `fambo_next6`          |    +0.67% |    -5.30% |  -2.87% |
| `fambo_next7`          |    -1.22% |    -5.30% |  -3.11% |
| `rapid_inline`         |    +0.00% |    +0.00% |  +0.00% |
| `tembo4_inline`        |   +10.96% |    -0.01% |  -2.25% |
| `tembo5_inline`        |   +13.19% |    -0.10% |  -1.99% |

| Key bytes    | fambo_next6 | fambo_next7 | fambo6_u1 | fambo6_dispatch | fambo8_bulk | fambo12_bulk |
| ------------ | ----------: | ----------: | --------: | --------------: | ----------: | -----------: |
| 1–16         |      -5.81% |      -7.23% |    -0.87% |          -7.03% |      -7.16% |       -7.28% |
| 17–32        |      -0.16% |      -0.35% |    +1.64% |          -0.53% |      +1.61% |       -0.90% |
| 33–64        |      +2.41% |      +2.74% |    +4.99% |          -1.72% |      +3.08% |      +12.27% |
| 65–512       |      +1.78% |      +1.82% |    +2.16% |          +6.16% |      +8.52% |      +11.44% |
| 513–4096     |      +1.26% |      -1.88% |    +4.48% |          +2.61% |      +2.74% |       -3.42% |
| 8192–1048576 |      +8.39% |      -1.45% |   +11.60% |          +9.34% |      -5.63% |       -9.55% |

[Precise CSV](macos-reverse.csv).

## Zen5 / GCC 15.2 / constant seed 5381

| Algorithm              | Exact CPU | Short CPU | Web CPU |
| ---------------------- | --------: | --------: | ------: |
| `fambo12_bulk`         |    +3.63% |    -8.97% |  -1.52% |
| `fambo6_dispatch`      |    -4.13% |    -6.27% |  +0.09% |
| `fambo6_u1`            |   -10.75% |    -8.14% |  -4.03% |
| `fambo8_bulk`          |    +5.04% |    -4.89% |  +1.11% |
| `fambo_api`            |    -2.75% |    -3.19% |  -0.68% |
| `fambo_facade_control` |   +36.85% |   +51.52% | +31.63% |
| `fambo_inline`         |    -4.14% |    -4.26% |  -0.89% |
| `fambo_next6`          |    +1.22% |    -8.00% |  -3.70% |
| `fambo_next7`          |    -3.51% |    -8.83% |  -3.17% |
| `rapid_inline`         |    +0.00% |    +0.00% |  +0.00% |
| `tembo4_inline`        |    -3.77% |    -4.14% |  -1.68% |
| `tembo5_inline`        |    -8.56% |    -8.36% |  -7.33% |

| Key bytes    | fambo_next6 | fambo_next7 | fambo6_u1 | fambo6_dispatch | fambo8_bulk | fambo12_bulk |
| ------------ | ----------: | ----------: | --------: | --------------: | ----------: | -----------: |
| 1–16         |      -1.12% |      -7.81% |   -14.53% |         -13.95% |      +8.69% |       +4.44% |
| 17–32        |     +16.06% |     -17.94% |   -17.64% |         -20.76% |      -7.25% |      -17.57% |
| 33–64        |      +5.82% |      -3.97% |    -5.49% |          +2.48% |      +5.58% |       -4.07% |
| 65–512       |      +0.08% |      +1.48% |    -7.83% |          +6.17% |      +5.20% |      +10.39% |
| 513–4096     |      -3.31% |      +3.92% |    -8.78% |          +0.35% |     +11.92% |      +14.02% |
| 8192–1048576 |      -6.54% |      +1.85% |   -10.43% |          +0.64% |      +3.28% |      +10.22% |

[Precise CSV](linux-gcc-generic.csv).

![relative measurements](comparison-linux-gcc-generic-relative.svg)

![medium measurements](comparison-linux-gcc-generic-medium.svg)

![bulk measurements](comparison-linux-gcc-generic-bulk.svg)

![web measurements](comparison-linux-gcc-generic-web.svg)

## Zen5 / GCC 15.2 / constant seed 0

| Algorithm              | Exact CPU | Short CPU | Web CPU |
| ---------------------- | --------: | --------: | ------: |
| `fambo12_bulk`         |    +0.61% |    -7.12% |  +3.18% |
| `fambo6_dispatch`      |    -4.29% |    -6.29% |  +0.92% |
| `fambo6_u1`            |   -10.98% |    -7.46% |  -3.36% |
| `fambo8_bulk`          |    +0.59% |    -5.88% |  +1.20% |
| `fambo_api`            |    -2.84% |    -3.73% |  +0.24% |
| `fambo_facade_control` |   +36.42% |   +63.06% | +35.98% |
| `fambo_inline`         |    -4.34% |    -3.69% |  +0.25% |
| `fambo_next6`          |    +1.16% |    -7.48% |  -2.36% |
| `fambo_next7`          |    -3.63% |    -8.27% |  -3.08% |
| `rapid_inline`         |    +0.00% |    +0.00% |  +0.00% |
| `tembo4_inline`        |    -3.74% |    -3.44% |  -1.09% |
| `tembo5_inline`        |    -8.88% |    -7.89% |  -6.35% |

| Key bytes    | fambo_next6 | fambo_next7 | fambo6_u1 | fambo6_dispatch | fambo8_bulk | fambo12_bulk |
| ------------ | ----------: | ----------: | --------: | --------------: | ----------: | -----------: |
| 1–16         |      -1.05% |      -7.73% |   -14.17% |         -13.91% |      -7.82% |       -8.58% |
| 17–32        |     +15.82% |     -18.35% |   -18.73% |         -21.09% |     -11.57% |      -18.15% |
| 33–64        |      +5.38% |      -4.35% |    -5.65% |          +0.98% |      +2.25% |       -4.37% |
| 65–512       |      +0.20% |      +2.04% |    -7.94% |          +6.46% |      +3.66% |       +9.91% |
| 513–4096     |      -3.30% |      +3.23% |    -9.30% |          +0.55% |     +12.84% |      +14.08% |
| 8192–1048576 |      -6.74% |      +1.40% |   -10.39% |          +0.27% |      +4.82% |       +8.97% |

[Precise CSV](linux-gcc-zero.csv).

## Zen5 / GCC 15.2 / opaque seed 5381

| Algorithm              | Exact CPU | Short CPU | Web CPU |
| ---------------------- | --------: | --------: | ------: |
| `fambo12_bulk`         |    +1.23% |    -9.62% |  -1.16% |
| `fambo6_dispatch`      |    -2.94% |   -10.98% |  -0.83% |
| `fambo6_u1`            |    -8.78% |    -8.62% |  -3.38% |
| `fambo8_bulk`          |    +5.72% |    +0.15% |  +5.82% |
| `fambo_api`            |    -4.68% |    -6.55% |  -2.66% |
| `fambo_facade_control` |   +21.17% |   +30.45% | +19.18% |
| `fambo_inline`         |    -4.56% |    -6.29% |  -2.40% |
| `fambo_next6`          |    -5.10% |   -10.09% |  -3.93% |
| `fambo_next7`          |    -3.43% |    -9.91% |  -2.96% |
| `rapid_inline`         |    +0.00% |    +0.00% |  +0.00% |
| `tembo4_inline`        |    -5.78% |    -6.40% |  -4.03% |
| `tembo5_inline`        |    -7.06% |    -9.22% |  -7.90% |

| Key bytes    | fambo_next6 | fambo_next7 | fambo6_u1 | fambo6_dispatch | fambo8_bulk | fambo12_bulk |
| ------------ | ----------: | ----------: | --------: | --------------: | ----------: | -----------: |
| 1–16         |     -16.39% |     -16.30% |   -10.89% |         -16.52% |      -2.20% |      -16.46% |
| 17–32        |      -2.17% |      -3.53% |    -7.32% |          -8.35% |      +9.12% |       -7.34% |
| 33–64        |      +0.27% |      +0.18% |    -3.45% |          +2.67% |     +10.42% |       -3.31% |
| 65–512       |      -1.58% |      -0.86% |    -9.17% |          +5.72% |      +5.53% |      +10.14% |
| 513–4096     |      -2.41% |      +2.68% |    -9.55% |          +0.34% |     +10.83% |      +17.25% |
| 8192–1048576 |      -5.63% |      +1.70% |   -10.56% |          -0.39% |      +3.10% |       +8.57% |

[Precise CSV](linux-gcc-runtime.csv).

## Zen5 / GCC 15.2 / independent reversed registration

| Algorithm              | Exact CPU | Short CPU | Web CPU |
| ---------------------- | --------: | --------: | ------: |
| `fambo12_bulk`         |    +4.47% |    -8.40% |  -0.82% |
| `fambo6_dispatch`      |    -4.26% |    -6.03% |  +1.04% |
| `fambo6_u1`            |   -10.90% |    -7.94% |  -3.39% |
| `fambo8_bulk`          |    +5.18% |    -4.47% |  +1.98% |
| `fambo_api`            |    -2.75% |    -3.73% |  +0.34% |
| `fambo_facade_control` |   +36.86% |   +62.86% | +36.32% |
| `fambo_inline`         |    -4.30% |    -3.90% |  +0.04% |
| `fambo_next6`          |    +1.61% |    -7.54% |  -2.50% |
| `fambo_next7`          |    -3.56% |    -8.45% |  -3.22% |
| `rapid_inline`         |    +0.00% |    +0.00% |  +0.00% |
| `tembo4_inline`        |    -3.52% |    -3.36% |  -1.17% |
| `tembo5_inline`        |    -8.78% |    -8.26% |  -6.69% |

| Key bytes    | fambo_next6 | fambo_next7 | fambo6_u1 | fambo6_dispatch | fambo8_bulk | fambo12_bulk |
| ------------ | ----------: | ----------: | --------: | --------------: | ----------: | -----------: |
| 1–16         |      +0.10% |      -7.79% |   -14.10% |         -13.79% |      +9.94% |      +10.81% |
| 17–32        |     +15.93% |     -18.42% |   -18.37% |         -21.29% |      -8.45% |      -17.67% |
| 33–64        |      +5.65% |      -4.33% |    -5.52% |          +0.59% |      +5.39% |       -4.16% |
| 65–512       |      +0.67% |      +2.14% |    -8.05% |          +6.57% |      +5.45% |       +9.08% |
| 513–4096     |      -3.12% |      +3.53% |    -9.32% |          +0.88% |     +12.11% |      +14.11% |
| 8192–1048576 |      -6.58% |      +1.57% |   -10.16% |          +0.33% |      +3.52% |       +9.98% |

[Precise CSV](linux-gcc-reverse.csv).

## Zen5 / Clang 23.1.7 / constant seed 5381

| Algorithm              | Exact CPU | Short CPU | Web CPU |
| ---------------------- | --------: | --------: | ------: |
| `fambo12_bulk`         |    +2.86% |    -9.70% |  -1.59% |
| `fambo6_dispatch`      |    +2.22% |    -9.34% |  -4.88% |
| `fambo6_u1`            |    -0.96% |    -8.90% |  -5.40% |
| `fambo8_bulk`          |    +5.96% |    -7.55% |  -0.48% |
| `fambo_api`            |    +7.80% |    -8.75% |  -6.79% |
| `fambo_facade_control` |   +39.15% |   +36.96% | +17.76% |
| `fambo_inline`         |    +5.29% |   -10.29% |  -8.39% |
| `fambo_next6`          |    +3.28% |    -9.50% |  -4.86% |
| `fambo_next7`          |    +4.56% |    -5.59% |  -0.09% |
| `rapid_inline`         |    +0.00% |    +0.00% |  +0.00% |
| `tembo4_inline`        |    +2.79% |    -8.50% |  -7.92% |
| `tembo5_inline`        |    +2.00% |    -9.58% |  -7.89% |

| Key bytes    | fambo_next6 | fambo_next7 | fambo6_u1 | fambo6_dispatch | fambo8_bulk | fambo12_bulk |
| ------------ | ----------: | ----------: | --------: | --------------: | ----------: | -----------: |
| 1–16         |     +20.83% |     +15.77% |    -2.83% |         +20.82% |      +7.18% |       -3.39% |
| 17–32        |      +3.03% |      +2.98% |    +5.48% |          -4.02% |      +1.43% |       -1.56% |
| 33–64        |      +0.60% |      +3.54% |    -2.23% |          +0.10% |      +3.65% |       -0.90% |
| 65–512       |      -0.83% |      +2.88% |    -1.83% |          +0.10% |      +8.96% |       +8.87% |
| 513–4096     |      -2.53% |      +0.26% |    -1.88% |          -3.56% |      +9.47% |       +7.27% |
| 8192–1048576 |      -2.36% |      +0.14% |    -0.51% |          -2.64% |      +0.14% |       +3.96% |

[Precise CSV](linux-clang-generic.csv).

![relative measurements](comparison-linux-clang-generic-relative.svg)

![medium measurements](comparison-linux-clang-generic-medium.svg)

![bulk measurements](comparison-linux-clang-generic-bulk.svg)

![web measurements](comparison-linux-clang-generic-web.svg)

## Zen5 / Clang 23.1.7 / constant seed 0

| Algorithm              | Exact CPU | Short CPU | Web CPU |
| ---------------------- | --------: | --------: | ------: |
| `fambo12_bulk`         |    +2.83% |    -9.32% |  -1.56% |
| `fambo6_dispatch`      |    +2.70% |    -9.82% |  -5.29% |
| `fambo6_u1`            |    -1.03% |    -8.85% |  -5.50% |
| `fambo8_bulk`          |    +7.35% |    -7.12% |  -0.52% |
| `fambo_api`            |    +7.77% |    -8.71% |  -6.81% |
| `fambo_facade_control` |   +38.49% |   +26.66% | +13.92% |
| `fambo_inline`         |    +5.21% |   -10.22% |  -8.44% |
| `fambo_next6`          |    +3.26% |    -9.24% |  -4.91% |
| `fambo_next7`          |    +4.50% |    -5.35% |  -0.10% |
| `rapid_inline`         |    +0.00% |    +0.00% |  +0.00% |
| `tembo4_inline`        |    +2.80% |    -8.51% |  -8.01% |
| `tembo5_inline`        |    +2.07% |    -9.69% |  -8.10% |

| Key bytes    | fambo_next6 | fambo_next7 | fambo6_u1 | fambo6_dispatch | fambo8_bulk | fambo12_bulk |
| ------------ | ----------: | ----------: | --------: | --------------: | ----------: | -----------: |
| 1–16         |     +20.85% |     +15.59% |    -3.05% |         +20.35% |     +14.67% |       -3.56% |
| 17–32        |      +3.12% |      +3.16% |    +5.66% |          -3.92% |      +1.43% |       -1.61% |
| 33–64        |      +0.53% |      +3.58% |    -2.37% |          +2.48% |      +3.72% |       -1.06% |
| 65–512       |      -0.99% |      +2.59% |    -2.03% |          -0.71% |      +8.82% |       +8.76% |
| 513–4096     |      -2.49% |      +0.28% |    -1.90% |          -1.92% |      +9.61% |       +7.51% |
| 8192–1048576 |      -2.31% |      +0.19% |    -0.37% |          -1.44% |      +0.10% |       +4.07% |

[Precise CSV](linux-clang-zero.csv).

## Zen5 / Clang 23.1.7 / opaque seed 5381

| Algorithm              | Exact CPU | Short CPU | Web CPU |
| ---------------------- | --------: | --------: | ------: |
| `fambo12_bulk`         |    +4.97% |    -5.80% |  +0.15% |
| `fambo6_dispatch`      |    -2.56% |    -7.38% |  -3.79% |
| `fambo6_u1`            |    -1.42% |    -6.31% |  -4.25% |
| `fambo8_bulk`          |    +2.96% |    -3.67% |  -0.30% |
| `fambo_api`            |    +3.59% |    -7.80% |  -7.61% |
| `fambo_facade_control` |   +17.01% |   +11.31% |  +3.89% |
| `fambo_inline`         |    +3.57% |    -7.80% |  -7.67% |
| `fambo_next6`          |    -2.41% |    -5.90% |  -3.89% |
| `fambo_next7`          |    +2.33% |    -3.80% |  +1.50% |
| `rapid_inline`         |    +0.00% |    +0.00% |  +0.00% |
| `tembo4_inline`        |    +2.11% |    -7.90% |  -9.33% |
| `tembo5_inline`        |    +0.15% |    -7.78% |  -6.94% |

| Key bytes    | fambo_next6 | fambo_next7 | fambo6_u1 | fambo6_dispatch | fambo8_bulk | fambo12_bulk |
| ------------ | ----------: | ----------: | --------: | --------------: | ----------: | -----------: |
| 1–16         |      -5.74% |      +0.51% |    +0.67% |          -3.78% |      +0.06% |       +5.50% |
| 17–32        |      +0.09% |      +5.62% |    +0.13% |          -2.26% |      +0.37% |       +0.11% |
| 33–64        |      +0.13% |      +6.92% |    +0.59% |          +2.39% |      +3.01% |       +0.94% |
| 65–512       |      -1.89% |      +3.23% |    -3.99% |          -2.52% |      +4.61% |       +9.45% |
| 513–4096     |      -3.14% |      -0.71% |    -2.88% |          -4.42% |      +8.13% |       +7.19% |
| 8192–1048576 |      -2.39% |      -0.54% |    -0.97% |          -3.29% |      -0.51% |       +1.46% |

[Precise CSV](linux-clang-runtime.csv).

## Zen5 / Clang 23.1.7 / independent reversed registration

| Algorithm              | Exact CPU | Short CPU | Web CPU |
| ---------------------- | --------: | --------: | ------: |
| `fambo12_bulk`         |    +3.22% |    -9.39% |  -1.59% |
| `fambo6_dispatch`      |    -1.37% |   -10.19% |  -5.14% |
| `fambo6_u1`            |    -0.82% |    -8.88% |  -5.23% |
| `fambo8_bulk`          |    +7.33% |    -6.60% |  +0.02% |
| `fambo_api`            |    +8.37% |    -9.95% |  -8.41% |
| `fambo_facade_control` |   +35.61% |   +29.62% | +16.16% |
| `fambo_inline`         |    +5.41% |   -10.02% |  -8.32% |
| `fambo_next6`          |    +3.37% |    -8.88% |  -4.40% |
| `fambo_next7`          |    +4.74% |    -5.08% |  +1.18% |
| `rapid_inline`         |    +0.00% |    +0.00% |  +0.00% |
| `tembo4_inline`        |    +6.97% |   -10.24% |  -9.58% |
| `tembo5_inline`        |    +2.61% |    -8.87% |  -5.97% |

| Key bytes    | fambo_next6 | fambo_next7 | fambo6_u1 | fambo6_dispatch | fambo8_bulk | fambo12_bulk |
| ------------ | ----------: | ----------: | --------: | --------------: | ----------: | -----------: |
| 1–16         |     +20.87% |     +15.01% |    -3.27% |          -4.14% |     +14.10% |       -3.66% |
| 17–32        |      +2.84% |      +3.14% |    +6.88% |          -3.81% |      +2.30% |       -0.72% |
| 33–64        |      +0.59% |      +3.68% |    -0.88% |          +6.67% |      +4.01% |       -0.99% |
| 65–512       |      -0.65% |      +3.48% |    -2.95% |          -0.04% |      +8.54% |       +9.94% |
| 513–4096     |      -2.12% |      +0.59% |    -1.08% |          -2.70% |      +9.52% |       +7.46% |
| 8192–1048576 |      -2.48% |      +0.64% |    -0.46% |          -2.85% |      +0.13% |       +4.15% |

[Precise CSV](linux-clang-reverse.csv).
