# Reference comparison after the layout study

Chart and CSV links open the corresponding viewer selection. Use its SVG/CSV export controls. Raw repetitions, assembly and runner logs remain local research evidence.

This follows the independent [candidate study](README.md). Reference implementations are
called unchanged. Candidate constants and code retain the project Apache-2.0 license; the
existing MIT reference retains the attribution in the root [NOTICE](../../../../NOTICE).

Negative percentages use less CPU than the equally inlined reference. Short and Web are mixed
workloads; separate bulk results describe hot-cache buffers from 8 KiB through 1 MiB.

## Structural breakdown

| Component           |                                         Fambo candidates |                                      Tembo5 |                       Existing rapidhash V3 |
| ------------------- | -------------------------------------------------------: | ------------------------------------------: | ------------------------------------------: |
| Bulk lanes          |                                       five, six or seven |                                        five |                                       seven |
| Bulk product work   |                 one widening folded product per 16 bytes |    one widening folded product per 16 bytes |    one widening folded product per 16 bytes |
| Bulk reduction      |                                                      XOR |                               multiply tree |                                         XOR |
| Constants           |                                     documented MBO table |                        documented MBO table |                    existing reference table |
| Medium products     |          independent salted prefixes, then consolidation |                      serial remainder chain |                      serial remainder chain |
| Scheduling          | independent medium dispatch and one/four-window controls |                one/two/four-window controls |                   unchanged two-window loop |
| Final consolidation |              widening product followed by folded product | widening product followed by folded product | widening product followed by folded product |

A smaller bulk lane count changes recurrence depth and the remainder window. It does not reduce
the asymptotic product count. Explicit dispatch can expose scheduling while enlarging the complete
function; masks remove conditional updates by doing additional work. The captured assembly records
instruction counts and calls, but no hardware-counter result assigns exact costs to those effects.

## M5 Pro / Clang23.1.5 / generic

| Entry                | Exact CPU | Short CPU | Web CPU |
| -------------------- | --------: | --------: | ------: |
| `fambo6_dispatch_u4` |    +1.63% |    -4.11% |  +2.30% |
| `fambo6_u1`          |    +3.13% |    +0.73% |  +2.88% |
| `fambo_api`          |   +12.75% |    +1.71% |  +1.93% |
| `fambo_next5_u1`     |    +5.77% |    +1.39% |  +2.96% |
| `fambo_next5_u4`     |    +4.61% |    -3.42% |  +0.71% |
| `fambo_next6`        |    +0.47% |    -3.27% |  +0.78% |
| `fambo_next7`        |    -1.11% |    -3.38% |  +1.03% |
| `rapid_inline`       |    +0.00% |    +0.00% |  +0.00% |
| `tembo5_api`         |    +7.30% |    +2.51% |  +1.90% |
| `tembo5_flat_u4`     |    +7.41% |    +3.53% |  +1.87% |
| `tembo5_inline`      |    +7.03% |    +1.74% |  +1.60% |
| `tembo5_old_facade`  |   +46.40% |   +42.47% | +26.60% |

| Key bytes    | fambo_api | fambo_next6 | fambo6_u1 | fambo6_dispatch_u4 | fambo_next7 | tembo5_api | tembo5_flat_u4 | fambo_next5_u1 | fambo_next5_u4 |
| ------------ | --------: | ----------: | --------: | -----------------: | ----------: | ---------: | -------------: | -------------: | -------------: |
| 1–16         |   +11.21% |      -7.77% |    -1.33% |             -7.19% |      -7.52% |     +4.43% |         +5.05% |         -1.53% |         -7.67% |
| 17–32        |    -6.79% |      -3.11% |    -1.44% |             -4.04% |      -3.60% |     -4.84% |         -1.92% |         -1.61% |         -3.33% |
| 33–64        |    -0.83% |      +4.08% |    +5.81% |             +1.43% |      +4.38% |     -0.41% |         +0.03% |         +4.74% |         +4.93% |
| 65–512       |    +7.95% |      +3.29% |    +3.32% |             +8.60% |      +3.18% |     +8.16% |         +8.45% |         +3.20% |         +5.93% |
| 513–4096     |   +28.32% |      +1.51% |    +4.67% |             +2.83% |      -1.30% |    +14.55% |        +12.26% |        +13.01% |        +12.08% |
| 8192–1048576 |   +51.25% |      +8.43% |   +11.38% |             +8.45% |      -1.48% |    +25.53% |        +23.44% |        +25.93% |        +24.45% |

[Complete CSV](visualizer.html#profile=macos-generic&workload=exact).

### Charts

[relative measurements](visualizer.html#profile=macos-generic&workload=exact)

[medium measurements](visualizer.html#profile=macos-generic&workload=exact&minimum=17&maximum=64)

[bulk measurements](visualizer.html#profile=macos-generic&workload=exact&minimum=8192&maximum=1048576)

[web measurements](visualizer.html#profile=macos-generic&workload=web)

## M5 Pro / Clang23.1.5 / zero

| Entry                | Exact CPU | Short CPU | Web CPU |
| -------------------- | --------: | --------: | ------: |
| `fambo6_dispatch_u4` |    +2.90% |    -4.13% |  +0.93% |
| `fambo6_u1`          |    +3.55% |    +1.15% |  +2.28% |
| `fambo_api`          |   +13.26% |    +1.33% |  +1.51% |
| `fambo_next5_u1`     |    +6.77% |    +1.22% |  +2.34% |
| `fambo_next5_u4`     |    +4.52% |    -3.60% |  -0.73% |
| `fambo_next6`        |    +1.33% |    -3.64% |  -0.54% |
| `fambo_next7`        |    +0.01% |    -3.45% |  -0.21% |
| `rapid_inline`       |    +0.00% |    +0.00% |  +0.00% |
| `tembo5_api`         |    +9.75% |    +1.32% |  +0.52% |
| `tembo5_flat_u4`     |    +8.50% |    +1.69% |  +1.14% |
| `tembo5_inline`      |    +9.60% |    +1.91% |  +0.99% |
| `tembo5_old_facade`  |   +46.10% |   +37.56% | +23.19% |

| Key bytes    | fambo_api | fambo_next6 | fambo6_u1 | fambo6_dispatch_u4 | fambo_next7 | tembo5_api | tembo5_flat_u4 | fambo_next5_u1 | fambo_next5_u4 |
| ------------ | --------: | ----------: | --------: | -----------------: | ----------: | ---------: | -------------: | -------------: | -------------: |
| 1–16         |    +7.31% |      -7.44% |    -1.74% |             -7.47% |      -7.08% |    +10.93% |         +5.97% |         -1.13% |         -7.45% |
| 17–32        |    -2.51% |      -2.84% |    -0.88% |             -1.10% |      -2.41% |     -2.44% |         -1.21% |         -0.65% |         -0.56% |
| 33–64        |    +3.98% |      +8.64% |   +10.37% |             +6.04% |      +8.43% |     +4.23% |         +4.59% |         +9.32% |         +9.16% |
| 65–512       |    +7.34% |      +4.33% |    +2.99% |            +10.08% |      +4.76% |     +8.71% |         +9.11% |         +3.67% |         +2.86% |
| 513–4096     |   +29.25% |      +1.36% |    +4.54% |             +2.79% |      -1.28% |    +14.74% |        +12.01% |        +13.53% |        +10.53% |
| 8192–1048576 |   +50.56% |      +8.32% |   +11.17% |             +8.35% |      -1.47% |    +25.63% |        +24.19% |        +25.93% |        +24.03% |

[Complete CSV](visualizer.html#profile=macos-zero&workload=exact).

## M5 Pro / Clang23.1.5 / runtime

| Entry                | Exact CPU | Short CPU | Web CPU |
| -------------------- | --------: | --------: | ------: |
| `fambo6_dispatch_u4` |    +5.49% |    -5.40% |  -2.63% |
| `fambo6_u1`          |    +4.58% |    -4.28% |  -1.77% |
| `fambo_api`          |   +11.26% |    +8.48% |  +2.17% |
| `fambo_next5_u1`     |    +7.16% |    -4.29% |  -2.19% |
| `fambo_next5_u4`     |    +5.17% |    -5.68% |  -3.45% |
| `fambo_next6`        |    +1.58% |    -5.56% |  -3.46% |
| `fambo_next7`        |    +0.16% |    -5.56% |  -3.03% |
| `rapid_inline`       |    +0.00% |    +0.00% |  +0.00% |
| `tembo5_api`         |    +7.84% |    +0.98% |  +0.79% |
| `tembo5_flat_u4`     |    +6.98% |    -0.32% |  -0.20% |
| `tembo5_inline`      |    +7.50% |    +0.58% |  -0.58% |
| `tembo5_old_facade`  |   +29.88% |   +31.93% | +17.77% |

| Key bytes    | fambo_api | fambo_next6 | fambo6_u1 | fambo6_dispatch_u4 | fambo_next7 | tembo5_api | tembo5_flat_u4 | fambo_next5_u1 | fambo_next5_u4 |
| ------------ | --------: | ----------: | --------: | -----------------: | ----------: | ---------: | -------------: | -------------: | -------------: |
| 1–16         |    +2.95% |      -6.18% |    +0.25% |             -5.68% |      -6.23% |     +2.26% |         +1.63% |         +0.15% |         -6.22% |
| 17–32        |    -3.44% |      +4.05% |   +10.17% |            +31.18% |      +4.73% |     -2.43% |         -2.56% |         +5.05% |         +4.22% |
| 33–64        |    -2.86% |      +7.38% |    +7.21% |             +8.42% |      +7.75% |     -0.72% |         +0.05% |         +8.36% |         +7.63% |
| 65–512       |    +6.93% |      +0.59% |    +0.66% |             +1.63% |      +1.20% |     +9.73% |         +8.90% |         +1.36% |         +1.70% |
| 513–4096     |   +29.62% |      +1.80% |    +4.92% |             +2.23% |      -1.62% |    +15.91% |        +13.20% |        +13.78% |        +11.45% |
| 8192–1048576 |   +51.19% |      +8.39% |   +11.25% |             +8.42% |      -1.45% |    +25.89% |        +24.34% |        +25.55% |        +24.28% |

[Complete CSV](visualizer.html#profile=macos-runtime&workload=exact).

## M5 Pro / Clang23.1.5 / reverse

| Entry                | Exact CPU | Short CPU | Web CPU |
| -------------------- | --------: | --------: | ------: |
| `fambo6_dispatch_u4` |    +3.92% |    -3.93% |  +3.23% |
| `fambo6_u1`          |    +4.10% |    +1.13% |  +3.35% |
| `fambo_api`          |   +14.70% |    +2.50% |  +2.03% |
| `fambo_next5_u1`     |    +8.10% |    +1.12% |  +2.75% |
| `fambo_next5_u4`     |    +4.33% |    -3.45% |  -0.00% |
| `fambo_next6`        |    +1.25% |    -3.54% |  +0.36% |
| `fambo_next7`        |    +0.45% |    -3.48% |  +0.45% |
| `rapid_inline`       |    +0.00% |    +0.00% |  +0.00% |
| `tembo5_api`         |   +12.51% |    +2.35% |  +1.86% |
| `tembo5_flat_u4`     |    +8.96% |    +2.07% |  +2.04% |
| `tembo5_inline`      |    +8.77% |    +1.75% |  +2.25% |
| `tembo5_old_facade`  |   +48.48% |   +47.34% | +33.25% |

| Key bytes    | fambo_api | fambo_next6 | fambo6_u1 | fambo6_dispatch_u4 | fambo_next7 | tembo5_api | tembo5_flat_u4 | fambo_next5_u1 | fambo_next5_u4 |
| ------------ | --------: | ----------: | --------: | -----------------: | ----------: | ---------: | -------------: | -------------: | -------------: |
| 1–16         |   +10.19% |      -7.20% |    -0.95% |             -7.11% |      -7.33% |     +6.99% |         +8.71% |         -1.18% |         -7.50% |
| 17–32        |    -4.90% |      +0.27% |    +2.17% |             -0.56% |      +0.50% |    +25.06% |         +0.41% |         +2.71% |         +0.36% |
| 33–64        |    +5.11% |      +6.45% |    +8.41% |             +8.47% |      +6.81% |     +4.48% |         +2.35% |         +9.12% |         +7.30% |
| 65–512       |   +10.73% |      +2.91% |    +3.22% |            +13.60% |      +5.55% |     +7.49% |         +8.75% |         +6.07% |         +2.89% |
| 513–4096     |   +30.32% |      +1.66% |    +5.02% |             +1.60% |      -0.78% |    +14.80% |        +12.45% |        +15.02% |        +10.37% |
| 8192–1048576 |   +50.87% |      +8.11% |   +11.63% |             +8.13% |      -1.55% |    +25.44% |        +24.03% |        +25.84% |        +23.29% |

[Complete CSV](visualizer.html#profile=macos-reverse&workload=exact).

## Zen5 / GCC15.2 / generic

| Entry                | Exact CPU | Short CPU | Web CPU |
| -------------------- | --------: | --------: | ------: |
| `fambo6_dispatch_u4` |    +0.95% |    -5.68% |  +0.96% |
| `fambo6_u1`          |    -9.44% |    -7.31% |  -3.57% |
| `fambo_api`          |    -0.55% |    -3.71% |  +0.03% |
| `fambo_next5_u1`     |    -6.70% |    -9.37% |  -6.32% |
| `fambo_next5_u4`     |    -4.33% |    -8.34% |  -5.65% |
| `fambo_next6`        |    -4.36% |    -8.59% |  -4.26% |
| `fambo_next7`        |    -2.53% |    -8.59% |  -3.29% |
| `rapid_inline`       |    +0.00% |    +0.00% |  +0.00% |
| `tembo5_api`         |    -5.17% |    -7.90% |  -6.71% |
| `tembo5_flat_u4`     |    -2.74% |    +0.51% |  -1.53% |
| `tembo5_inline`      |    -7.52% |    -6.25% |  -6.62% |
| `tembo5_old_facade`  |   +26.43% |   +47.79% | +27.05% |

| Key bytes    | fambo_api | fambo_next6 | fambo6_u1 | fambo6_dispatch_u4 | fambo_next7 | tembo5_api | tembo5_flat_u4 | fambo_next5_u1 | fambo_next5_u4 |
| ------------ | --------: | ----------: | --------: | -----------------: | ----------: | ---------: | -------------: | -------------: | -------------: |
| 1–16         |    -7.85% |     -12.28% |   -19.16% |             -2.62% |     -13.05% |     -1.69% |         -3.52% |         -1.59% |         -1.08% |
| 17–32        |    -1.40% |      -2.68% |    -2.73% |             +1.03% |      -2.77% |    -12.76% |         -2.85% |         -7.98% |         -2.37% |
| 33–64        |    -7.91% |      -1.72% |    -3.84% |            +12.59% |      -1.94% |     -9.52% |         -2.00% |         -7.39% |         -2.51% |
| 65–512       |    +3.74% |      -0.60% |    -7.84% |             +3.62% |      +0.63% |     -1.44% |         +2.73% |         -9.35% |         -3.77% |
| 513–4096     |    +1.58% |      -2.16% |    -8.86% |             -2.48% |      +2.61% |     -3.51% |         -3.78% |         -6.95% |         -6.36% |
| 8192–1048576 |   +10.06% |      -6.69% |   -10.16% |             -5.20% |      +1.52% |     -7.18% |        -11.93% |         -6.56% |        -11.98% |

[Complete CSV](visualizer.html#profile=linux-gcc-generic&workload=exact).

### Charts

[relative measurements](visualizer.html#profile=linux-gcc-generic&workload=exact)

[medium measurements](visualizer.html#profile=linux-gcc-generic&workload=exact&minimum=17&maximum=64)

[bulk measurements](visualizer.html#profile=linux-gcc-generic&workload=exact&minimum=8192&maximum=1048576)

[web measurements](visualizer.html#profile=linux-gcc-generic&workload=web)

## Zen5 / GCC15.2 / zero

| Entry                | Exact CPU | Short CPU | Web CPU |
| -------------------- | --------: | --------: | ------: |
| `fambo6_dispatch_u4` |    +0.93% |    -5.73% |  +0.90% |
| `fambo6_u1`          |    -9.43% |    -7.41% |  -3.66% |
| `fambo_api`          |    -0.66% |    -3.76% |  -0.01% |
| `fambo_next5_u1`     |    -6.76% |    -9.47% |  -6.35% |
| `fambo_next5_u4`     |    -4.40% |    -8.38% |  -5.70% |
| `fambo_next6`        |    -4.55% |    -8.60% |  -4.28% |
| `fambo_next7`        |    -2.51% |    -8.62% |  -3.38% |
| `rapid_inline`       |    +0.00% |    +0.00% |  +0.00% |
| `tembo5_api`         |    -5.27% |    -8.03% |  -6.69% |
| `tembo5_flat_u4`     |    -2.80% |    +0.36% |  -1.59% |
| `tembo5_inline`      |    -7.56% |    -6.25% |  -6.73% |
| `tembo5_old_facade`  |   +25.46% |   +39.99% | +23.13% |

| Key bytes    | fambo_api | fambo_next6 | fambo6_u1 | fambo6_dispatch_u4 | fambo_next7 | tembo5_api | tembo5_flat_u4 | fambo_next5_u1 | fambo_next5_u4 |
| ------------ | --------: | ----------: | --------: | -----------------: | ----------: | ---------: | -------------: | -------------: | -------------: |
| 1–16         |    -7.94% |     -12.45% |   -19.08% |             -2.62% |     -13.11% |     -1.82% |         -3.48% |         -1.61% |         -1.23% |
| 17–32        |    -1.17% |      -2.48% |    -2.69% |             +1.31% |      -2.62% |    -12.71% |         -2.58% |         -7.93% |         -2.20% |
| 33–64        |    -7.98% |      -1.82% |    -3.81% |            +12.71% |      -1.98% |     -9.59% |         -2.18% |         -7.42% |         -2.55% |
| 65–512       |    +3.44% |      -0.76% |    -7.80% |             +3.48% |      +0.38% |     -1.53% |         +2.60% |         -9.44% |         -3.84% |
| 513–4096     |    +1.41% |      -2.89% |    -8.96% |             -2.67% |      +3.01% |     -3.78% |         -3.98% |         -7.13% |         -6.54% |
| 8192–1048576 |    +9.94% |      -6.74% |   -10.20% |             -5.24% |      +1.58% |     -7.18% |        -12.04% |         -6.63% |        -12.04% |

[Complete CSV](visualizer.html#profile=linux-gcc-zero&workload=exact).

## Zen5 / GCC15.2 / runtime

| Entry                | Exact CPU | Short CPU | Web CPU |
| -------------------- | --------: | --------: | ------: |
| `fambo6_dispatch_u4` |    +0.10% |    -9.81% |  -2.43% |
| `fambo6_u1`          |    -9.05% |    -8.64% |  -3.60% |
| `fambo_api`          |    -4.78% |    -6.51% |  -2.68% |
| `fambo_next5_u1`     |    -9.94% |    -9.95% |  -7.00% |
| `fambo_next5_u4`     |    -8.41% |   -10.21% |  -5.88% |
| `fambo_next6`        |    -4.29% |   -10.13% |  -3.93% |
| `fambo_next7`        |    -2.21% |    -9.96% |  -3.16% |
| `rapid_inline`       |    +0.00% |    +0.00% |  +0.00% |
| `tembo5_api`         |    -7.02% |    -9.35% |  -7.90% |
| `tembo5_flat_u4`     |    -3.79% |    -3.47% |  -3.41% |
| `tembo5_inline`      |    -7.41% |    -9.73% |  -8.13% |
| `tembo5_old_facade`  |    +9.66% |   +19.75% | +10.13% |

| Key bytes    | fambo_api | fambo_next6 | fambo6_u1 | fambo6_dispatch_u4 | fambo_next7 | tembo5_api | tembo5_flat_u4 | fambo_next5_u1 | fambo_next5_u4 |
| ------------ | --------: | ----------: | --------: | -----------------: | ----------: | ---------: | -------------: | -------------: | -------------: |
| 1–16         |   -12.90% |     -16.67% |   -10.79% |            -16.50% |     -16.28% |     -6.71% |         -1.59% |        -16.90% |        -15.91% |
| 17–32        |   -11.39% |      +6.61% |    -7.29% |             +6.58% |      +6.61% |    -11.43% |         -2.23% |         -7.18% |         -3.57% |
| 33–64        |    -9.87% |      +0.02% |    -3.34% |             +4.79% |      +0.07% |     -9.62% |         -1.92% |         -3.25% |         -1.04% |
| 65–512       |    -1.97% |      -2.65% |   -10.91% |             +7.40% |      -0.18% |     -5.31% |         -2.53% |        -12.32% |         -7.69% |
| 513–4096     |    +0.99% |      -2.12% |    -8.94% |             +2.14% |      +1.86% |     -4.14% |         -4.95% |         -7.25% |         -7.21% |
| 8192–1048576 |   +10.23% |      -5.85% |   -10.34% |             -0.22% |      +0.27% |     -7.34% |        -12.17% |         -6.71% |        -12.07% |

[Complete CSV](visualizer.html#profile=linux-gcc-runtime&workload=exact).

## Zen5 / GCC15.2 / reverse

| Entry                | Exact CPU | Short CPU | Web CPU |
| -------------------- | --------: | --------: | ------: |
| `fambo6_dispatch_u4` |    +0.90% |    -5.85% |  +1.81% |
| `fambo6_u1`          |    -9.47% |    -7.86% |  -3.36% |
| `fambo_api`          |    -1.22% |    -3.87% |  +0.11% |
| `fambo_next5_u1`     |    -6.74% |    -9.65% |  -6.16% |
| `fambo_next5_u4`     |    -4.42% |    -8.29% |  -5.40% |
| `fambo_next6`        |    -4.46% |    -8.33% |  -4.17% |
| `fambo_next7`        |    -2.58% |    -8.70% |  -3.22% |
| `rapid_inline`       |    +0.00% |    +0.00% |  +0.00% |
| `tembo5_api`         |    -5.20% |    -8.25% |  -6.64% |
| `tembo5_flat_u4`     |    -2.66% |    -4.24% |  -3.02% |
| `tembo5_inline`      |    -7.44% |    -6.39% |  -6.63% |
| `tembo5_old_facade`  |   +26.44% |   +43.54% | +25.25% |

| Key bytes    | fambo_api | fambo_next6 | fambo6_u1 | fambo6_dispatch_u4 | fambo_next7 | tembo5_api | tembo5_flat_u4 | fambo_next5_u1 | fambo_next5_u4 |
| ------------ | --------: | ----------: | --------: | -----------------: | ----------: | ---------: | -------------: | -------------: | -------------: |
| 1–16         |   -10.82% |     -12.34% |   -19.03% |             -2.85% |     -13.30% |     -1.94% |         -3.14% |         -1.97% |         -1.22% |
| 17–32        |    -1.10% |      -2.56% |    -3.19% |             +1.30% |      -2.60% |    -12.58% |         -2.61% |         -7.80% |         -2.60% |
| 33–64        |    -8.06% |      -1.70% |    -3.92% |            +12.29% |      -1.74% |     -9.59% |         -2.16% |         -7.43% |         -2.53% |
| 65–512       |    +3.54% |      -0.60% |    -7.76% |             +3.57% |      +0.51% |     -1.39% |         +2.76% |         -9.41% |         -3.78% |
| 513–4096     |    +1.45% |      -2.78% |    -8.95% |             -2.58% |      +2.53% |     -3.58% |         -3.81% |         -6.99% |         -6.51% |
| 8192–1048576 |   +10.13% |      -6.66% |   -10.08% |             -5.05% |      +1.57% |     -7.20% |        -11.94% |         -6.28% |        -11.96% |

[Complete CSV](visualizer.html#profile=linux-gcc-reverse&workload=exact).

## Zen5 / Clang23.1.7 / generic

| Entry                | Exact CPU | Short CPU | Web CPU |
| -------------------- | --------: | --------: | ------: |
| `fambo6_dispatch_u4` |    -1.34% |   -10.07% |  -5.09% |
| `fambo6_u1`          |    -0.82% |    -8.79% |  -5.56% |
| `fambo_api`          |    +3.14% |    -9.79% |  -8.46% |
| `fambo_next5_u1`     |    -0.39% |    -9.09% |  -6.87% |
| `fambo_next5_u4`     |    +0.77% |    -7.29% |  -4.43% |
| `fambo_next6`        |    -1.79% |    -9.00% |  -5.11% |
| `fambo_next7`        |    +4.14% |    -5.25% |  -0.02% |
| `rapid_inline`       |    +0.00% |    +0.00% |  +0.00% |
| `tembo5_api`         |    +6.13% |    -9.70% |  -8.10% |
| `tembo5_flat_u4`     |    +2.18% |    -9.38% |  -6.66% |
| `tembo5_inline`      |    +6.08% |    -8.55% |  -5.88% |
| `tembo5_old_facade`  |   +36.44% |   +39.03% | +20.25% |

| Key bytes    | fambo_api | fambo_next6 | fambo6_u1 | fambo6_dispatch_u4 | fambo_next7 | tembo5_api | tembo5_flat_u4 | fambo_next5_u1 | fambo_next5_u4 |
| ------------ | --------: | ----------: | --------: | -----------------: | ----------: | ---------: | -------------: | -------------: | -------------: |
| 1–16         |    -0.64% |      -3.60% |    -3.02% |             -4.33% |     +13.88% |    +10.27% |         -0.54% |         -0.23% |         -4.27% |
| 17–32        |    -5.29% |      -1.00% |    +6.03% |             -3.79% |      +1.71% |     +3.35% |         +3.30% |         +2.51% |         +5.10% |
| 33–64        |    -4.39% |      +1.08% |    -0.20% |             +0.55% |      +3.95% |     +9.91% |         -4.09% |         -1.93% |         +3.40% |
| 65–512       |    -0.01% |      -1.46% |    -2.56% |             +1.21% |      +3.37% |     +3.31% |         +4.10% |         -5.11% |         -0.45% |
| 513–4096     |   +10.75% |      -2.49% |    -1.80% |             -1.05% |      -0.25% |     +5.05% |         +3.39% |         +0.28% |         -0.57% |
| 8192–1048576 |   +27.33% |      -2.38% |    -0.33% |             -1.20% |      +0.20% |     +6.52% |         +6.79% |         +7.65% |         +6.65% |

[Complete CSV](visualizer.html#profile=linux-clang-generic&workload=exact).

### Charts

[relative measurements](visualizer.html#profile=linux-clang-generic&workload=exact)

[medium measurements](visualizer.html#profile=linux-clang-generic&workload=exact&minimum=17&maximum=64)

[bulk measurements](visualizer.html#profile=linux-clang-generic&workload=exact&minimum=8192&maximum=1048576)

[web measurements](visualizer.html#profile=linux-clang-generic&workload=web)

## Zen5 / Clang23.1.7 / zero

| Entry                | Exact CPU | Short CPU | Web CPU |
| -------------------- | --------: | --------: | ------: |
| `fambo6_dispatch_u4` |    -1.36% |   -10.49% |  -4.99% |
| `fambo6_u1`          |    -0.79% |    -8.86% |  -5.54% |
| `fambo_api`          |    +3.10% |    -9.91% |  -8.50% |
| `fambo_next5_u1`     |    -0.08% |    -8.96% |  -6.67% |
| `fambo_next5_u4`     |    +0.94% |    -7.38% |  -4.57% |
| `fambo_next6`        |    -1.77% |    -9.03% |  -5.04% |
| `fambo_next7`        |    +4.70% |    -5.22% |  -0.08% |
| `rapid_inline`       |    +0.00% |    +0.00% |  +0.00% |
| `tembo5_api`         |    +2.51% |    -8.64% |  -5.88% |
| `tembo5_flat_u4`     |    +0.94% |    -9.25% |  -6.58% |
| `tembo5_inline`      |    +2.50% |    -8.78% |  -6.20% |
| `tembo5_old_facade`  |   +36.23% |   +33.25% | +18.28% |

| Key bytes    | fambo_api | fambo_next6 | fambo6_u1 | fambo6_dispatch_u4 | fambo_next7 | tembo5_api | tembo5_flat_u4 | fambo_next5_u1 | fambo_next5_u4 |
| ------------ | --------: | ----------: | --------: | -----------------: | ----------: | ---------: | -------------: | -------------: | -------------: |
| 1–16         |    -0.65% |      -3.56% |    -3.01% |             -4.26% |     +15.80% |     +0.97% |         -0.48% |         -0.66% |         -4.25% |
| 17–32        |    -5.29% |      -1.05% |    +6.19% |             -3.74% |      +3.48% |     +3.39% |         -5.15% |         +5.56% |         +5.06% |
| 33–64        |    -4.38% |      +0.97% |    -0.19% |             +0.47% |      +3.94% |     -4.07% |         -4.05% |         -1.83% |         +3.22% |
| 65–512       |    -0.13% |      -1.34% |    -2.48% |             +1.01% |      +2.90% |     +3.18% |         +3.93% |         -4.61% |         +0.35% |
| 513–4096     |   +10.70% |      -2.51% |    -1.90% |             -0.90% |      +0.26% |     +4.90% |         +3.36% |         +0.16% |         -0.57% |
| 8192–1048576 |   +27.42% |      -2.30% |    -0.35% |             -1.23% |      +0.15% |     +6.52% |         +6.76% |         +6.33% |         +6.67% |

[Complete CSV](visualizer.html#profile=linux-clang-zero&workload=exact).

## Zen5 / Clang23.1.7 / runtime

| Entry                | Exact CPU | Short CPU | Web CPU |
| -------------------- | --------: | --------: | ------: |
| `fambo6_dispatch_u4` |    -1.72% |    -3.48% |  -0.77% |
| `fambo6_u1`          |    -1.12% |    -6.22% |  -4.17% |
| `fambo_api`          |    +2.50% |    -7.86% |  -7.67% |
| `fambo_next5_u1`     |    -0.76% |    -5.78% |  -5.23% |
| `fambo_next5_u4`     |    -1.07% |    -5.88% |  -3.52% |
| `fambo_next6`        |    -2.39% |    -6.05% |  -3.69% |
| `fambo_next7`        |    +2.32% |    -3.69% |  +0.95% |
| `rapid_inline`       |    +0.00% |    +0.00% |  +0.00% |
| `tembo5_api`         |    +0.27% |    -7.84% |  -6.88% |
| `tembo5_flat_u4`     |    +0.17% |    -5.56% |  -4.62% |
| `tembo5_inline`      |    +1.24% |    -2.62% |  -5.36% |
| `tembo5_old_facade`  |   +18.28% |   +20.29% |  +8.89% |

| Key bytes    | fambo_api | fambo_next6 | fambo6_u1 | fambo6_dispatch_u4 | fambo_next7 | tembo5_api | tembo5_flat_u4 | fambo_next5_u1 | fambo_next5_u4 |
| ------------ | --------: | ----------: | --------: | -----------------: | ----------: | ---------: | -------------: | -------------: | -------------: |
| 1–16         |    -3.51% |      -5.72% |    +1.04% |             -3.57% |      +0.54% |     -3.38% |         -4.12% |         +0.32% |         -2.40% |
| 17–32        |    -4.00% |      -0.01% |    +0.35% |             -2.03% |      +5.43% |     -3.73% |         -3.63% |         -0.20% |         +0.33% |
| 33–64        |    -4.46% |      +0.02% |    -0.08% |             +2.81% |      +6.84% |     -4.19% |         -4.22% |         +0.84% |         +0.71% |
| 65–512       |    -0.24% |      -1.81% |    -3.02% |             -2.10% |      +3.35% |     +2.46% |         +3.44% |         -5.36% |         -3.78% |
| 513–4096     |   +10.24% |      -3.05% |    -2.80% |             -2.24% |      -0.74% |     +4.27% |         +2.97% |         -0.79% |         -2.29% |
| 8192–1048576 |   +26.41% |      -2.32% |    -0.76% |             -1.31% |      -0.59% |     +5.92% |         +6.15% |         +5.73% |         +6.00% |

[Complete CSV](visualizer.html#profile=linux-clang-runtime&workload=exact).

## Zen5 / Clang23.1.7 / reverse

| Entry                | Exact CPU | Short CPU | Web CPU |
| -------------------- | --------: | --------: | ------: |
| `fambo6_dispatch_u4` |    -7.50% |    -9.96% |  -4.77% |
| `fambo6_u1`          |    -7.61% |    -8.87% |  -5.40% |
| `fambo_api`          |    -3.86% |    -9.89% |  -8.32% |
| `fambo_next5_u1`     |    -6.84% |    -8.78% |  -6.31% |
| `fambo_next5_u4`     |    -1.70% |    -7.37% |  -4.30% |
| `fambo_next6`        |    -8.51% |    -8.92% |  -4.76% |
| `fambo_next7`        |    -2.90% |    -5.37% |  +0.23% |
| `rapid_inline`       |    +0.00% |    +0.00% |  +0.00% |
| `tembo5_api`         |    -1.16% |    -9.83% |  -7.87% |
| `tembo5_flat_u4`     |    -5.18% |    -1.79% |  -3.85% |
| `tembo5_inline`      |    -0.93% |    -8.64% |  -5.69% |
| `tembo5_old_facade`  |   +27.87% |   +34.84% | +19.86% |

| Key bytes    | fambo_api | fambo_next6 | fambo6_u1 | fambo6_dispatch_u4 | fambo_next7 | tembo5_api | tembo5_flat_u4 | fambo_next5_u1 | fambo_next5_u4 |
| ------------ | --------: | ----------: | --------: | -----------------: | ----------: | ---------: | -------------: | -------------: | -------------: |
| 1–16         |   -17.04% |     -19.43% |   -19.01% |            -20.13% |      -4.87% |     -8.42% |        -13.39% |        -16.85% |         +0.66% |
| 17–32        |   -23.45% |     -20.33% |   -14.41% |            -22.15% |     -17.79% |    -16.36% |        -23.47% |        -14.89% |        -14.49% |
| 33–64        |    -7.41% |      -2.47% |    -5.34% |             +0.46% |      +0.52% |     +6.39% |         -7.25% |         -5.13% |         -0.02% |
| 65–512       |    -0.63% |      -1.99% |    -2.27% |             +1.24% |      +2.76% |     +2.67% |         +3.30% |         -5.12% |         -1.10% |
| 513–4096     |   +10.70% |      -2.49% |    -1.89% |             -1.03% |      -0.13% |     +5.00% |         +3.34% |         +0.13% |         -0.62% |
| 8192–1048576 |   +27.41% |      -2.35% |    -0.42% |             -1.15% |      +0.26% |     +6.63% |         +6.82% |         +6.37% |         +6.74% |

[Complete CSV](visualizer.html#profile=linux-clang-reverse&workload=exact).
