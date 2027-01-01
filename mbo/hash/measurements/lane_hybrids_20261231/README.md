# Per-lane constant loading and multiplication-free lanes

Chart and CSV links open the corresponding viewer selection. Use its SVG/CSV export controls. Raw repetitions, assembly and runner logs remain local research evidence.

[Output-preserving comparisons](visualizer.html) · [Rejected hybrid measurements](screens-visualizer.html) · [Complete CPU-target registry](../hash_targets_20261231/README.md) · [Measured loop code](CODEGEN.md) · [Constant-load placement](LOAD_PLACEMENT.md)

## Implementations

- FamboNext6 retains six bulk lanes, four-window unrolling, seed preparation, medium dispatch, tail, reduction and finalization. Tembo5 retains five lanes, one-window iteration, lean short loads and its original multiplication reduction and finalization.
- Separate clone controls reproduce those kernels before changing any lane. Performance effects are compared with the matching clone; original entry points and both rapid facades remain measured controls.
- Constant-placement masks read the existing immutable external table in the last one, two, three, or all bulk lanes. Only the data-word XOR constants use this mask. Lane initialization, other bulk lanes, short/medium paths, tails and finalization retain literal constants. The external table is linked from a separate translation unit without LTO. No volatile access forces loads.
- Hybrid experiments replace the last one or two bulk-lane folded products with three add/rotate/XOR recurrences. The remaining lanes retain their existing multiplication. The existing MBO secret table, seed preparation, dispatch, lane reduction, tail and finalization remain unchanged. Each selected lane uses a compile-time rotation pair.

Source: [lane_experiments.h](../../experimental/lane_hybrids_20261231/lane_experiments.h). For a selected lane, `x` is the first input word XOR its existing secret, `y` is the second input word, and `s` is the prior state. Rotations are `a = (23 + 6 * lane) % 64` and `b = (41 + 4 * lane) % 64`; lane arithmetic is resolved at compile time. The unchanged baseline update is `MUM(x, y ^ s)`.

| Recurrence |                                     Selected-lane update |
| ---------- | -------------------------------------------------------: |
| A          |                                     `rotl(x + s, a) ^ y` |
| B          |                        `rotl(x ^ s, a) + rotl(y + s, b)` |
| C          | `r = y ^ rotl(s, b); (rotl(x + s, a) + r) ^ rotl(r, 17)` |

## Quality results

| Candidate   | Changed lanes | Recurrence |      Recorded quality |
| ----------- | ------------: | ---------: | --------------------: |
| `f6_arx_a1` |             1 |          A | FAIL focused TwoBytes |
| `f6_arx_a2` |             2 |          A | FAIL focused TwoBytes |
| `f6_arx_b1` |             1 |          B | FAIL focused TwoBytes |
| `f6_arx_b2` |             2 |          B | FAIL focused TwoBytes |
| `f6_arx_c1` |             1 |          C | FAIL focused TwoBytes |
| `f6_arx_c2` |             2 |          C | FAIL focused TwoBytes |
| `t5_arx_a1` |             1 |          A | FAIL focused TwoBytes |
| `t5_arx_a2` |             2 |          A | FAIL focused TwoBytes |
| `t5_arx_b1` |             1 |          B | FAIL focused TwoBytes |
| `t5_arx_b2` |             2 |          B | FAIL focused TwoBytes |
| `t5_arx_c1` |             1 |          C |          FAIL 182/188 |
| `t5_arx_c2` |             2 |          C |          FAIL 182/188 |

All twelve hybrids are rejected. Ten fail the focused checks. The two Tembo C variants pass those checks but each fails Sparse in the full actual-source run: 182/188. Their timings remain available to show the cost of these attempted replacements; they are not qualified alternatives. The original FamboNext6 and Tembo5 outputs remain unchanged and keep their existing qualification.

## Organization controls

The literal clone controls reproduce the original outputs while expressing the lane experiment through a separate implementation. Their own layout cost is measured before interpreting a load-policy change. Negative uses less CPU than the original entry measured in the same capture. Tables use best 7/11 means; Overall gives Exact (72 core lengths), Short and Web equal weight.

| Machine / compiler    |  CPU target | Optimization |             Clone |            Original | Exact CPU | Short CPU | Web CPU | Overall CPU |
| --------------------- | ----------: | -----------: | ----------------: | ------------------: | --------: | --------: | ------: | ----------: |
| M5 Pro / Clang 23.1.5 |  `apple-m1` |          -O2 | `f6_lane_control` |       `fambo_next6` |    +2.25% |    +7.27% |  +2.27% |      +3.90% |
| M5 Pro / Clang 23.1.5 |  `apple-m1` |          -O2 | `t5_lane_control` | `tembo5_lean_short` |    +0.72% |    +0.32% |  +1.16% |      +0.73% |
| M5 Pro / Clang 23.1.5 |  `apple-m1` |          -O3 | `f6_lane_control` |       `fambo_next6` |    +1.77% |    +8.45% |  +0.17% |      +3.40% |
| M5 Pro / Clang 23.1.5 |  `apple-m1` |          -O3 | `t5_lane_control` | `tembo5_lean_short` |    -0.12% |    +0.76% |  +1.39% |      +0.67% |
| M5 Pro / Clang 23.1.5 |  `apple-m5` |          -O2 | `f6_lane_control` |       `fambo_next6` |    +3.24% |    +7.50% |  +3.36% |      +4.68% |
| M5 Pro / Clang 23.1.5 |  `apple-m5` |          -O2 | `t5_lane_control` | `tembo5_lean_short` |    -0.41% |    -0.83% |  -0.10% |      -0.45% |
| M5 Pro / Clang 23.1.5 |  `apple-m5` |          -O3 | `f6_lane_control` |       `fambo_next6` |    +1.84% |    +7.22% |  +1.11% |      +3.35% |
| M5 Pro / Clang 23.1.5 |  `apple-m5` |          -O3 | `t5_lane_control` | `tembo5_lean_short` |    -0.00% |    +2.20% |  +0.68% |      +0.95% |
| Zen5 / GCC 15.2       | `x86-64-v1` |          -O2 | `f6_lane_control` |       `fambo_next6` |    -3.87% |    +3.84% |  +0.63% |      +0.15% |
| Zen5 / GCC 15.2       | `x86-64-v1` |          -O2 | `t5_lane_control` | `tembo5_lean_short` |    +4.35% |    -1.08% |  -2.36% |      +0.26% |
| Zen5 / GCC 15.2       | `x86-64-v1` |          -O3 | `f6_lane_control` |       `fambo_next6` |    -0.23% |    +3.57% |  +0.69% |      +1.33% |
| Zen5 / GCC 15.2       | `x86-64-v1` |          -O3 | `t5_lane_control` | `tembo5_lean_short` |    -0.06% |    -0.06% |  -0.19% |      -0.10% |
| Zen5 / GCC 15.2       | `x86-64-v2` |          -O2 | `f6_lane_control` |       `fambo_next6` |    -3.89% |    +3.87% |  +0.59% |      +0.14% |
| Zen5 / GCC 15.2       | `x86-64-v2` |          -O2 | `t5_lane_control` | `tembo5_lean_short` |    +4.23% |    -1.07% |  -2.20% |      +0.28% |
| Zen5 / GCC 15.2       | `x86-64-v2` |          -O3 | `f6_lane_control` |       `fambo_next6` |    -0.18% |    +3.56% |  +0.72% |      +1.35% |
| Zen5 / GCC 15.2       | `x86-64-v2` |          -O3 | `t5_lane_control` | `tembo5_lean_short` |    -0.07% |    -0.05% |  -0.12% |      -0.08% |
| Zen5 / GCC 15.2       | `x86-64-v3` |          -O2 | `f6_lane_control` |       `fambo_next6` |    -3.10% |    +5.02% |  +0.47% |      +0.74% |
| Zen5 / GCC 15.2       | `x86-64-v3` |          -O2 | `t5_lane_control` | `tembo5_lean_short` |    +4.36% |    -4.05% |  -2.90% |      -0.93% |
| Zen5 / GCC 15.2       | `x86-64-v3` |          -O3 | `f6_lane_control` |       `fambo_next6` |    -0.55% |    +4.09% |  +0.20% |      +1.23% |
| Zen5 / GCC 15.2       | `x86-64-v3` |          -O3 | `t5_lane_control` | `tembo5_lean_short` |    +0.05% |    +0.01% |  +0.07% |      +0.04% |
| Zen5 / GCC 15.2       | `x86-64-v4` |          -O2 | `f6_lane_control` |       `fambo_next6` |    -4.45% |    +4.57% |  +0.42% |      +0.11% |
| Zen5 / GCC 15.2       | `x86-64-v4` |          -O2 | `t5_lane_control` | `tembo5_lean_short` |    +4.46% |    -3.63% |  -4.77% |      -1.40% |
| Zen5 / GCC 15.2       | `x86-64-v4` |          -O3 | `f6_lane_control` |       `fambo_next6` |    +1.64% |    +7.46% |  +2.03% |      +3.68% |
| Zen5 / GCC 15.2       | `x86-64-v4` |          -O3 | `t5_lane_control` | `tembo5_lean_short` |    +0.07% |    +0.07% |  +0.05% |      +0.06% |
| Zen5 / Clang 23.1.7   | `x86-64-v1` |          -O2 | `f6_lane_control` |       `fambo_next6` |    +1.93% |    +2.88% |  +1.70% |      +2.17% |
| Zen5 / Clang 23.1.7   | `x86-64-v1` |          -O2 | `t5_lane_control` | `tembo5_lean_short` |    +5.21% |    -1.23% |  -2.17% |      +0.55% |
| Zen5 / Clang 23.1.7   | `x86-64-v1` |          -O3 | `f6_lane_control` |       `fambo_next6` |    -2.25% |    +3.45% |  +2.08% |      +1.06% |
| Zen5 / Clang 23.1.7   | `x86-64-v1` |          -O3 | `t5_lane_control` | `tembo5_lean_short` |    -4.00% |    +1.41% |  +2.26% |      -0.15% |
| Zen5 / Clang 23.1.7   | `x86-64-v2` |          -O2 | `f6_lane_control` |       `fambo_next6` |    +2.04% |    +3.20% |  +2.09% |      +2.44% |
| Zen5 / Clang 23.1.7   | `x86-64-v2` |          -O2 | `t5_lane_control` | `tembo5_lean_short` |    +1.79% |    +0.78% |  +1.96% |      +1.51% |
| Zen5 / Clang 23.1.7   | `x86-64-v2` |          -O3 | `f6_lane_control` |       `fambo_next6` |    -2.32% |    +3.62% |  +2.10% |      +1.10% |
| Zen5 / Clang 23.1.7   | `x86-64-v2` |          -O3 | `t5_lane_control` | `tembo5_lean_short` |    -3.90% |    +1.28% |  +2.18% |      -0.18% |
| Zen5 / Clang 23.1.7   | `x86-64-v3` |          -O2 | `f6_lane_control` |       `fambo_next6` |    -3.03% |    +4.19% |  +2.34% |      +1.12% |
| Zen5 / Clang 23.1.7   | `x86-64-v3` |          -O2 | `t5_lane_control` | `tembo5_lean_short` |    +0.37% |    -0.03% |  +0.06% |      +0.13% |
| Zen5 / Clang 23.1.7   | `x86-64-v3` |          -O3 | `f6_lane_control` |       `fambo_next6` |    +0.11% |    +4.02% |  +2.49% |      +2.19% |
| Zen5 / Clang 23.1.7   | `x86-64-v3` |          -O3 | `t5_lane_control` | `tembo5_lean_short` |    +2.04% |    +0.17% |  +0.13% |      +0.78% |
| Zen5 / Clang 23.1.7   | `x86-64-v4` |          -O2 | `f6_lane_control` |       `fambo_next6` |    +0.56% |    +2.16% |  +1.27% |      +1.33% |
| Zen5 / Clang 23.1.7   | `x86-64-v4` |          -O2 | `t5_lane_control` | `tembo5_lean_short` |    -0.10% |    +0.12% |  +0.08% |      +0.04% |
| Zen5 / Clang 23.1.7   | `x86-64-v4` |          -O3 | `f6_lane_control` |       `fambo_next6` |    +2.08% |    +2.17% |  +1.04% |      +1.76% |
| Zen5 / Clang 23.1.7   | `x86-64-v4` |          -O3 | `t5_lane_control` | `tembo5_lean_short` |    +4.42% |    +1.07% |  +0.15% |      +1.86% |

## Per-lane constant-placement measurements

CPU relative to each matching clone control; negative uses less CPU. Exact, Short and Web receive equal weight in Overall. Tables use the mean lowest seven of eleven CPU observations. Exact scores use the established 72 core lengths. The viewer also retains the additional boundary points and ranks the selected workload and range. The final column compares the load policy directly with the original FamboNext6 or lean-short Tembo5 entry in that same capture. This retains the clone organization cost. All selectable means and measured sizes remain in the viewer and CSVs. Source placement is not evidence that a load occurs there; the measured executables and disassembly establish generated behavior.

### FamboNext6

| Machine / compiler    |  CPU target | Optimization |  Implementation | Exact CPU | Short CPU | Web CPU | Overall vs clone | Overall vs original |
| --------------------- | ----------: | -----------: | --------------: | --------: | --------: | ------: | ---------------: | ------------------: |
| M5 Pro / Clang 23.1.5 |  `apple-m1` |          -O2 | `f6_load_last1` |    +0.25% |    -0.87% |  +0.10% |           -0.17% |              +3.72% |
| M5 Pro / Clang 23.1.5 |  `apple-m1` |          -O2 | `f6_load_last2` |    +1.08% |    -0.50% |  +0.02% |           +0.20% |              +4.11% |
| M5 Pro / Clang 23.1.5 |  `apple-m1` |          -O2 | `f6_load_last3` |    +0.08% |    +2.06% |  +0.86% |           +0.99% |              +4.94% |
| M5 Pro / Clang 23.1.5 |  `apple-m1` |          -O2 | `f6_load_last6` |    +0.50% |    +0.91% |  +0.24% |           +0.55% |              +4.48% |
| M5 Pro / Clang 23.1.5 |  `apple-m1` |          -O3 | `f6_load_last1` |    +0.05% |    -1.76% |  +0.28% |           -0.48% |              +2.90% |
| M5 Pro / Clang 23.1.5 |  `apple-m1` |          -O3 | `f6_load_last2` |    +0.49% |    -2.73% |  -0.99% |           -1.08% |              +2.28% |
| M5 Pro / Clang 23.1.5 |  `apple-m1` |          -O3 | `f6_load_last3` |    +0.71% |    -2.61% |  -0.58% |           -0.83% |              +2.54% |
| M5 Pro / Clang 23.1.5 |  `apple-m1` |          -O3 | `f6_load_last6` |    +0.80% |    -2.31% |  -0.48% |           -0.67% |              +2.71% |
| M5 Pro / Clang 23.1.5 |  `apple-m5` |          -O2 | `f6_load_last1` |    -0.06% |    -2.90% |  -1.57% |           -1.52% |              +3.09% |
| M5 Pro / Clang 23.1.5 |  `apple-m5` |          -O2 | `f6_load_last2` |    +1.26% |    +8.55% |  +1.77% |           +3.81% |              +8.67% |
| M5 Pro / Clang 23.1.5 |  `apple-m5` |          -O2 | `f6_load_last3` |    +0.78% |    +4.14% |  +0.69% |           +1.86% |              +6.62% |
| M5 Pro / Clang 23.1.5 |  `apple-m5` |          -O2 | `f6_load_last6` |    +0.86% |    -2.48% |  -1.20% |           -0.95% |              +3.69% |
| M5 Pro / Clang 23.1.5 |  `apple-m5` |          -O3 | `f6_load_last1` |    +0.11% |    -1.95% |  -1.23% |           -1.03% |              +2.29% |
| M5 Pro / Clang 23.1.5 |  `apple-m5` |          -O3 | `f6_load_last2` |    +0.85% |    -2.25% |  -0.96% |           -0.80% |              +2.53% |
| M5 Pro / Clang 23.1.5 |  `apple-m5` |          -O3 | `f6_load_last3` |    +0.07% |    +2.77% |  -0.58% |           +0.74% |              +4.12% |
| M5 Pro / Clang 23.1.5 |  `apple-m5` |          -O3 | `f6_load_last6` |    +1.10% |    -3.14% |  -0.78% |           -0.96% |              +2.36% |
| Zen5 / GCC 15.2       | `x86-64-v1` |          -O2 | `f6_load_last1` |    -3.05% |    -0.06% |  -0.07% |           -1.07% |              -0.92% |
| Zen5 / GCC 15.2       | `x86-64-v1` |          -O2 | `f6_load_last2` |    -3.80% |    +0.15% |  +0.02% |           -1.23% |              -1.08% |
| Zen5 / GCC 15.2       | `x86-64-v1` |          -O2 | `f6_load_last3` |    -2.42% |    +0.05% |  +0.01% |           -0.79% |              -0.64% |
| Zen5 / GCC 15.2       | `x86-64-v1` |          -O2 | `f6_load_last6` |    +0.04% |    +4.15% |  +2.90% |           +2.35% |              +2.50% |
| Zen5 / GCC 15.2       | `x86-64-v1` |          -O3 | `f6_load_last1` |    +2.07% |    +0.04% |  +0.04% |           +0.71% |              +2.06% |
| Zen5 / GCC 15.2       | `x86-64-v1` |          -O3 | `f6_load_last2` |    -0.51% |    -0.05% |  -0.09% |           -0.22% |              +1.11% |
| Zen5 / GCC 15.2       | `x86-64-v1` |          -O3 | `f6_load_last3` |    -1.39% |    +0.06% |  -0.15% |           -0.49% |              +0.83% |
| Zen5 / GCC 15.2       | `x86-64-v1` |          -O3 | `f6_load_last6` |    +2.81% |    +4.22% |  +2.85% |           +3.29% |              +4.67% |
| Zen5 / GCC 15.2       | `x86-64-v2` |          -O2 | `f6_load_last1` |    -3.06% |    -0.08% |  -0.01% |           -1.06% |              -0.92% |
| Zen5 / GCC 15.2       | `x86-64-v2` |          -O2 | `f6_load_last2` |    -3.85% |    +0.15% |  +0.09% |           -1.22% |              -1.08% |
| Zen5 / GCC 15.2       | `x86-64-v2` |          -O2 | `f6_load_last3` |    -2.48% |    +0.03% |  +0.03% |           -0.81% |              -0.67% |
| Zen5 / GCC 15.2       | `x86-64-v2` |          -O2 | `f6_load_last6` |    -0.04% |    +4.20% |  +2.88% |           +2.33% |              +2.47% |
| Zen5 / GCC 15.2       | `x86-64-v2` |          -O3 | `f6_load_last1` |    +2.06% |    +0.10% |  -0.01% |           +0.71% |              +2.07% |
| Zen5 / GCC 15.2       | `x86-64-v2` |          -O3 | `f6_load_last2` |    -0.58% |    +0.02% |  -0.11% |           -0.22% |              +1.12% |
| Zen5 / GCC 15.2       | `x86-64-v2` |          -O3 | `f6_load_last3` |    -1.29% |    +0.14% |  -0.09% |           -0.41% |              +0.93% |
| Zen5 / GCC 15.2       | `x86-64-v2` |          -O3 | `f6_load_last6` |    +2.65% |    +4.24% |  +2.95% |           +3.28% |              +4.67% |
| Zen5 / GCC 15.2       | `x86-64-v3` |          -O2 | `f6_load_last1` |    -0.75% |    -3.09% |  -1.59% |           -1.82% |              -1.09% |
| Zen5 / GCC 15.2       | `x86-64-v3` |          -O2 | `f6_load_last2` |    +0.35% |    -4.98% |  -2.66% |           -2.45% |              -1.73% |
| Zen5 / GCC 15.2       | `x86-64-v3` |          -O2 | `f6_load_last3` |    +1.03% |    -3.11% |  -1.59% |           -1.23% |              -0.50% |
| Zen5 / GCC 15.2       | `x86-64-v3` |          -O2 | `f6_load_last6` |    +0.32% |    +0.77% |  +1.37% |           +0.82% |              +1.57% |
| Zen5 / GCC 15.2       | `x86-64-v3` |          -O3 | `f6_load_last1` |    -0.06% |    -3.27% |  -1.78% |           -1.71% |              -0.50% |
| Zen5 / GCC 15.2       | `x86-64-v3` |          -O3 | `f6_load_last2` |    -0.66% |    -4.74% |  -2.35% |           -2.60% |              -1.40% |
| Zen5 / GCC 15.2       | `x86-64-v3` |          -O3 | `f6_load_last3` |    -4.62% |    -3.09% |  -1.47% |           -3.07% |              -1.88% |
| Zen5 / GCC 15.2       | `x86-64-v3` |          -O3 | `f6_load_last6` |    +0.15% |    +0.62% |  +1.23% |           +0.67% |              +1.90% |
| Zen5 / GCC 15.2       | `x86-64-v4` |          -O2 | `f6_load_last1` |    -2.70% |    +2.87% |  +3.94% |           +1.33% |              +1.44% |
| Zen5 / GCC 15.2       | `x86-64-v4` |          -O2 | `f6_load_last2` |    -5.47% |    +3.01% |  +4.22% |           +0.49% |              +0.60% |
| Zen5 / GCC 15.2       | `x86-64-v4` |          -O2 | `f6_load_last3` |    -1.67% |    +9.97% |  +8.66% |           +5.52% |              +5.64% |
| Zen5 / GCC 15.2       | `x86-64-v4` |          -O2 | `f6_load_last6` |    +0.75% |    +9.29% |  +9.73% |           +6.51% |              +6.62% |
| Zen5 / GCC 15.2       | `x86-64-v4` |          -O3 | `f6_load_last1` |    -6.03% |    -3.74% |  -1.04% |           -3.62% |              -0.08% |
| Zen5 / GCC 15.2       | `x86-64-v4` |          -O3 | `f6_load_last2` |    -6.05% |    -9.58% |  -7.73% |           -7.80% |              -4.41% |
| Zen5 / GCC 15.2       | `x86-64-v4` |          -O3 | `f6_load_last3` |    -7.88% |   -12.54% |  -7.94% |           -9.48% |              -6.15% |
| Zen5 / GCC 15.2       | `x86-64-v4` |          -O3 | `f6_load_last6` |    -3.39% |    -5.02% |  -1.80% |           -3.41% |              +0.14% |
| Zen5 / Clang 23.1.7   | `x86-64-v1` |          -O2 | `f6_load_last1` |    +2.08% |    +0.10% |  -0.77% |           +0.46% |              +2.64% |
| Zen5 / Clang 23.1.7   | `x86-64-v1` |          -O2 | `f6_load_last2` |    +0.55% |    -0.48% |  -1.29% |           -0.41% |              +1.75% |
| Zen5 / Clang 23.1.7   | `x86-64-v1` |          -O2 | `f6_load_last3` |    +1.25% |    -0.15% |  -0.32% |           +0.26% |              +2.43% |
| Zen5 / Clang 23.1.7   | `x86-64-v1` |          -O2 | `f6_load_last6` |    +0.54% |    -0.40% |  -0.47% |           -0.11% |              +2.05% |
| Zen5 / Clang 23.1.7   | `x86-64-v1` |          -O3 | `f6_load_last1` |    +0.34% |    +0.08% |  -0.93% |           -0.17% |              +0.89% |
| Zen5 / Clang 23.1.7   | `x86-64-v1` |          -O3 | `f6_load_last2` |    -0.99% |    -0.51% |  -1.46% |           -0.99% |              +0.07% |
| Zen5 / Clang 23.1.7   | `x86-64-v1` |          -O3 | `f6_load_last3` |    -0.23% |    -0.37% |  -0.89% |           -0.50% |              +0.56% |
| Zen5 / Clang 23.1.7   | `x86-64-v1` |          -O3 | `f6_load_last6` |    -0.46% |    -0.66% |  +0.16% |           -0.32% |              +0.74% |
| Zen5 / Clang 23.1.7   | `x86-64-v2` |          -O2 | `f6_load_last1` |    +0.33% |    +0.13% |  -0.96% |           -0.17% |              +2.27% |
| Zen5 / Clang 23.1.7   | `x86-64-v2` |          -O2 | `f6_load_last2` |    +2.13% |    -0.13% |  -1.22% |           +0.25% |              +2.70% |
| Zen5 / Clang 23.1.7   | `x86-64-v2` |          -O2 | `f6_load_last3` |    +1.43% |    -0.18% |  -0.61% |           +0.21% |              +2.66% |
| Zen5 / Clang 23.1.7   | `x86-64-v2` |          -O2 | `f6_load_last6` |    +0.73% |    -0.56% |  -0.65% |           -0.16% |              +2.28% |
| Zen5 / Clang 23.1.7   | `x86-64-v2` |          -O3 | `f6_load_last1` |    +0.81% |    -0.02% |  -1.04% |           -0.09% |              +1.01% |
| Zen5 / Clang 23.1.7   | `x86-64-v2` |          -O3 | `f6_load_last2` |    -0.92% |    -0.31% |  -1.38% |           -0.87% |              +0.22% |
| Zen5 / Clang 23.1.7   | `x86-64-v2` |          -O3 | `f6_load_last3` |    -0.01% |    -0.29% |  -0.80% |           -0.36% |              +0.73% |
| Zen5 / Clang 23.1.7   | `x86-64-v2` |          -O3 | `f6_load_last6` |    -0.34% |    -0.86% |  -0.79% |           -0.66% |              +0.43% |
| Zen5 / Clang 23.1.7   | `x86-64-v3` |          -O2 | `f6_load_last1` |    +1.28% |    -0.22% |  -1.58% |           -0.18% |              +0.94% |
| Zen5 / Clang 23.1.7   | `x86-64-v3` |          -O2 | `f6_load_last2` |    +1.56% |    -0.54% |  -1.76% |           -0.25% |              +0.86% |
| Zen5 / Clang 23.1.7   | `x86-64-v3` |          -O2 | `f6_load_last3` |    +1.08% |    -0.35% |  -1.16% |           -0.15% |              +0.97% |
| Zen5 / Clang 23.1.7   | `x86-64-v3` |          -O2 | `f6_load_last6` |    +2.99% |    -0.21% |  -0.54% |           +0.73% |              +1.86% |
| Zen5 / Clang 23.1.7   | `x86-64-v3` |          -O3 | `f6_load_last1` |    +1.52% |    -0.52% |  -1.73% |           -0.25% |              +1.94% |
| Zen5 / Clang 23.1.7   | `x86-64-v3` |          -O3 | `f6_load_last2` |    +1.31% |    -0.32% |  -1.54% |           -0.19% |              +2.00% |
| Zen5 / Clang 23.1.7   | `x86-64-v3` |          -O3 | `f6_load_last3` |    +1.39% |    -0.20% |  -0.99% |           +0.06% |              +2.26% |
| Zen5 / Clang 23.1.7   | `x86-64-v3` |          -O3 | `f6_load_last6` |    +1.98% |    -0.37% |  -0.63% |           +0.32% |              +2.52% |
| Zen5 / Clang 23.1.7   | `x86-64-v4` |          -O2 | `f6_load_last1` |    +0.79% |    -0.45% |  -0.62% |           -0.10% |              +1.23% |
| Zen5 / Clang 23.1.7   | `x86-64-v4` |          -O2 | `f6_load_last2` |    +0.42% |    -0.25% |  -0.62% |           -0.15% |              +1.18% |
| Zen5 / Clang 23.1.7   | `x86-64-v4` |          -O2 | `f6_load_last3` |    +0.84% |    +0.28% |  -0.25% |           +0.29% |              +1.62% |
| Zen5 / Clang 23.1.7   | `x86-64-v4` |          -O2 | `f6_load_last6` |    +0.83% |    -0.41% |  -0.14% |           +0.09% |              +1.42% |
| Zen5 / Clang 23.1.7   | `x86-64-v4` |          -O3 | `f6_load_last1` |    -0.48% |    -0.51% |  -0.64% |           -0.54% |              +1.21% |
| Zen5 / Clang 23.1.7   | `x86-64-v4` |          -O3 | `f6_load_last2` |    -1.36% |    -0.24% |  -0.65% |           -0.75% |              +0.99% |
| Zen5 / Clang 23.1.7   | `x86-64-v4` |          -O3 | `f6_load_last3` |    -0.56% |    +0.61% |  +0.03% |           +0.03% |              +1.79% |
| Zen5 / Clang 23.1.7   | `x86-64-v4` |          -O3 | `f6_load_last6` |    -1.27% |    -0.43% |  -0.15% |           -0.62% |              +1.13% |

### Tembo5

| Machine / compiler    |  CPU target | Optimization |  Implementation | Exact CPU | Short CPU | Web CPU | Overall vs clone | Overall vs original |
| --------------------- | ----------: | -----------: | --------------: | --------: | --------: | ------: | ---------------: | ------------------: |
| M5 Pro / Clang 23.1.5 |  `apple-m1` |          -O2 | `t5_load_last1` |    -0.71% |    -0.62% |  -1.11% |           -0.81% |              -0.09% |
| M5 Pro / Clang 23.1.5 |  `apple-m1` |          -O2 | `t5_load_last2` |    -1.73% |    +1.02% |  -0.95% |           -0.56% |              +0.17% |
| M5 Pro / Clang 23.1.5 |  `apple-m1` |          -O2 | `t5_load_last3` |    -1.59% |    +0.72% |  -0.67% |           -0.52% |              +0.21% |
| M5 Pro / Clang 23.1.5 |  `apple-m1` |          -O2 | `t5_load_last5` |    -0.75% |    +6.50% |  +0.67% |           +2.09% |              +2.84% |
| M5 Pro / Clang 23.1.5 |  `apple-m1` |          -O3 | `t5_load_last1` |    -0.31% |    -0.37% |  -0.51% |           -0.40% |              +0.27% |
| M5 Pro / Clang 23.1.5 |  `apple-m1` |          -O3 | `t5_load_last2` |    -0.85% |    +2.47% |  -0.69% |           +0.30% |              +0.97% |
| M5 Pro / Clang 23.1.5 |  `apple-m1` |          -O3 | `t5_load_last3` |    -1.42% |    +0.34% |  -1.35% |           -0.81% |              -0.14% |
| M5 Pro / Clang 23.1.5 |  `apple-m1` |          -O3 | `t5_load_last5` |    +1.97% |    -0.12% |  -1.48% |           +0.11% |              +0.79% |
| M5 Pro / Clang 23.1.5 |  `apple-m5` |          -O2 | `t5_load_last1` |    -1.97% |    -0.54% |  -0.79% |           -1.10% |              -1.54% |
| M5 Pro / Clang 23.1.5 |  `apple-m5` |          -O2 | `t5_load_last2` |    -1.62% |    +2.16% |  -0.61% |           -0.04% |              -0.48% |
| M5 Pro / Clang 23.1.5 |  `apple-m5` |          -O2 | `t5_load_last3` |    -1.65% |    +0.86% |  -0.43% |           -0.41% |              -0.85% |
| M5 Pro / Clang 23.1.5 |  `apple-m5` |          -O2 | `t5_load_last5` |    -1.07% |    +5.27% |  +4.26% |           +2.78% |              +2.32% |
| M5 Pro / Clang 23.1.5 |  `apple-m5` |          -O3 | `t5_load_last1` |    -1.63% |    -0.84% |  -0.42% |           -0.96% |              -0.02% |
| M5 Pro / Clang 23.1.5 |  `apple-m5` |          -O3 | `t5_load_last2` |    -1.78% |    +0.87% |  +0.22% |           -0.24% |              +0.72% |
| M5 Pro / Clang 23.1.5 |  `apple-m5` |          -O3 | `t5_load_last3` |    -1.96% |    +1.28% |  +0.13% |           -0.19% |              +0.76% |
| M5 Pro / Clang 23.1.5 |  `apple-m5` |          -O3 | `t5_load_last5` |    +1.17% |    +2.10% |  +0.09% |           +1.12% |              +2.08% |
| Zen5 / GCC 15.2       | `x86-64-v1` |          -O2 | `t5_load_last1` |    +0.99% |    +2.92% |  +4.63% |           +2.84% |              +3.10% |
| Zen5 / GCC 15.2       | `x86-64-v1` |          -O2 | `t5_load_last2` |    +0.88% |    +8.29% |  +6.68% |           +5.23% |              +5.51% |
| Zen5 / GCC 15.2       | `x86-64-v1` |          -O2 | `t5_load_last3` |    +3.17% |    +7.30% |  +6.90% |           +5.77% |              +6.05% |
| Zen5 / GCC 15.2       | `x86-64-v1` |          -O2 | `t5_load_last5` |   +11.62% |    +7.46% |  +7.51% |           +8.85% |              +9.13% |
| Zen5 / GCC 15.2       | `x86-64-v1` |          -O3 | `t5_load_last1` |    +0.96% |    +5.52% |  +4.95% |           +3.79% |              +3.69% |
| Zen5 / GCC 15.2       | `x86-64-v1` |          -O3 | `t5_load_last2` |    +4.51% |    +7.55% |  +5.85% |           +5.96% |              +5.86% |
| Zen5 / GCC 15.2       | `x86-64-v1` |          -O3 | `t5_load_last3` |    +5.62% |    +9.40% |  +7.70% |           +7.56% |              +7.45% |
| Zen5 / GCC 15.2       | `x86-64-v1` |          -O3 | `t5_load_last5` |    +2.72% |    +8.94% |  +8.54% |           +6.70% |              +6.59% |
| Zen5 / GCC 15.2       | `x86-64-v2` |          -O2 | `t5_load_last1` |    +1.12% |    +2.52% |  +4.57% |           +2.73% |              +3.02% |
| Zen5 / GCC 15.2       | `x86-64-v2` |          -O2 | `t5_load_last2` |    +0.99% |    +8.18% |  +6.62% |           +5.22% |              +5.51% |
| Zen5 / GCC 15.2       | `x86-64-v2` |          -O2 | `t5_load_last3` |    +3.30% |    +7.01% |  +6.88% |           +5.72% |              +6.01% |
| Zen5 / GCC 15.2       | `x86-64-v2` |          -O2 | `t5_load_last5` |   +11.73% |    +7.27% |  +7.49% |           +8.81% |              +9.11% |
| Zen5 / GCC 15.2       | `x86-64-v2` |          -O3 | `t5_load_last1` |    +0.98% |    +5.49% |  +5.02% |           +3.81% |              +3.73% |
| Zen5 / GCC 15.2       | `x86-64-v2` |          -O3 | `t5_load_last2` |    +4.44% |    +7.55% |  +5.83% |           +5.93% |              +5.85% |
| Zen5 / GCC 15.2       | `x86-64-v2` |          -O3 | `t5_load_last3` |    +5.58% |    +9.49% |  +7.71% |           +7.58% |              +7.49% |
| Zen5 / GCC 15.2       | `x86-64-v2` |          -O3 | `t5_load_last5` |    +2.67% |    +8.95% |  +8.50% |           +6.67% |              +6.58% |
| Zen5 / GCC 15.2       | `x86-64-v3` |          -O2 | `t5_load_last1` |    +1.21% |    +7.87% |  +5.05% |           +4.68% |              +3.70% |
| Zen5 / GCC 15.2       | `x86-64-v3` |          -O2 | `t5_load_last2` |    -0.72% |    +3.60% |  +0.27% |           +1.04% |              +0.09% |
| Zen5 / GCC 15.2       | `x86-64-v3` |          -O2 | `t5_load_last3` |    +1.62% |    +6.00% |  +2.37% |           +3.31% |              +2.35% |
| Zen5 / GCC 15.2       | `x86-64-v3` |          -O2 | `t5_load_last5` |    +9.58% |    +3.26% |  +2.76% |           +5.16% |              +4.17% |
| Zen5 / GCC 15.2       | `x86-64-v3` |          -O3 | `t5_load_last1` |    -1.34% |    +5.38% |  +3.93% |           +2.62% |              +2.66% |
| Zen5 / GCC 15.2       | `x86-64-v3` |          -O3 | `t5_load_last2` |    -0.79% |    +1.75% |  -1.61% |           -0.23% |              -0.19% |
| Zen5 / GCC 15.2       | `x86-64-v3` |          -O3 | `t5_load_last3` |    +4.20% |    +4.14% |  +0.28% |           +2.86% |              +2.90% |
| Zen5 / GCC 15.2       | `x86-64-v3` |          -O3 | `t5_load_last5` |    -0.01% |    +3.59% |  +1.11% |           +1.55% |              +1.59% |
| Zen5 / GCC 15.2       | `x86-64-v4` |          -O2 | `t5_load_last1` |    -2.25% |    +3.81% |  +5.47% |           +2.29% |              +0.86% |
| Zen5 / GCC 15.2       | `x86-64-v4` |          -O2 | `t5_load_last2` |    +0.75% |    +0.68% |  +1.32% |           +0.91% |              -0.50% |
| Zen5 / GCC 15.2       | `x86-64-v4` |          -O2 | `t5_load_last3` |    +3.42% |    +0.09% |  +2.20% |           +1.90% |              +0.47% |
| Zen5 / GCC 15.2       | `x86-64-v4` |          -O2 | `t5_load_last5` |   +17.09% |    +3.44% |  +5.27% |           +8.44% |              +6.92% |
| Zen5 / GCC 15.2       | `x86-64-v4` |          -O3 | `t5_load_last1` |    -0.02% |    +1.57% |  +0.78% |           +0.77% |              +0.83% |
| Zen5 / GCC 15.2       | `x86-64-v4` |          -O3 | `t5_load_last2` |    +3.81% |    -1.75% |  -2.68% |           -0.25% |              -0.18% |
| Zen5 / GCC 15.2       | `x86-64-v4` |          -O3 | `t5_load_last3` |    +5.59% |    -0.22% |  -2.02% |           +1.06% |              +1.13% |
| Zen5 / GCC 15.2       | `x86-64-v4` |          -O3 | `t5_load_last5` |    +8.38% |    +1.33% |  +0.03% |           +3.18% |              +3.25% |
| Zen5 / Clang 23.1.7   | `x86-64-v1` |          -O2 | `t5_load_last1` |    -2.73% |    +1.40% |  +3.70% |           +0.75% |              +1.31% |
| Zen5 / Clang 23.1.7   | `x86-64-v1` |          -O2 | `t5_load_last2` |    -3.73% |    +1.10% |  +3.85% |           +0.36% |              +0.91% |
| Zen5 / Clang 23.1.7   | `x86-64-v1` |          -O2 | `t5_load_last3` |    -1.50% |    +0.22% |  +2.46% |           +0.38% |              +0.93% |
| Zen5 / Clang 23.1.7   | `x86-64-v1` |          -O2 | `t5_load_last5` |    -2.42% |    +0.50% |  +1.70% |           -0.09% |              +0.46% |
| Zen5 / Clang 23.1.7   | `x86-64-v1` |          -O3 | `t5_load_last1` |    +0.52% |    -1.05% |  -1.59% |           -0.71% |              -0.86% |
| Zen5 / Clang 23.1.7   | `x86-64-v1` |          -O3 | `t5_load_last2` |    +2.84% |    -1.04% |  -1.34% |           +0.14% |              -0.01% |
| Zen5 / Clang 23.1.7   | `x86-64-v1` |          -O3 | `t5_load_last3` |    +1.06% |    -0.01% |  +0.80% |           +0.62% |              +0.47% |
| Zen5 / Clang 23.1.7   | `x86-64-v1` |          -O3 | `t5_load_last5` |    +1.99% |    -1.12% |  -0.82% |           +0.01% |              -0.14% |
| Zen5 / Clang 23.1.7   | `x86-64-v2` |          -O2 | `t5_load_last1` |    -0.75% |    +0.23% |  +0.51% |           -0.01% |              +1.50% |
| Zen5 / Clang 23.1.7   | `x86-64-v2` |          -O2 | `t5_load_last2` |    +0.02% |    +0.11% |  +0.51% |           +0.21% |              +1.73% |
| Zen5 / Clang 23.1.7   | `x86-64-v2` |          -O2 | `t5_load_last3` |    +0.11% |    -1.21% |  -1.08% |           -0.73% |              +0.77% |
| Zen5 / Clang 23.1.7   | `x86-64-v2` |          -O2 | `t5_load_last5` |    +5.11% |    -0.85% |  -0.56% |           +1.19% |              +2.72% |
| Zen5 / Clang 23.1.7   | `x86-64-v2` |          -O3 | `t5_load_last1` |    +0.58% |    -1.00% |  -1.61% |           -0.68% |              -0.86% |
| Zen5 / Clang 23.1.7   | `x86-64-v2` |          -O3 | `t5_load_last2` |    +2.90% |    -0.98% |  -1.30% |           +0.19% |              +0.00% |
| Zen5 / Clang 23.1.7   | `x86-64-v2` |          -O3 | `t5_load_last3` |    +1.16% |    -0.07% |  +0.69% |           +0.59% |              +0.41% |
| Zen5 / Clang 23.1.7   | `x86-64-v2` |          -O3 | `t5_load_last5` |    +2.03% |    -1.06% |  -0.69% |           +0.08% |              -0.10% |
| Zen5 / Clang 23.1.7   | `x86-64-v3` |          -O2 | `t5_load_last1` |    +0.64% |    +0.87% |  +0.73% |           +0.75% |              +0.88% |
| Zen5 / Clang 23.1.7   | `x86-64-v3` |          -O2 | `t5_load_last2` |    +1.20% |    +0.61% |  +0.81% |           +0.87% |              +1.01% |
| Zen5 / Clang 23.1.7   | `x86-64-v3` |          -O2 | `t5_load_last3` |    +1.08% |    -0.35% |  +0.93% |           +0.55% |              +0.68% |
| Zen5 / Clang 23.1.7   | `x86-64-v3` |          -O2 | `t5_load_last5` |    +1.69% |    -0.06% |  +1.46% |           +1.03% |              +1.16% |
| Zen5 / Clang 23.1.7   | `x86-64-v3` |          -O3 | `t5_load_last1` |    +0.74% |    -0.03% |  +0.48% |           +0.40% |              +1.18% |
| Zen5 / Clang 23.1.7   | `x86-64-v3` |          -O3 | `t5_load_last2` |    +1.64% |    +0.54% |  +0.82% |           +1.00% |              +1.78% |
| Zen5 / Clang 23.1.7   | `x86-64-v3` |          -O3 | `t5_load_last3` |    +1.90% |    +0.59% |  +1.24% |           +1.24% |              +2.03% |
| Zen5 / Clang 23.1.7   | `x86-64-v3` |          -O3 | `t5_load_last5` |    +0.33% |    +0.19% |  +1.56% |           +0.69% |              +1.47% |
| Zen5 / Clang 23.1.7   | `x86-64-v4` |          -O2 | `t5_load_last1` |    +2.04% |    +0.07% |  +0.69% |           +0.93% |              +0.97% |
| Zen5 / Clang 23.1.7   | `x86-64-v4` |          -O2 | `t5_load_last2` |    +2.19% |    -0.32% |  +0.84% |           +0.90% |              +0.93% |
| Zen5 / Clang 23.1.7   | `x86-64-v4` |          -O2 | `t5_load_last3` |    +1.05% |    +1.00% |  +1.32% |           +1.12% |              +1.16% |
| Zen5 / Clang 23.1.7   | `x86-64-v4` |          -O2 | `t5_load_last5` |    +2.30% |    +1.10% |  +1.64% |           +1.68% |              +1.71% |
| Zen5 / Clang 23.1.7   | `x86-64-v4` |          -O3 | `t5_load_last1` |    -4.97% |    -0.08% |  +0.85% |           -1.43% |              +0.41% |
| Zen5 / Clang 23.1.7   | `x86-64-v4` |          -O3 | `t5_load_last2` |    -4.72% |    -1.53% |  +0.59% |           -1.91% |              -0.08% |
| Zen5 / Clang 23.1.7   | `x86-64-v4` |          -O3 | `t5_load_last3` |    -4.62% |    -1.28% |  +0.88% |           -1.70% |              +0.13% |
| Zen5 / Clang 23.1.7   | `x86-64-v4` |          -O3 | `t5_load_last5` |    -2.69% |    -1.17% |  +1.02% |           -0.96% |              +0.89% |

## Protocol and correctness

- All twenty target/optimization/compiler configurations are measured for the nine controls and eight output-preserving load policies. Confirmation sizes include the 72 core lengths and additional dispatch/unroll boundaries, plus eighteen Short/Web mixtures.
- The twenty-nine-entry screen additionally measures all twelve rejected hybrids on both Apple targets and Linux v1/v4, at -O2 and -O3 with both Linux compilers. No winner is chosen across separate captures.
- Eleven randomized interleaved repetitions; 0.005 s minimum; seed 5381; C++23; exceptions disabled. CPU selects the lowest observations and throughput independently selects the highest. All observations remain archived.
- The timed-loop source converts owned `std::string` inputs to `std::string_view`. Actual loads, inlining and constant hoisting remain compiler decisions, recorded in the measured assembly.
- Differential probes check 787,008 inputs for each of 24 implementations in every requested configuration: all lengths 0–4096, sixteen alignments, four seeds, three byte patterns, plus large buffers through 1 MiB. Constant-loading variants and clone controls match existing outputs; hybrid outputs match across all compilers and targets. Standalone checks use twenty representative length/seed/alignment tuples per implementation.
- Actual-source quality uses pinned cached SMHasher3 revision `6ab4343396fbe0f7a1c7ac4f01d0eb9acffe4202`. Both-endian verification fingerprints, source snapshots, focused logs, full logs and return codes remain in `quality/`.
- Builds, probes, quality work and assembly extraction run outside each host’s timing intervals. Timings run serially. All M5 timings restart after the host became free; interrupted samples are excluded.
- Apache-2.0 applies to MBO candidates. The measured rapid reference retains its existing MIT license and notice. No reference implementation or constants are copied into these candidates. No production default or hash identity changes.

## Complete charts and CSVs

### Confirmation / M5 Pro / Clang 23.1.5 / apple-m1 / -O2

[FamboNext6 relative CPU](visualizer.html#profile=confirmation-macos-apple-m1-o2&workload=exact)

[Tembo5 relative CPU](visualizer.html#profile=confirmation-macos-apple-m1-o2&workload=exact)

[FamboNext6 bulk throughput](visualizer.html#profile=confirmation-macos-apple-m1-o2&workload=exact&minimum=8192&maximum=1048576) · [Tembo5 bulk throughput](visualizer.html#profile=confirmation-macos-apple-m1-o2&workload=exact&minimum=8192&maximum=1048576)

[confirmation-macos-apple-m1-o2-exact-00](visualizer.html#profile=confirmation-macos-apple-m1-o2&workload=exact) · [confirmation-macos-apple-m1-o2-short-00](visualizer.html#profile=confirmation-macos-apple-m1-o2&workload=short) · [confirmation-macos-apple-m1-o2-web-00](visualizer.html#profile=confirmation-macos-apple-m1-o2&workload=web)

### Confirmation / M5 Pro / Clang 23.1.5 / apple-m1 / -O3

[FamboNext6 relative CPU](visualizer.html#profile=confirmation-macos-apple-m1-o3&workload=exact)

[Tembo5 relative CPU](visualizer.html#profile=confirmation-macos-apple-m1-o3&workload=exact)

[FamboNext6 bulk throughput](visualizer.html#profile=confirmation-macos-apple-m1-o3&workload=exact&minimum=8192&maximum=1048576) · [Tembo5 bulk throughput](visualizer.html#profile=confirmation-macos-apple-m1-o3&workload=exact&minimum=8192&maximum=1048576)

[confirmation-macos-apple-m1-o3-exact-00](visualizer.html#profile=confirmation-macos-apple-m1-o3&workload=exact) · [confirmation-macos-apple-m1-o3-short-00](visualizer.html#profile=confirmation-macos-apple-m1-o3&workload=short) · [confirmation-macos-apple-m1-o3-web-00](visualizer.html#profile=confirmation-macos-apple-m1-o3&workload=web)

### Confirmation / M5 Pro / Clang 23.1.5 / apple-m5 / -O2

[FamboNext6 relative CPU](advanced.html#profile=confirmation-macos-apple-m5-o2&workload=exact)

[Tembo5 relative CPU](advanced.html#profile=confirmation-macos-apple-m5-o2&workload=exact)

[FamboNext6 bulk throughput](advanced.html#profile=confirmation-macos-apple-m5-o2&workload=exact&minimum=8192&maximum=1048576) · [Tembo5 bulk throughput](advanced.html#profile=confirmation-macos-apple-m5-o2&workload=exact&minimum=8192&maximum=1048576)

[confirmation-macos-apple-m5-o2-exact-00](advanced.html#profile=confirmation-macos-apple-m5-o2&workload=exact) · [confirmation-macos-apple-m5-o2-short-00](advanced.html#profile=confirmation-macos-apple-m5-o2&workload=short) · [confirmation-macos-apple-m5-o2-web-00](advanced.html#profile=confirmation-macos-apple-m5-o2&workload=web)

### Confirmation / M5 Pro / Clang 23.1.5 / apple-m5 / -O3

[FamboNext6 relative CPU](advanced.html#profile=confirmation-macos-apple-m5-o3&workload=exact)

[Tembo5 relative CPU](advanced.html#profile=confirmation-macos-apple-m5-o3&workload=exact)

[FamboNext6 bulk throughput](advanced.html#profile=confirmation-macos-apple-m5-o3&workload=exact&minimum=8192&maximum=1048576) · [Tembo5 bulk throughput](advanced.html#profile=confirmation-macos-apple-m5-o3&workload=exact&minimum=8192&maximum=1048576)

[confirmation-macos-apple-m5-o3-exact-00](advanced.html#profile=confirmation-macos-apple-m5-o3&workload=exact) · [confirmation-macos-apple-m5-o3-short-00](advanced.html#profile=confirmation-macos-apple-m5-o3&workload=short) · [confirmation-macos-apple-m5-o3-web-00](advanced.html#profile=confirmation-macos-apple-m5-o3&workload=web)

### Confirmation / Zen5 / GCC 15.2 / x86-64-v1 / -O2

[FamboNext6 relative CPU](visualizer.html#profile=confirmation-linux-gcc-x86-64-v1-o2&workload=exact)

[Tembo5 relative CPU](visualizer.html#profile=confirmation-linux-gcc-x86-64-v1-o2&workload=exact)

[FamboNext6 bulk throughput](visualizer.html#profile=confirmation-linux-gcc-x86-64-v1-o2&workload=exact&minimum=8192&maximum=1048576) · [Tembo5 bulk throughput](visualizer.html#profile=confirmation-linux-gcc-x86-64-v1-o2&workload=exact&minimum=8192&maximum=1048576)

[confirmation-linux-gcc-x86-64-v1-o2-exact-00](visualizer.html#profile=confirmation-linux-gcc-x86-64-v1-o2&workload=exact) · [confirmation-linux-gcc-x86-64-v1-o2-short-00](visualizer.html#profile=confirmation-linux-gcc-x86-64-v1-o2&workload=short) · [confirmation-linux-gcc-x86-64-v1-o2-web-00](visualizer.html#profile=confirmation-linux-gcc-x86-64-v1-o2&workload=web)

### Confirmation / Zen5 / GCC 15.2 / x86-64-v1 / -O3

[FamboNext6 relative CPU](visualizer.html#profile=confirmation-linux-gcc-x86-64-v1-o3&workload=exact)

[Tembo5 relative CPU](visualizer.html#profile=confirmation-linux-gcc-x86-64-v1-o3&workload=exact)

[FamboNext6 bulk throughput](visualizer.html#profile=confirmation-linux-gcc-x86-64-v1-o3&workload=exact&minimum=8192&maximum=1048576) · [Tembo5 bulk throughput](visualizer.html#profile=confirmation-linux-gcc-x86-64-v1-o3&workload=exact&minimum=8192&maximum=1048576)

[confirmation-linux-gcc-x86-64-v1-o3-exact-00](visualizer.html#profile=confirmation-linux-gcc-x86-64-v1-o3&workload=exact) · [confirmation-linux-gcc-x86-64-v1-o3-short-00](visualizer.html#profile=confirmation-linux-gcc-x86-64-v1-o3&workload=short) · [confirmation-linux-gcc-x86-64-v1-o3-web-00](visualizer.html#profile=confirmation-linux-gcc-x86-64-v1-o3&workload=web)

### Confirmation / Zen5 / GCC 15.2 / x86-64-v2 / -O2

[FamboNext6 relative CPU](advanced.html#profile=confirmation-linux-gcc-x86-64-v2-o2&workload=exact)

[Tembo5 relative CPU](advanced.html#profile=confirmation-linux-gcc-x86-64-v2-o2&workload=exact)

[FamboNext6 bulk throughput](advanced.html#profile=confirmation-linux-gcc-x86-64-v2-o2&workload=exact&minimum=8192&maximum=1048576) · [Tembo5 bulk throughput](advanced.html#profile=confirmation-linux-gcc-x86-64-v2-o2&workload=exact&minimum=8192&maximum=1048576)

[confirmation-linux-gcc-x86-64-v2-o2-exact-00](advanced.html#profile=confirmation-linux-gcc-x86-64-v2-o2&workload=exact) · [confirmation-linux-gcc-x86-64-v2-o2-short-00](advanced.html#profile=confirmation-linux-gcc-x86-64-v2-o2&workload=short) · [confirmation-linux-gcc-x86-64-v2-o2-web-00](advanced.html#profile=confirmation-linux-gcc-x86-64-v2-o2&workload=web)

### Confirmation / Zen5 / GCC 15.2 / x86-64-v2 / -O3

[FamboNext6 relative CPU](advanced.html#profile=confirmation-linux-gcc-x86-64-v2-o3&workload=exact)

[Tembo5 relative CPU](advanced.html#profile=confirmation-linux-gcc-x86-64-v2-o3&workload=exact)

[FamboNext6 bulk throughput](advanced.html#profile=confirmation-linux-gcc-x86-64-v2-o3&workload=exact&minimum=8192&maximum=1048576) · [Tembo5 bulk throughput](advanced.html#profile=confirmation-linux-gcc-x86-64-v2-o3&workload=exact&minimum=8192&maximum=1048576)

[confirmation-linux-gcc-x86-64-v2-o3-exact-00](advanced.html#profile=confirmation-linux-gcc-x86-64-v2-o3&workload=exact) · [confirmation-linux-gcc-x86-64-v2-o3-short-00](advanced.html#profile=confirmation-linux-gcc-x86-64-v2-o3&workload=short) · [confirmation-linux-gcc-x86-64-v2-o3-web-00](advanced.html#profile=confirmation-linux-gcc-x86-64-v2-o3&workload=web)

### Confirmation / Zen5 / GCC 15.2 / x86-64-v3 / -O2

[FamboNext6 relative CPU](v3.html#profile=confirmation-linux-gcc-x86-64-v3-o2&workload=exact)

[Tembo5 relative CPU](v3.html#profile=confirmation-linux-gcc-x86-64-v3-o2&workload=exact)

[FamboNext6 bulk throughput](v3.html#profile=confirmation-linux-gcc-x86-64-v3-o2&workload=exact&minimum=8192&maximum=1048576) · [Tembo5 bulk throughput](v3.html#profile=confirmation-linux-gcc-x86-64-v3-o2&workload=exact&minimum=8192&maximum=1048576)

[confirmation-linux-gcc-x86-64-v3-o2-exact-00](v3.html#profile=confirmation-linux-gcc-x86-64-v3-o2&workload=exact) · [confirmation-linux-gcc-x86-64-v3-o2-short-00](v3.html#profile=confirmation-linux-gcc-x86-64-v3-o2&workload=short) · [confirmation-linux-gcc-x86-64-v3-o2-web-00](v3.html#profile=confirmation-linux-gcc-x86-64-v3-o2&workload=web)

### Confirmation / Zen5 / GCC 15.2 / x86-64-v3 / -O3

[FamboNext6 relative CPU](v3.html#profile=confirmation-linux-gcc-x86-64-v3-o3&workload=exact)

[Tembo5 relative CPU](v3.html#profile=confirmation-linux-gcc-x86-64-v3-o3&workload=exact)

[FamboNext6 bulk throughput](v3.html#profile=confirmation-linux-gcc-x86-64-v3-o3&workload=exact&minimum=8192&maximum=1048576) · [Tembo5 bulk throughput](v3.html#profile=confirmation-linux-gcc-x86-64-v3-o3&workload=exact&minimum=8192&maximum=1048576)

[confirmation-linux-gcc-x86-64-v3-o3-exact-00](v3.html#profile=confirmation-linux-gcc-x86-64-v3-o3&workload=exact) · [confirmation-linux-gcc-x86-64-v3-o3-short-00](v3.html#profile=confirmation-linux-gcc-x86-64-v3-o3&workload=short) · [confirmation-linux-gcc-x86-64-v3-o3-web-00](v3.html#profile=confirmation-linux-gcc-x86-64-v3-o3&workload=web)

### Confirmation / Zen5 / GCC 15.2 / x86-64-v4 / -O2

[FamboNext6 relative CPU](v4.html#profile=confirmation-linux-gcc-x86-64-v4-o2&workload=exact)

[Tembo5 relative CPU](v4.html#profile=confirmation-linux-gcc-x86-64-v4-o2&workload=exact)

[FamboNext6 bulk throughput](v4.html#profile=confirmation-linux-gcc-x86-64-v4-o2&workload=exact&minimum=8192&maximum=1048576) · [Tembo5 bulk throughput](v4.html#profile=confirmation-linux-gcc-x86-64-v4-o2&workload=exact&minimum=8192&maximum=1048576)

[confirmation-linux-gcc-x86-64-v4-o2-exact-00](v4.html#profile=confirmation-linux-gcc-x86-64-v4-o2&workload=exact) · [confirmation-linux-gcc-x86-64-v4-o2-short-00](v4.html#profile=confirmation-linux-gcc-x86-64-v4-o2&workload=short) · [confirmation-linux-gcc-x86-64-v4-o2-web-00](v4.html#profile=confirmation-linux-gcc-x86-64-v4-o2&workload=web)

### Confirmation / Zen5 / GCC 15.2 / x86-64-v4 / -O3

[FamboNext6 relative CPU](v4.html#profile=confirmation-linux-gcc-x86-64-v4-o3&workload=exact)

[Tembo5 relative CPU](v4.html#profile=confirmation-linux-gcc-x86-64-v4-o3&workload=exact)

[FamboNext6 bulk throughput](v4.html#profile=confirmation-linux-gcc-x86-64-v4-o3&workload=exact&minimum=8192&maximum=1048576) · [Tembo5 bulk throughput](v4.html#profile=confirmation-linux-gcc-x86-64-v4-o3&workload=exact&minimum=8192&maximum=1048576)

[confirmation-linux-gcc-x86-64-v4-o3-exact-00](v4.html#profile=confirmation-linux-gcc-x86-64-v4-o3&workload=exact) · [confirmation-linux-gcc-x86-64-v4-o3-short-00](v4.html#profile=confirmation-linux-gcc-x86-64-v4-o3&workload=short) · [confirmation-linux-gcc-x86-64-v4-o3-web-00](v4.html#profile=confirmation-linux-gcc-x86-64-v4-o3&workload=web)

### Confirmation / Zen5 / Clang 23.1.7 / x86-64-v1 / -O2

[FamboNext6 relative CPU](visualizer.html#profile=confirmation-linux-clang-x86-64-v1-o2&workload=exact)

[Tembo5 relative CPU](visualizer.html#profile=confirmation-linux-clang-x86-64-v1-o2&workload=exact)

[FamboNext6 bulk throughput](visualizer.html#profile=confirmation-linux-clang-x86-64-v1-o2&workload=exact&minimum=8192&maximum=1048576) · [Tembo5 bulk throughput](visualizer.html#profile=confirmation-linux-clang-x86-64-v1-o2&workload=exact&minimum=8192&maximum=1048576)

[confirmation-linux-clang-x86-64-v1-o2-exact-00](visualizer.html#profile=confirmation-linux-clang-x86-64-v1-o2&workload=exact) · [confirmation-linux-clang-x86-64-v1-o2-short-00](visualizer.html#profile=confirmation-linux-clang-x86-64-v1-o2&workload=short) · [confirmation-linux-clang-x86-64-v1-o2-web-00](visualizer.html#profile=confirmation-linux-clang-x86-64-v1-o2&workload=web)

### Confirmation / Zen5 / Clang 23.1.7 / x86-64-v1 / -O3

[FamboNext6 relative CPU](visualizer.html#profile=confirmation-linux-clang-x86-64-v1-o3&workload=exact)

[Tembo5 relative CPU](visualizer.html#profile=confirmation-linux-clang-x86-64-v1-o3&workload=exact)

[FamboNext6 bulk throughput](visualizer.html#profile=confirmation-linux-clang-x86-64-v1-o3&workload=exact&minimum=8192&maximum=1048576) · [Tembo5 bulk throughput](visualizer.html#profile=confirmation-linux-clang-x86-64-v1-o3&workload=exact&minimum=8192&maximum=1048576)

[confirmation-linux-clang-x86-64-v1-o3-exact-00](visualizer.html#profile=confirmation-linux-clang-x86-64-v1-o3&workload=exact) · [confirmation-linux-clang-x86-64-v1-o3-short-00](visualizer.html#profile=confirmation-linux-clang-x86-64-v1-o3&workload=short) · [confirmation-linux-clang-x86-64-v1-o3-web-00](visualizer.html#profile=confirmation-linux-clang-x86-64-v1-o3&workload=web)

### Confirmation / Zen5 / Clang 23.1.7 / x86-64-v2 / -O2

[FamboNext6 relative CPU](advanced.html#profile=confirmation-linux-clang-x86-64-v2-o2&workload=exact)

[Tembo5 relative CPU](advanced.html#profile=confirmation-linux-clang-x86-64-v2-o2&workload=exact)

[FamboNext6 bulk throughput](advanced.html#profile=confirmation-linux-clang-x86-64-v2-o2&workload=exact&minimum=8192&maximum=1048576) · [Tembo5 bulk throughput](advanced.html#profile=confirmation-linux-clang-x86-64-v2-o2&workload=exact&minimum=8192&maximum=1048576)

[confirmation-linux-clang-x86-64-v2-o2-exact-00](advanced.html#profile=confirmation-linux-clang-x86-64-v2-o2&workload=exact) · [confirmation-linux-clang-x86-64-v2-o2-short-00](advanced.html#profile=confirmation-linux-clang-x86-64-v2-o2&workload=short) · [confirmation-linux-clang-x86-64-v2-o2-web-00](advanced.html#profile=confirmation-linux-clang-x86-64-v2-o2&workload=web)

### Confirmation / Zen5 / Clang 23.1.7 / x86-64-v2 / -O3

[FamboNext6 relative CPU](advanced.html#profile=confirmation-linux-clang-x86-64-v2-o3&workload=exact)

[Tembo5 relative CPU](advanced.html#profile=confirmation-linux-clang-x86-64-v2-o3&workload=exact)

[FamboNext6 bulk throughput](advanced.html#profile=confirmation-linux-clang-x86-64-v2-o3&workload=exact&minimum=8192&maximum=1048576) · [Tembo5 bulk throughput](advanced.html#profile=confirmation-linux-clang-x86-64-v2-o3&workload=exact&minimum=8192&maximum=1048576)

[confirmation-linux-clang-x86-64-v2-o3-exact-00](advanced.html#profile=confirmation-linux-clang-x86-64-v2-o3&workload=exact) · [confirmation-linux-clang-x86-64-v2-o3-short-00](advanced.html#profile=confirmation-linux-clang-x86-64-v2-o3&workload=short) · [confirmation-linux-clang-x86-64-v2-o3-web-00](advanced.html#profile=confirmation-linux-clang-x86-64-v2-o3&workload=web)

### Confirmation / Zen5 / Clang 23.1.7 / x86-64-v3 / -O2

[FamboNext6 relative CPU](v3.html#profile=confirmation-linux-clang-x86-64-v3-o2&workload=exact)

[Tembo5 relative CPU](v3.html#profile=confirmation-linux-clang-x86-64-v3-o2&workload=exact)

[FamboNext6 bulk throughput](v3.html#profile=confirmation-linux-clang-x86-64-v3-o2&workload=exact&minimum=8192&maximum=1048576) · [Tembo5 bulk throughput](v3.html#profile=confirmation-linux-clang-x86-64-v3-o2&workload=exact&minimum=8192&maximum=1048576)

[confirmation-linux-clang-x86-64-v3-o2-exact-00](v3.html#profile=confirmation-linux-clang-x86-64-v3-o2&workload=exact) · [confirmation-linux-clang-x86-64-v3-o2-short-00](v3.html#profile=confirmation-linux-clang-x86-64-v3-o2&workload=short) · [confirmation-linux-clang-x86-64-v3-o2-web-00](v3.html#profile=confirmation-linux-clang-x86-64-v3-o2&workload=web)

### Confirmation / Zen5 / Clang 23.1.7 / x86-64-v3 / -O3

[FamboNext6 relative CPU](v3.html#profile=confirmation-linux-clang-x86-64-v3-o3&workload=exact)

[Tembo5 relative CPU](v3.html#profile=confirmation-linux-clang-x86-64-v3-o3&workload=exact)

[FamboNext6 bulk throughput](v3.html#profile=confirmation-linux-clang-x86-64-v3-o3&workload=exact&minimum=8192&maximum=1048576) · [Tembo5 bulk throughput](v3.html#profile=confirmation-linux-clang-x86-64-v3-o3&workload=exact&minimum=8192&maximum=1048576)

[confirmation-linux-clang-x86-64-v3-o3-exact-00](v3.html#profile=confirmation-linux-clang-x86-64-v3-o3&workload=exact) · [confirmation-linux-clang-x86-64-v3-o3-short-00](v3.html#profile=confirmation-linux-clang-x86-64-v3-o3&workload=short) · [confirmation-linux-clang-x86-64-v3-o3-web-00](v3.html#profile=confirmation-linux-clang-x86-64-v3-o3&workload=web)

### Confirmation / Zen5 / Clang 23.1.7 / x86-64-v4 / -O2

[FamboNext6 relative CPU](v4.html#profile=confirmation-linux-clang-x86-64-v4-o2&workload=exact)

[Tembo5 relative CPU](v4.html#profile=confirmation-linux-clang-x86-64-v4-o2&workload=exact)

[FamboNext6 bulk throughput](v4.html#profile=confirmation-linux-clang-x86-64-v4-o2&workload=exact&minimum=8192&maximum=1048576) · [Tembo5 bulk throughput](v4.html#profile=confirmation-linux-clang-x86-64-v4-o2&workload=exact&minimum=8192&maximum=1048576)

[confirmation-linux-clang-x86-64-v4-o2-exact-00](v4.html#profile=confirmation-linux-clang-x86-64-v4-o2&workload=exact) · [confirmation-linux-clang-x86-64-v4-o2-short-00](v4.html#profile=confirmation-linux-clang-x86-64-v4-o2&workload=short) · [confirmation-linux-clang-x86-64-v4-o2-web-00](v4.html#profile=confirmation-linux-clang-x86-64-v4-o2&workload=web)

### Confirmation / Zen5 / Clang 23.1.7 / x86-64-v4 / -O3

[FamboNext6 relative CPU](v4.html#profile=confirmation-linux-clang-x86-64-v4-o3&workload=exact)

[Tembo5 relative CPU](v4.html#profile=confirmation-linux-clang-x86-64-v4-o3&workload=exact)

[FamboNext6 bulk throughput](v4.html#profile=confirmation-linux-clang-x86-64-v4-o3&workload=exact&minimum=8192&maximum=1048576) · [Tembo5 bulk throughput](v4.html#profile=confirmation-linux-clang-x86-64-v4-o3&workload=exact&minimum=8192&maximum=1048576)

[confirmation-linux-clang-x86-64-v4-o3-exact-00](v4.html#profile=confirmation-linux-clang-x86-64-v4-o3&workload=exact) · [confirmation-linux-clang-x86-64-v4-o3-short-00](v4.html#profile=confirmation-linux-clang-x86-64-v4-o3&workload=short) · [confirmation-linux-clang-x86-64-v4-o3-web-00](v4.html#profile=confirmation-linux-clang-x86-64-v4-o3&workload=web)

### Screen / M5 Pro / Clang 23.1.5 / apple-m1 / -O2

[FamboNext6 relative CPU](screens-visualizer.html#profile=screen-macos-apple-m1-o2&workload=exact)

[Tembo5 relative CPU](screens-visualizer.html#profile=screen-macos-apple-m1-o2&workload=exact)

[FamboNext6 bulk throughput](screens-visualizer.html#profile=screen-macos-apple-m1-o2&workload=exact&minimum=8192&maximum=1048576) · [Tembo5 bulk throughput](screens-visualizer.html#profile=screen-macos-apple-m1-o2&workload=exact&minimum=8192&maximum=1048576)

[screen-macos-apple-m1-o2-exact-00](screens-visualizer.html#profile=screen-macos-apple-m1-o2&workload=exact) · [screen-macos-apple-m1-o2-exact-01](screens-visualizer.html#profile=screen-macos-apple-m1-o2&workload=exact) · [screen-macos-apple-m1-o2-short-00](screens-visualizer.html#profile=screen-macos-apple-m1-o2&workload=short) · [screen-macos-apple-m1-o2-web-00](screens-visualizer.html#profile=screen-macos-apple-m1-o2&workload=web)

### Screen / M5 Pro / Clang 23.1.5 / apple-m1 / -O3

[FamboNext6 relative CPU](screens-visualizer.html#profile=screen-macos-apple-m1-o3&workload=exact)

[Tembo5 relative CPU](screens-visualizer.html#profile=screen-macos-apple-m1-o3&workload=exact)

[FamboNext6 bulk throughput](screens-visualizer.html#profile=screen-macos-apple-m1-o3&workload=exact&minimum=8192&maximum=1048576) · [Tembo5 bulk throughput](screens-visualizer.html#profile=screen-macos-apple-m1-o3&workload=exact&minimum=8192&maximum=1048576)

[screen-macos-apple-m1-o3-exact-00](screens-visualizer.html#profile=screen-macos-apple-m1-o3&workload=exact) · [screen-macos-apple-m1-o3-exact-01](screens-visualizer.html#profile=screen-macos-apple-m1-o3&workload=exact) · [screen-macos-apple-m1-o3-short-00](screens-visualizer.html#profile=screen-macos-apple-m1-o3&workload=short) · [screen-macos-apple-m1-o3-web-00](screens-visualizer.html#profile=screen-macos-apple-m1-o3&workload=web)

### Screen / M5 Pro / Clang 23.1.5 / apple-m5 / -O2

[FamboNext6 relative CPU](screens-advanced.html#profile=screen-macos-apple-m5-o2&workload=exact)

[Tembo5 relative CPU](screens-advanced.html#profile=screen-macos-apple-m5-o2&workload=exact)

[FamboNext6 bulk throughput](screens-advanced.html#profile=screen-macos-apple-m5-o2&workload=exact&minimum=8192&maximum=1048576) · [Tembo5 bulk throughput](screens-advanced.html#profile=screen-macos-apple-m5-o2&workload=exact&minimum=8192&maximum=1048576)

[screen-macos-apple-m5-o2-exact-00](screens-advanced.html#profile=screen-macos-apple-m5-o2&workload=exact) · [screen-macos-apple-m5-o2-exact-01](screens-advanced.html#profile=screen-macos-apple-m5-o2&workload=exact) · [screen-macos-apple-m5-o2-short-00](screens-advanced.html#profile=screen-macos-apple-m5-o2&workload=short) · [screen-macos-apple-m5-o2-web-00](screens-advanced.html#profile=screen-macos-apple-m5-o2&workload=web)

### Screen / M5 Pro / Clang 23.1.5 / apple-m5 / -O3

[FamboNext6 relative CPU](screens-advanced.html#profile=screen-macos-apple-m5-o3&workload=exact)

[Tembo5 relative CPU](screens-advanced.html#profile=screen-macos-apple-m5-o3&workload=exact)

[FamboNext6 bulk throughput](screens-advanced.html#profile=screen-macos-apple-m5-o3&workload=exact&minimum=8192&maximum=1048576) · [Tembo5 bulk throughput](screens-advanced.html#profile=screen-macos-apple-m5-o3&workload=exact&minimum=8192&maximum=1048576)

[screen-macos-apple-m5-o3-exact-00](screens-advanced.html#profile=screen-macos-apple-m5-o3&workload=exact) · [screen-macos-apple-m5-o3-exact-01](screens-advanced.html#profile=screen-macos-apple-m5-o3&workload=exact) · [screen-macos-apple-m5-o3-short-00](screens-advanced.html#profile=screen-macos-apple-m5-o3&workload=short) · [screen-macos-apple-m5-o3-web-00](screens-advanced.html#profile=screen-macos-apple-m5-o3&workload=web)

### Screen / Zen5 / GCC 15.2 / x86-64-v1 / -O2

[FamboNext6 relative CPU](screens-visualizer.html#profile=screen-linux-gcc-x86-64-v1-o2&workload=exact)

[Tembo5 relative CPU](screens-visualizer.html#profile=screen-linux-gcc-x86-64-v1-o2&workload=exact)

[FamboNext6 bulk throughput](screens-visualizer.html#profile=screen-linux-gcc-x86-64-v1-o2&workload=exact&minimum=8192&maximum=1048576) · [Tembo5 bulk throughput](screens-visualizer.html#profile=screen-linux-gcc-x86-64-v1-o2&workload=exact&minimum=8192&maximum=1048576)

[screen-linux-gcc-x86-64-v1-o2-exact-00](screens-visualizer.html#profile=screen-linux-gcc-x86-64-v1-o2&workload=exact) · [screen-linux-gcc-x86-64-v1-o2-exact-01](screens-visualizer.html#profile=screen-linux-gcc-x86-64-v1-o2&workload=exact) · [screen-linux-gcc-x86-64-v1-o2-short-00](screens-visualizer.html#profile=screen-linux-gcc-x86-64-v1-o2&workload=short) · [screen-linux-gcc-x86-64-v1-o2-web-00](screens-visualizer.html#profile=screen-linux-gcc-x86-64-v1-o2&workload=web)

### Screen / Zen5 / GCC 15.2 / x86-64-v1 / -O3

[FamboNext6 relative CPU](screens-visualizer.html#profile=screen-linux-gcc-x86-64-v1-o3&workload=exact)

[Tembo5 relative CPU](screens-visualizer.html#profile=screen-linux-gcc-x86-64-v1-o3&workload=exact)

[FamboNext6 bulk throughput](screens-visualizer.html#profile=screen-linux-gcc-x86-64-v1-o3&workload=exact&minimum=8192&maximum=1048576) · [Tembo5 bulk throughput](screens-visualizer.html#profile=screen-linux-gcc-x86-64-v1-o3&workload=exact&minimum=8192&maximum=1048576)

[screen-linux-gcc-x86-64-v1-o3-exact-00](screens-visualizer.html#profile=screen-linux-gcc-x86-64-v1-o3&workload=exact) · [screen-linux-gcc-x86-64-v1-o3-exact-01](screens-visualizer.html#profile=screen-linux-gcc-x86-64-v1-o3&workload=exact) · [screen-linux-gcc-x86-64-v1-o3-short-00](screens-visualizer.html#profile=screen-linux-gcc-x86-64-v1-o3&workload=short) · [screen-linux-gcc-x86-64-v1-o3-web-00](screens-visualizer.html#profile=screen-linux-gcc-x86-64-v1-o3&workload=web)

### Screen / Zen5 / GCC 15.2 / x86-64-v4 / -O2

[FamboNext6 relative CPU](screens-v4.html#profile=screen-linux-gcc-x86-64-v4-o2&workload=exact)

[Tembo5 relative CPU](screens-v4.html#profile=screen-linux-gcc-x86-64-v4-o2&workload=exact)

[FamboNext6 bulk throughput](screens-v4.html#profile=screen-linux-gcc-x86-64-v4-o2&workload=exact&minimum=8192&maximum=1048576) · [Tembo5 bulk throughput](screens-v4.html#profile=screen-linux-gcc-x86-64-v4-o2&workload=exact&minimum=8192&maximum=1048576)

[screen-linux-gcc-x86-64-v4-o2-exact-00](screens-v4.html#profile=screen-linux-gcc-x86-64-v4-o2&workload=exact) · [screen-linux-gcc-x86-64-v4-o2-exact-01](screens-v4.html#profile=screen-linux-gcc-x86-64-v4-o2&workload=exact) · [screen-linux-gcc-x86-64-v4-o2-short-00](screens-v4.html#profile=screen-linux-gcc-x86-64-v4-o2&workload=short) · [screen-linux-gcc-x86-64-v4-o2-web-00](screens-v4.html#profile=screen-linux-gcc-x86-64-v4-o2&workload=web)

### Screen / Zen5 / GCC 15.2 / x86-64-v4 / -O3

[FamboNext6 relative CPU](screens-v4.html#profile=screen-linux-gcc-x86-64-v4-o3&workload=exact)

[Tembo5 relative CPU](screens-v4.html#profile=screen-linux-gcc-x86-64-v4-o3&workload=exact)

[FamboNext6 bulk throughput](screens-v4.html#profile=screen-linux-gcc-x86-64-v4-o3&workload=exact&minimum=8192&maximum=1048576) · [Tembo5 bulk throughput](screens-v4.html#profile=screen-linux-gcc-x86-64-v4-o3&workload=exact&minimum=8192&maximum=1048576)

[screen-linux-gcc-x86-64-v4-o3-exact-00](screens-v4.html#profile=screen-linux-gcc-x86-64-v4-o3&workload=exact) · [screen-linux-gcc-x86-64-v4-o3-exact-01](screens-v4.html#profile=screen-linux-gcc-x86-64-v4-o3&workload=exact) · [screen-linux-gcc-x86-64-v4-o3-short-00](screens-v4.html#profile=screen-linux-gcc-x86-64-v4-o3&workload=short) · [screen-linux-gcc-x86-64-v4-o3-web-00](screens-v4.html#profile=screen-linux-gcc-x86-64-v4-o3&workload=web)

### Screen / Zen5 / Clang 23.1.7 / x86-64-v1 / -O2

[FamboNext6 relative CPU](screens-visualizer.html#profile=screen-linux-clang-x86-64-v1-o2&workload=exact)

[Tembo5 relative CPU](screens-visualizer.html#profile=screen-linux-clang-x86-64-v1-o2&workload=exact)

[FamboNext6 bulk throughput](screens-visualizer.html#profile=screen-linux-clang-x86-64-v1-o2&workload=exact&minimum=8192&maximum=1048576) · [Tembo5 bulk throughput](screens-visualizer.html#profile=screen-linux-clang-x86-64-v1-o2&workload=exact&minimum=8192&maximum=1048576)

[screen-linux-clang-x86-64-v1-o2-exact-00](screens-visualizer.html#profile=screen-linux-clang-x86-64-v1-o2&workload=exact) · [screen-linux-clang-x86-64-v1-o2-exact-01](screens-visualizer.html#profile=screen-linux-clang-x86-64-v1-o2&workload=exact) · [screen-linux-clang-x86-64-v1-o2-short-00](screens-visualizer.html#profile=screen-linux-clang-x86-64-v1-o2&workload=short) · [screen-linux-clang-x86-64-v1-o2-web-00](screens-visualizer.html#profile=screen-linux-clang-x86-64-v1-o2&workload=web)

### Screen / Zen5 / Clang 23.1.7 / x86-64-v1 / -O3

[FamboNext6 relative CPU](screens-visualizer.html#profile=screen-linux-clang-x86-64-v1-o3&workload=exact)

[Tembo5 relative CPU](screens-visualizer.html#profile=screen-linux-clang-x86-64-v1-o3&workload=exact)

[FamboNext6 bulk throughput](screens-visualizer.html#profile=screen-linux-clang-x86-64-v1-o3&workload=exact&minimum=8192&maximum=1048576) · [Tembo5 bulk throughput](screens-visualizer.html#profile=screen-linux-clang-x86-64-v1-o3&workload=exact&minimum=8192&maximum=1048576)

[screen-linux-clang-x86-64-v1-o3-exact-00](screens-visualizer.html#profile=screen-linux-clang-x86-64-v1-o3&workload=exact) · [screen-linux-clang-x86-64-v1-o3-exact-01](screens-visualizer.html#profile=screen-linux-clang-x86-64-v1-o3&workload=exact) · [screen-linux-clang-x86-64-v1-o3-short-00](screens-visualizer.html#profile=screen-linux-clang-x86-64-v1-o3&workload=short) · [screen-linux-clang-x86-64-v1-o3-web-00](screens-visualizer.html#profile=screen-linux-clang-x86-64-v1-o3&workload=web)

### Screen / Zen5 / Clang 23.1.7 / x86-64-v4 / -O2

[FamboNext6 relative CPU](screens-v4.html#profile=screen-linux-clang-x86-64-v4-o2&workload=exact)

[Tembo5 relative CPU](screens-v4.html#profile=screen-linux-clang-x86-64-v4-o2&workload=exact)

[FamboNext6 bulk throughput](screens-v4.html#profile=screen-linux-clang-x86-64-v4-o2&workload=exact&minimum=8192&maximum=1048576) · [Tembo5 bulk throughput](screens-v4.html#profile=screen-linux-clang-x86-64-v4-o2&workload=exact&minimum=8192&maximum=1048576)

[screen-linux-clang-x86-64-v4-o2-exact-00](screens-v4.html#profile=screen-linux-clang-x86-64-v4-o2&workload=exact) · [screen-linux-clang-x86-64-v4-o2-exact-01](screens-v4.html#profile=screen-linux-clang-x86-64-v4-o2&workload=exact) · [screen-linux-clang-x86-64-v4-o2-short-00](screens-v4.html#profile=screen-linux-clang-x86-64-v4-o2&workload=short) · [screen-linux-clang-x86-64-v4-o2-web-00](screens-v4.html#profile=screen-linux-clang-x86-64-v4-o2&workload=web)

### Screen / Zen5 / Clang 23.1.7 / x86-64-v4 / -O3

[FamboNext6 relative CPU](screens-v4.html#profile=screen-linux-clang-x86-64-v4-o3&workload=exact)

[Tembo5 relative CPU](screens-v4.html#profile=screen-linux-clang-x86-64-v4-o3&workload=exact)

[FamboNext6 bulk throughput](screens-v4.html#profile=screen-linux-clang-x86-64-v4-o3&workload=exact&minimum=8192&maximum=1048576) · [Tembo5 bulk throughput](screens-v4.html#profile=screen-linux-clang-x86-64-v4-o3&workload=exact&minimum=8192&maximum=1048576)

[screen-linux-clang-x86-64-v4-o3-exact-00](screens-v4.html#profile=screen-linux-clang-x86-64-v4-o3&workload=exact) · [screen-linux-clang-x86-64-v4-o3-exact-01](screens-v4.html#profile=screen-linux-clang-x86-64-v4-o3&workload=exact) · [screen-linux-clang-x86-64-v4-o3-short-00](screens-v4.html#profile=screen-linux-clang-x86-64-v4-o3&workload=short) · [screen-linux-clang-x86-64-v4-o3-web-00](screens-v4.html#profile=screen-linux-clang-x86-64-v4-o3&workload=web)
