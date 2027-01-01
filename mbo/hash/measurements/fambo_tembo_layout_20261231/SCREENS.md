# Complete exploratory screens

Chart and CSV links open the corresponding viewer selection. Use its SVG/CSV export controls. Raw repetitions, assembly and runner logs remain local research evidence.

All screens retain 114 exact lengths, 18 mixed workloads and nine repetitions. The initial Linux
dispatch and generic family screens used Google Benchmark 1.9.5; the remaining profiles use
1.10.0. Paired comparisons below always use entries from the same executable.

Considered: independent long unrolling and explicit medium dispatch; pack-based equivalent
Tembo kernels; lean small loading; five-lane Fambo; and fixed masked medium prefixes/state steps.
Masked layouts read valid clamped words, discard absent products with masks and preserve values.
They perform extra products and lose clearly on M5. Dispatch and loop results also depend on the
compiler. All screen sources and rejected alternatives remain in the immutable capture archives.

## M5 Pro / Clang23.1.5 / initial dispatch screen (previous Tembo API)

| Entry                | CPU vs six lanes | 17–64-byte CPU | Bulk CPU |
| -------------------- | ---------------: | -------------: | -------: |
| `fambo6_dispatch`    |           +0.13% |         -3.70% |   +0.84% |
| `fambo6_dispatch_u1` |           +0.80% |         -4.07% |   +2.56% |
| `fambo6_dispatch_u4` |           +0.01% |         -3.94% |   -0.16% |
| `fambo6_u1`          |           +2.61% |         +0.32% |   +2.12% |
| `fambo7_dispatch_u4` |           -0.68% |         -3.44% |   -9.23% |
| `fambo_api`          |           +5.55% |         -4.32% |  +39.28% |
| `fambo_inline`       |           +6.71% |         -5.50% |  +39.30% |
| `fambo_next5_u1`     |           +3.09% |         +0.45% |  +15.59% |
| `fambo_next5_u4`     |           +0.52% |         -1.09% |  +14.47% |
| `fambo_next6`        |           +0.00% |         +0.00% |   +0.00% |
| `fambo_next7`        |           -0.87% |         -1.48% |   -9.11% |
| `rapid_inline`       |           +0.22% |         -4.86% |   -7.63% |
| `tembo5_api`         |          +56.26% |        +61.91% |  +16.14% |
| `tembo5_dispatch_u1` |           +8.63% |         +0.44% |  +15.96% |
| `tembo5_dispatch_u4` |           +5.31% |         -1.81% |  +14.43% |
| `tembo5_flat_u1`     |           +4.27% |         -5.37% |  +15.79% |
| `tembo5_flat_u2`     |           +4.34% |         -3.29% |  +15.00% |
| `tembo5_flat_u4`     |           +4.10% |         -3.02% |  +14.39% |
| `tembo5_inline`      |           +4.53% |         -4.46% |  +15.82% |
| `tembo5_lean_u4`     |           +3.79% |         -1.87% |  +14.57% |

[Every size and workload as CSV](screens.html#profile=screen-macos&workload=exact).

## Zen5 / GCC15.2 / initial dispatch screen (previous Tembo API)

| Entry                | CPU vs six lanes | 17–64-byte CPU | Bulk CPU |
| -------------------- | ---------------: | -------------: | -------: |
| `fambo6_dispatch`    |           -0.41% |        -20.08% |   +7.46% |
| `fambo6_dispatch_u1` |           -1.43% |        -22.81% |   +0.55% |
| `fambo6_dispatch_u4` |           +0.99% |        -15.12% |   +1.70% |
| `fambo6_u1`          |           -4.53% |        -21.39% |   -3.61% |
| `fambo7_dispatch_u4` |           +1.89% |        -14.78% |   +7.91% |
| `fambo_api`          |           +0.73% |        -22.13% |  +18.12% |
| `fambo_inline`       |           +1.26% |        -25.79% |  +18.13% |
| `fambo_next5_u1`     |           -5.10% |        -24.50% |   +0.23% |
| `fambo_next5_u4`     |           -3.11% |        -20.66% |   -5.61% |
| `fambo_next6`        |           +0.00% |         +0.00% |   +0.00% |
| `fambo_next7`        |           -2.30% |        -20.94% |   +8.74% |
| `rapid_inline`       |           +3.93% |        -10.03% |   +7.13% |
| `tembo5_api`         |          +35.84% |        +19.60% |   -0.41% |
| `tembo5_dispatch_u1` |           -0.23% |        -24.99% |   -0.14% |
| `tembo5_dispatch_u4` |           -0.31% |        -19.27% |   -5.55% |
| `tembo5_flat_u1`     |           -5.09% |        -27.59% |   -0.38% |
| `tembo5_flat_u2`     |           +1.06% |        -11.59% |   -0.07% |
| `tembo5_flat_u4`     |           +0.38% |        -11.61% |   -5.69% |
| `tembo5_inline`      |           -5.06% |        -27.63% |   -0.38% |
| `tembo5_lean_u4`     |           -1.10% |        -19.50% |   -5.51% |

[Every size and workload as CSV](screens.html#profile=screen-linux-gcc&workload=exact).

## Zen5 / Clang23.1.7 / initial dispatch screen (previous Tembo API)

| Entry                | CPU vs six lanes | 17–64-byte CPU | Bulk CPU |
| -------------------- | ---------------: | -------------: | -------: |
| `fambo6_dispatch`    |           +1.29% |         -1.38% |   -0.32% |
| `fambo6_dispatch_u1` |           +0.25% |         -0.63% |   +6.76% |
| `fambo6_dispatch_u4` |           -0.11% |         -1.54% |   +1.14% |
| `fambo6_u1`          |           +0.27% |         +2.41% |   +1.96% |
| `fambo7_dispatch_u4` |           +2.83% |         +1.22% |   +2.47% |
| `fambo_api`          |           +3.16% |        +12.67% |  +30.29% |
| `fambo_inline`       |           +1.38% |         -4.50% |  +30.54% |
| `fambo_next5_u1`     |           -0.07% |         +1.33% |   +8.93% |
| `fambo_next5_u4`     |           +1.88% |         +4.86% |   +9.24% |
| `fambo_next6`        |           +0.00% |         +0.00% |   +0.00% |
| `fambo_next7`        |           +5.26% |         +3.10% |   +2.67% |
| `rapid_inline`       |           +7.41% |        +12.58% |   +2.43% |
| `tembo5_api`         |          +37.66% |        +49.53% |   +9.20% |
| `tembo5_dispatch_u1` |           +1.29% |         -3.32% |   +9.72% |
| `tembo5_dispatch_u4` |           +1.12% |         -3.22% |   +9.37% |
| `tembo5_flat_u1`     |           +0.03% |         -4.37% |   +9.13% |
| `tembo5_flat_u2`     |           +1.59% |         +0.07% |   +8.49% |
| `tembo5_flat_u4`     |           +0.33% |         -4.32% |   +9.37% |
| `tembo5_inline`      |           -0.49% |         -4.29% |   +9.19% |
| `tembo5_lean_u4`     |           +0.48% |         +0.08% |   +9.34% |

[Every size and workload as CSV](screens.html#profile=screen-linux-clang&workload=exact).

## M5 Pro / Clang23.1.5 / family

| Entry             | CPU vs six lanes | 17–64-byte CPU | Bulk CPU |
| ----------------- | ---------------: | -------------: | -------: |
| `fambo_next6`     |           +0.00% |         +0.00% |   +0.00% |
| `rapid_inline`    |           +1.20% |         +1.73% |   -7.65% |
| `tembo12_flat_u1` |           +4.09% |         -0.71% |  -13.02% |
| `tembo12_inline`  |           +4.29% |         +0.20% |  -13.01% |
| `tembo16_flat_u1` |           +6.43% |         +7.16% |  -17.19% |
| `tembo16_inline`  |           +6.16% |         -2.71% |  -16.38% |
| `tembo3_flat_u1`  |          +10.00% |         -2.62% |  +79.61% |
| `tembo3_inline`   |          +10.63% |         +0.76% |  +81.05% |
| `tembo4_flat_u1`  |           +6.00% |         -2.74% |  +39.47% |
| `tembo4_inline`   |           +5.46% |         -1.48% |  +39.41% |
| `tembo5_flat_u1`  |           +5.06% |         -1.67% |  +15.90% |
| `tembo5_inline`   |           +9.96% |         -3.07% |  +15.62% |
| `tembo6_flat_u1`  |           +4.58% |         -3.35% |   +2.30% |
| `tembo6_inline`   |           +4.82% |         -2.21% |   +2.29% |
| `tembo7_flat_u1`  |           +3.60% |         +0.95% |   -5.12% |
| `tembo7_inline`   |           +4.01% |         -1.17% |   -5.00% |
| `tembo8_flat_u1`  |           +4.34% |         -2.14% |   -9.71% |
| `tembo8_inline`   |           +4.20% |         -1.55% |   -9.71% |

[Every size and workload as CSV](screens.html#profile=family-macos&workload=exact).

## Zen5 / GCC15.2 / family

| Entry             | CPU vs six lanes | 17–64-byte CPU | Bulk CPU |
| ----------------- | ---------------: | -------------: | -------: |
| `fambo_next6`     |           +0.00% |         +0.00% |   +0.00% |
| `rapid_inline`    |           +5.37% |         +2.33% |   +7.13% |
| `tembo12_flat_u1` |          +11.66% |         -1.08% |  +15.74% |
| `tembo12_inline`  |          +12.18% |         +1.54% |  +12.26% |
| `tembo16_flat_u1` |          +17.57% |         +1.83% |  +39.79% |
| `tembo16_inline`  |          +16.26% |         -0.76% |  +39.70% |
| `tembo3_flat_u1`  |           +7.02% |         -4.88% |  +52.32% |
| `tembo3_inline`   |           +4.87% |         -4.83% |  +52.28% |
| `tembo4_flat_u1`  |           +3.59% |         -5.58% |  +18.08% |
| `tembo4_inline`   |           +3.03% |         -5.37% |  +18.38% |
| `tembo5_flat_u1`  |           -2.01% |         -9.28% |   -0.41% |
| `tembo5_inline`   |           -2.12% |         -9.24% |   -0.46% |
| `tembo6_flat_u1`  |           +3.30% |         -4.08% |   -7.11% |
| `tembo6_inline`   |           +3.38% |         -4.15% |   -7.22% |
| `tembo7_flat_u1`  |           +4.53% |         -3.65% |   -8.75% |
| `tembo7_inline`   |           +4.36% |         -3.66% |   -8.76% |
| `tembo8_flat_u1`  |           +8.12% |         -0.98% |   -3.76% |
| `tembo8_inline`   |           +8.33% |         -0.96% |   -3.36% |

[Every size and workload as CSV](screens.html#profile=family-linux-gcc&workload=exact).

## Zen5 / Clang23.1.7 / family

| Entry             | CPU vs six lanes | 17–64-byte CPU | Bulk CPU |
| ----------------- | ---------------: | -------------: | -------: |
| `fambo_next6`     |           +0.00% |         +0.00% |   +0.00% |
| `rapid_inline`    |           +8.35% |        +14.03% |   +2.34% |
| `tembo12_flat_u1` |           +5.37% |         +2.06% |   +9.78% |
| `tembo12_inline`  |           +5.42% |         +0.79% |   +9.65% |
| `tembo16_flat_u1` |           +8.00% |         -2.17% |  +13.29% |
| `tembo16_inline`  |           +9.45% |        +12.16% |  +13.38% |
| `tembo3_flat_u1`  |           +4.83% |         +5.01% |  +66.88% |
| `tembo3_inline`   |           +4.86% |         +4.98% |  +66.88% |
| `tembo4_flat_u1`  |           +1.99% |         -3.64% |  +30.18% |
| `tembo4_inline`   |           +0.81% |        +11.65% |  +30.18% |
| `tembo5_flat_u1`  |           +0.17% |         -4.28% |   +9.17% |
| `tembo5_inline`   |           -0.35% |         -4.45% |   +9.00% |
| `tembo6_flat_u1`  |           +3.51% |         +1.08% |   +0.73% |
| `tembo6_inline`   |           +3.59% |         +1.09% |   +0.76% |
| `tembo7_flat_u1`  |           +1.62% |         -1.89% |   -1.46% |
| `tembo7_inline`   |           +2.64% |        +13.45% |   -1.36% |
| `tembo8_flat_u1`  |           +3.73% |        +11.14% |   +6.06% |
| `tembo8_inline`   |           +1.24% |         -1.82% |   +6.02% |

[Every size and workload as CSV](screens.html#profile=family-linux-clang&workload=exact).

## M5 Pro / Clang23.1.5 / mask

| Entry            | CPU vs six lanes | 17–64-byte CPU | Bulk CPU |
| ---------------- | ---------------: | -------------: | -------: |
| `fambo5_mask_u1` |          +20.23% |        +43.19% |  +15.69% |
| `fambo5_mask_u4` |          +19.51% |        +44.55% |  +14.19% |
| `fambo6_mask_u1` |          +18.49% |        +42.14% |   +2.21% |
| `fambo6_mask_u4` |          +19.00% |        +45.69% |   -0.14% |
| `fambo7_mask_u4` |          +18.62% |        +42.95% |   -9.11% |
| `fambo_next5_u1` |           +5.51% |         +1.64% |  +15.55% |
| `fambo_next5_u4` |           +0.68% |         -0.44% |  +13.53% |
| `fambo_next6`    |           +0.00% |         +0.00% |   +0.00% |
| `fambo_next7`    |           -0.05% |         +2.22% |   -8.95% |
| `rapid_inline`   |           +2.31% |        +11.19% |   -7.57% |
| `tembo5_flat_u1` |           +7.92% |         -4.12% |  +15.90% |
| `tembo5_inline`  |           +4.80% |         -2.08% |  +15.87% |
| `tembo5_mask_u1` |          +36.11% |        +81.47% |  +15.89% |
| `tembo5_mask_u4` |          +35.61% |        +80.46% |  +14.63% |

[Every size and workload as CSV](screens.html#profile=mask-macos&workload=exact).

## Zen5 / GCC15.2 / mask

| Entry            | CPU vs six lanes | 17–64-byte CPU | Bulk CPU |
| ---------------- | ---------------: | -------------: | -------: |
| `fambo5_mask_u1` |          +18.81% |        +44.39% |   +0.19% |
| `fambo5_mask_u4` |          +20.97% |        +43.46% |   -5.63% |
| `fambo6_mask_u1` |          +21.65% |        +40.60% |   -3.51% |
| `fambo6_mask_u4` |          +22.10% |        +43.45% |   +0.69% |
| `fambo7_mask_u4` |          +26.14% |        +45.65% |   +7.07% |
| `fambo_next5_u1` |           -5.01% |        -24.49% |   +0.18% |
| `fambo_next5_u4` |           -3.15% |        -20.72% |   -5.64% |
| `fambo_next6`    |           +0.00% |         +0.00% |   +0.00% |
| `fambo_next7`    |           -2.25% |        -20.92% |   +8.69% |
| `rapid_inline`   |           +2.98% |        -10.01% |   +7.24% |
| `tembo5_flat_u1` |           -5.07% |        -27.59% |   -0.51% |
| `tembo5_inline`  |           -4.43% |        -27.60% |   -0.42% |
| `tembo5_mask_u1` |          +40.55% |        +79.96% |   -0.36% |
| `tembo5_mask_u4` |          +39.56% |        +85.33% |   -5.59% |

[Every size and workload as CSV](screens.html#profile=mask-linux-gcc&workload=exact).

## Zen5 / Clang23.1.7 / mask

| Entry            | CPU vs six lanes | 17–64-byte CPU | Bulk CPU |
| ---------------- | ---------------: | -------------: | -------: |
| `fambo5_mask_u1` |          +24.19% |        +71.62% |   +9.00% |
| `fambo5_mask_u4` |          +24.87% |        +74.26% |   +9.33% |
| `fambo6_mask_u1` |          +24.01% |        +72.50% |   +2.18% |
| `fambo6_mask_u4` |          +24.23% |        +72.20% |   -0.09% |
| `fambo7_mask_u4` |          +27.90% |        +75.65% |   +2.67% |
| `fambo_next5_u1` |           +0.16% |         +0.76% |  +10.30% |
| `fambo_next5_u4` |           +2.04% |         +4.69% |   +9.34% |
| `fambo_next6`    |           +0.00% |         +0.00% |   +0.00% |
| `fambo_next7`    |           +5.55% |         +4.11% |   +2.76% |
| `rapid_inline`   |           +6.94% |         +0.37% |   +2.42% |
| `tembo5_flat_u1` |           +2.55% |         +6.81% |   +9.16% |
| `tembo5_inline`  |           +1.43% |         +0.10% |   +9.39% |
| `tembo5_mask_u1` |          +39.44% |       +125.45% |   +9.69% |
| `tembo5_mask_u4` |          +39.68% |       +125.44% |   +9.37% |

[Every size and workload as CSV](screens.html#profile=mask-linux-clang&workload=exact).

## M5 Pro / Clang23.1.5 / family_api

| Entry                | CPU vs six lanes | 17–64-byte CPU | Bulk CPU |
| -------------------- | ---------------: | -------------: | -------: |
| `fambo_next6`        |           +0.00% |         +0.00% |   +0.00% |
| `rapid_inline`       |           +0.92% |         -1.82% |   -7.82% |
| `tembo12_api`        |           +3.47% |         -1.60% |  -12.91% |
| `tembo12_old_facade` |          +54.55% |        +88.78% |  -12.36% |
| `tembo16_api`        |           +5.61% |         -2.33% |  -17.17% |
| `tembo16_old_facade` |          +59.16% |        +83.93% |  -16.91% |
| `tembo3_api`         |           +9.59% |         -1.39% |  +78.80% |
| `tembo3_old_facade`  |          +47.60% |        +54.02% |  +81.39% |
| `tembo4_api`         |           +5.98% |         -2.09% |  +39.50% |
| `tembo4_old_facade`  |          +43.11% |        +49.53% |  +39.55% |
| `tembo5_api`         |           +4.92% |         -4.30% |  +15.96% |
| `tembo5_old_facade`  |          +41.18% |        +54.65% |  +16.07% |
| `tembo6_api`         |           +7.18% |         -1.00% |   +2.63% |
| `tembo6_old_facade`  |          +47.63% |        +68.52% |   +2.47% |
| `tembo7_api`         |           +3.49% |         -1.43% |   -4.96% |
| `tembo7_old_facade`  |          +42.42% |        +55.71% |   -4.97% |
| `tembo8_api`         |           +3.88% |         -0.87% |   -9.70% |
| `tembo8_old_facade`  |          +44.04% |        +63.32% |   -9.57% |

[Every size and workload as CSV](visualizer.html#profile=family_api-macos&workload=exact).

## Zen5 / GCC15.2 / family_api

| Entry                | CPU vs six lanes | 17–64-byte CPU | Bulk CPU |
| -------------------- | ---------------: | -------------: | -------: |
| `fambo_next6`        |           +0.00% |         +0.00% |   +0.00% |
| `rapid_inline`       |           +5.65% |         +2.28% |   +7.06% |
| `tembo12_api`        |          +12.61% |         +1.76% |  +12.34% |
| `tembo12_old_facade` |          +64.12% |        +87.38% |  +16.13% |
| `tembo16_api`        |          +16.59% |         -0.69% |  +39.92% |
| `tembo16_old_facade` |          +69.25% |        +74.22% |  +38.79% |
| `tembo3_api`         |           +7.19% |         -4.92% |  +52.41% |
| `tembo3_old_facade`  |          +43.10% |        +53.36% |  +52.50% |
| `tembo4_api`         |           +2.70% |         -5.38% |  +18.36% |
| `tembo4_old_facade`  |          +47.69% |        +57.97% |  +18.25% |
| `tembo5_api`         |           -1.16% |         -9.29% |   -0.49% |
| `tembo5_old_facade`  |          +42.01% |        +49.89% |   -0.47% |
| `tembo6_api`         |           +4.77% |         +8.74% |   -7.17% |
| `tembo6_old_facade`  |          +45.92% |        +65.32% |   -7.03% |
| `tembo7_api`         |           +4.64% |         -3.58% |   -8.84% |
| `tembo7_old_facade`  |          +47.02% |        +62.63% |   -9.05% |
| `tembo8_api`         |           +8.37% |         -0.92% |   -3.65% |
| `tembo8_old_facade`  |          +50.25% |        +62.90% |   -4.31% |

[Every size and workload as CSV](visualizer.html#profile=family_api-linux-gcc&workload=exact).

## Zen5 / Clang23.1.7 / family_api

| Entry                | CPU vs six lanes | 17–64-byte CPU | Bulk CPU |
| -------------------- | ---------------: | -------------: | -------: |
| `fambo_next6`        |           +0.00% |         +0.00% |   +0.00% |
| `rapid_inline`       |           +8.23% |        +13.89% |   +2.36% |
| `tembo12_api`        |           +5.16% |         +1.86% |   +9.69% |
| `tembo12_old_facade` |          +47.65% |        +62.78% |   +9.91% |
| `tembo16_api`        |           +8.42% |        +13.72% |  +13.50% |
| `tembo16_old_facade` |          +49.83% |        +57.03% |  +15.51% |
| `tembo3_api`         |           +4.34% |         +1.01% |  +67.06% |
| `tembo3_old_facade`  |          +35.30% |        +54.05% |  +67.19% |
| `tembo4_api`         |           +0.72% |        +11.51% |  +30.63% |
| `tembo4_old_facade`  |          +37.42% |        +44.07% |  +30.48% |
| `tembo5_api`         |           +0.76% |         -4.47% |   +9.05% |
| `tembo5_old_facade`  |          +37.52% |        +49.68% |   +9.24% |
| `tembo6_api`         |           +3.66% |         +7.48% |   +0.90% |
| `tembo6_old_facade`  |          +42.25% |        +60.04% |   +1.01% |
| `tembo7_api`         |           +2.56% |        +13.18% |   -1.27% |
| `tembo7_old_facade`  |          +43.19% |        +63.95% |   -1.15% |
| `tembo8_api`         |           +3.43% |         +0.98% |   +5.93% |
| `tembo8_old_facade`  |          +43.13% |        +57.57% |   +5.52% |

[Every size and workload as CSV](visualizer.html#profile=family_api-linux-clang&workload=exact).
