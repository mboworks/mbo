# Fresh eleven-sample hash measurements

Chart and CSV links open the corresponding viewer selection. Use its SVG/CSV export controls. Raw repetitions, assembly and runner logs remain local research evidence.

[Complete registry viewer](visualizer.html) · [Constant-placement viewer](constants.html) · [Preconstructed string-view viewer](views.html)

## Findings

At -O2, Next6 and Next7 use less aggregate CPU than forced-inline rapid on all three registry profiles under all six summaries. This does not make either faster at every exact length. The caller profile changes the gaps substantially; constant placement produces smaller, compiler-dependent effects.

| Implementation      | Optimization | M5 Pro / Clang 23.1.5 | Zen5 / GCC 15.2 | Zen5 / Clang 23.1.7 |
| ------------------- | -----------: | --------------------: | --------------: | ------------------: |
| `fambo_api`         |          -O2 |                +5.19% |          -3.17% |              -3.67% |
| `fambo_api`         |          -O3 |                +5.72% |          -2.48% |              -3.98% |
| `fambo_next5_u1`    |          -O2 |                +2.86% |          -9.53% |              -5.45% |
| `fambo_next5_u1`    |          -O3 |                +2.69% |          -9.42% |              -5.37% |
| `fambo_next5_u4`    |          -O2 |                +0.06% |          -8.05% |              -3.72% |
| `fambo_next5_u4`    |          -O3 |                -0.05% |          -6.84% |              -3.71% |
| `fambo_next6`       |          -O2 |                -1.21% |          -6.32% |              -3.79% |
| `fambo_next6`       |          -O3 |                -0.82% |          -6.63% |              -5.39% |
| `fambo_next7`       |          -O2 |                -1.36% |          -4.81% |              -0.43% |
| `fambo_next7`       |          -O3 |                -1.43% |          -5.43% |              -1.03% |
| `tembo5_inline`     |          -O2 |                +4.28% |          -7.76% |              -5.92% |
| `tembo5_inline`     |          -O3 |                +4.46% |          -7.30% |              -5.44% |
| `tembo5_lean_short` |          -O2 |                +2.72% |          -9.87% |              -5.38% |
| `tembo5_lean_short` |          -O3 |                +3.72% |          -8.22% |              -5.08% |

Values are provisional best-7/11 aggregate CPU relative to forced-inline rapid; negative uses less CPU. Exact, Short and Web receive equal weight. The complete estimator and length-range tables follow.

Next6 on M5, separated by workload. Exact uses all 72 core lengths through 1 MiB; Short and Web each use their nine mixtures. The viewer ranks the selected workload and range, not this combined score.

| Optimization | Exact CPU | Short CPU | Web CPU | Overall CPU |
| ------------ | --------: | --------: | ------: | ----------: |
| -O2          |    +0.60% |    -3.55% |  -0.61% |      -1.21% |
| -O3          |    +1.26% |    -3.42% |  -0.25% |      -0.82% |

At -O2, literal entry locals show a small Fambo improvement across the measured profiles, but external-table placement has no common win. Tembo5 entry-local results change direction with caller and compiler. The [constant-loading breakdown](CONSTANT_LOADS.md) records the actual placement, repeated loads and stack accesses in the measured assembly. No public implementation or default changes.

## Measurement protocol

- M5 Pro / Clang 23.1.5; Zen5 / GCC 15.2 and Clang 23.1.7. Cached toolchains; generic `-O2` and `-O3`; Google Benchmark 1.10.0; exceptions disabled; constant seed 5381. Application translation units use matched -O2 and -O3; the cached benchmark library is identical.
- Eleven repetitions for every case, with randomized interleaving across the complete benchmark registry. The minimum per-repetition duration remains 0.005 s. Increasing nine to eleven increases timed sampling by 22.2%; calibration, process setup and archival affect elapsed time separately.
- Best 7/11 is provisional. CPU uses the mean lowest seven CPU observations; throughput uses the mean highest seven throughput observations. The viewer selects average best 3/5/7/9 or all 11. The tables also retain the median. The sensitivity table uses best 3/11, 5/11, 7/11, 9/11, mean 11/11 and median 11/11 from the same raw samples. CPU and throughput can select different repetitions.
- All eleven observations remain archived. Prime sample counts are a scheduling choice, not a statistical guarantee. This is a performance experiment; no confidence interval or significance claim is inferred from selecting the fastest observations.
- Google Benchmark shuffles using `std::random_device` and `std::mt19937`; version 1.10.0 exposes no shuffle seed. Output groups repetitions by case; it does not preserve a global execution trace or paired round structure. Commands, compiler and binary fingerprints, source snapshots and timestamps are retained per capture.
- Builds, differential checks and browser checks finish before timing on each host. Captures run serially; code-generation extraction follows the final timed run. Historical 3/9 captures retain their original policy and remain separate.

## Fresh registry results

Aggregate CPU relative to forced-inline rapid. Negative uses less CPU. Each comparison uses entries measured together. Exact, Short and Web receive equal weight; exact uses the established 72 core sizes through 1 MiB. Machine/compiler profiles stay separate.

### Workload scores

The viewer ranks the displayed workload and lengths. The overall column below instead gives Exact, Short and Web equal weight. A candidate can lose Exact on M5 and still win that combined score. These summaries use best 7/11; the viewer selector applies the chosen mean to every curve and its baseline.

| Profile                     |      Implementation | Exact CPU | Short CPU | Web CPU | Overall CPU |
| --------------------------- | ------------------: | --------: | --------: | ------: | ----------: |
| M5 Pro / Clang 23.1.5 / -O2 |         `fambo_api` |   +13.29% |    +1.71% |  +1.01% |      +5.19% |
| M5 Pro / Clang 23.1.5 / -O2 |      `fambo_inline` |   +13.16% |    +1.65% |  +1.31% |      +5.23% |
| M5 Pro / Clang 23.1.5 / -O2 |    `fambo_next5_u1` |    +6.48% |    +0.24% |  +1.95% |      +2.86% |
| M5 Pro / Clang 23.1.5 / -O2 |    `fambo_next5_u4` |    +4.52% |    -3.46% |  -0.73% |      +0.06% |
| M5 Pro / Clang 23.1.5 / -O2 |       `fambo_next6` |    +0.60% |    -3.55% |  -0.61% |      -1.21% |
| M5 Pro / Clang 23.1.5 / -O2 |       `fambo_next7` |    -0.10% |    -3.49% |  -0.46% |      -1.36% |
| M5 Pro / Clang 23.1.5 / -O2 |     `tembo5_inline` |    +9.83% |    +2.30% |  +0.93% |      +4.28% |
| M5 Pro / Clang 23.1.5 / -O2 | `tembo5_lean_short` |    +7.03% |    +0.00% |  +1.25% |      +2.72% |
| Zen5 / GCC 15.2 / -O2       |         `fambo_api` |    -3.18% |    -6.21% |  -0.01% |      -3.17% |
| Zen5 / GCC 15.2 / -O2       |      `fambo_inline` |    -3.18% |    -6.26% |  +0.04% |      -3.17% |
| Zen5 / GCC 15.2 / -O2       |    `fambo_next5_u1` |   -10.75% |   -11.62% |  -6.12% |      -9.53% |
| Zen5 / GCC 15.2 / -O2       |    `fambo_next5_u4` |    -7.59% |   -10.96% |  -5.51% |      -8.05% |
| Zen5 / GCC 15.2 / -O2       |       `fambo_next6` |    -4.19% |   -10.25% |  -4.40% |      -6.32% |
| Zen5 / GCC 15.2 / -O2       |       `fambo_next7` |    +0.18% |   -10.96% |  -3.30% |      -4.81% |
| Zen5 / GCC 15.2 / -O2       |     `tembo5_inline` |    -6.38% |   -10.36% |  -6.47% |      -7.76% |
| Zen5 / GCC 15.2 / -O2       | `tembo5_lean_short` |    -9.59% |   -12.97% |  -6.95% |      -9.87% |
| Zen5 / Clang 23.1.7 / -O2   |         `fambo_api` |    +5.12% |    -8.70% |  -6.86% |      -3.67% |
| Zen5 / Clang 23.1.7 / -O2   |      `fambo_inline` |    +5.27% |   -10.35% |  -8.55% |      -4.79% |
| Zen5 / Clang 23.1.7 / -O2   |    `fambo_next5_u1` |    -0.95% |    -8.92% |  -6.31% |      -5.45% |
| Zen5 / Clang 23.1.7 / -O2   |    `fambo_next5_u4` |    +0.80% |    -7.40% |  -4.37% |      -3.72% |
| Zen5 / Clang 23.1.7 / -O2   |       `fambo_next6` |    +3.30% |    -9.21% |  -5.05% |      -3.79% |
| Zen5 / Clang 23.1.7 / -O2   |       `fambo_next7` |    +4.52% |    -5.40% |  -0.15% |      -0.43% |
| Zen5 / Clang 23.1.7 / -O2   |     `tembo5_inline` |    +1.18% |   -10.33% |  -8.21% |      -5.92% |
| Zen5 / Clang 23.1.7 / -O2   | `tembo5_lean_short` |    +0.54% |   -10.16% |  -6.19% |      -5.38% |
| M5 Pro / Clang 23.1.5 / -O3 |         `fambo_api` |   +13.92% |    +1.74% |  +1.95% |      +5.72% |
| M5 Pro / Clang 23.1.5 / -O3 |      `fambo_inline` |   +13.47% |   +15.23% |  +5.87% |     +11.45% |
| M5 Pro / Clang 23.1.5 / -O3 |    `fambo_next5_u1` |    +5.82% |    +0.56% |  +1.76% |      +2.69% |
| M5 Pro / Clang 23.1.5 / -O3 |    `fambo_next5_u4` |    +3.95% |    -3.47% |  -0.49% |      -0.05% |
| M5 Pro / Clang 23.1.5 / -O3 |       `fambo_next6` |    +1.26% |    -3.42% |  -0.25% |      -0.82% |
| M5 Pro / Clang 23.1.5 / -O3 |       `fambo_next7` |    -0.51% |    -3.53% |  -0.20% |      -1.43% |
| M5 Pro / Clang 23.1.5 / -O3 |     `tembo5_inline` |    +8.88% |    +2.76% |  +1.89% |      +4.46% |
| M5 Pro / Clang 23.1.5 / -O3 | `tembo5_lean_short` |    +7.16% |    +1.58% |  +2.49% |      +3.72% |
| Zen5 / GCC 15.2 / -O3       |         `fambo_api` |    -1.81% |    -4.10% |  -1.52% |      -2.48% |
| Zen5 / GCC 15.2 / -O3       |      `fambo_inline` |    -1.87% |    -3.94% |  -1.46% |      -2.43% |
| Zen5 / GCC 15.2 / -O3       |    `fambo_next5_u1` |   -10.91% |    -9.63% |  -7.69% |      -9.42% |
| Zen5 / GCC 15.2 / -O3       |    `fambo_next5_u4` |    -5.21% |    -8.25% |  -7.02% |      -6.84% |
| Zen5 / GCC 15.2 / -O3       |       `fambo_next6` |    -5.27% |    -8.81% |  -5.77% |      -6.63% |
| Zen5 / GCC 15.2 / -O3       |       `fambo_next7` |    -2.61% |    -8.82% |  -4.75% |      -5.43% |
| Zen5 / GCC 15.2 / -O3       |     `tembo5_inline` |    -5.60% |    -8.27% |  -8.01% |      -7.30% |
| Zen5 / GCC 15.2 / -O3       | `tembo5_lean_short` |    -5.81% |   -10.81% |  -7.98% |      -8.22% |
| Zen5 / Clang 23.1.7 / -O3   |         `fambo_api` |    +8.08% |   -10.38% |  -8.61% |      -3.98% |
| Zen5 / Clang 23.1.7 / -O3   |      `fambo_inline` |    +3.35% |   -10.31% |  -8.62% |      -5.38% |
| Zen5 / Clang 23.1.7 / -O3   |    `fambo_next5_u1` |    +0.19% |    -9.20% |  -6.87% |      -5.37% |
| Zen5 / Clang 23.1.7 / -O3   |    `fambo_next5_u4` |    +0.82% |    -7.37% |  -4.40% |      -3.71% |
| Zen5 / Clang 23.1.7 / -O3   |       `fambo_next6` |    -1.78% |    -9.01% |  -5.24% |      -5.39% |
| Zen5 / Clang 23.1.7 / -O3   |       `fambo_next7` |    +2.79% |    -5.55% |  -0.14% |      -1.03% |
| Zen5 / Clang 23.1.7 / -O3   |     `tembo5_inline` |    +2.19% |    -9.97% |  -8.10% |      -5.44% |
| Zen5 / Clang 23.1.7 / -O3   | `tembo5_lean_short` |    +1.96% |   -10.37% |  -6.43% |      -5.08% |

### Optimization change

CPU at -O3 relative to the same algorithm at -O2, using best 7/11 and the same overall weighting. Negative uses less CPU. Optimization levels are separate captures; these cross-capture changes can include run noise. Algorithm-versus-rapid scores compare entries timed in the same executable.

| Implementation      | M5 Pro / Clang 23.1.5 | Zen5 / GCC 15.2 | Zen5 / Clang 23.1.7 |
| ------------------- | --------------------: | --------------: | ------------------: |
| `fambo_api`         |                +0.50% |          +0.46% |              -0.32% |
| `fambo_inline`      |                +5.90% |          +0.52% |              -0.62% |
| `fambo_next5_u1`    |                -0.17% |          -0.12% |              +0.09% |
| `fambo_next5_u4`    |                -0.12% |          +1.07% |              +0.02% |
| `fambo_next6`       |                +0.38% |          -0.57% |              -1.66% |
| `fambo_next7`       |                -0.07% |          -0.89% |              -0.59% |
| `rapid_inline`      |                -0.01% |          -0.24% |              +0.01% |
| `tembo5_inline`     |                +0.17% |          +0.25% |              +0.52% |
| `tembo5_lean_short` |                +0.96% |          +1.58% |              +0.32% |

### Averaging sensitivity

| Profile                     |      Implementation | Best 3/11 | Best 5/11 | Best 7/11 | Best 9/11 | Mean 11/11 | Median 11/11 |
| --------------------------- | ------------------: | --------: | --------: | --------: | --------: | ---------: | -----------: |
| M5 Pro / Clang 23.1.5 / -O2 |         `fambo_api` |    +4.71% |    +4.99% |    +5.19% |    +5.35% |     +5.52% |       +5.61% |
| M5 Pro / Clang 23.1.5 / -O2 |      `fambo_inline` |    +4.50% |    +4.91% |    +5.23% |    +5.46% |     +5.75% |       +5.88% |
| M5 Pro / Clang 23.1.5 / -O2 |    `fambo_next5_u1` |    +2.54% |    +2.71% |    +2.86% |    +2.93% |     +3.02% |       +3.18% |
| M5 Pro / Clang 23.1.5 / -O2 |    `fambo_next5_u4` |    +0.12% |    +0.11% |    +0.06% |    +0.03% |     +0.05% |       -0.06% |
| M5 Pro / Clang 23.1.5 / -O2 |       `fambo_next6` |    -1.16% |    -1.21% |    -1.21% |    -1.18% |     -1.00% |       -1.23% |
| M5 Pro / Clang 23.1.5 / -O2 |       `fambo_next7` |    -1.25% |    -1.34% |    -1.36% |    -1.39% |     -1.39% |       -1.43% |
| M5 Pro / Clang 23.1.5 / -O2 |     `tembo5_inline` |    +3.66% |    +4.08% |    +4.28% |    +4.42% |     +4.66% |       +4.73% |
| M5 Pro / Clang 23.1.5 / -O2 | `tembo5_lean_short` |    +1.95% |    +2.38% |    +2.72% |    +2.93% |     +3.17% |       +3.48% |
| Zen5 / GCC 15.2 / -O2       |         `fambo_api` |    -3.20% |    -3.17% |    -3.17% |    -3.16% |     -3.09% |       -3.14% |
| Zen5 / GCC 15.2 / -O2       |      `fambo_inline` |    -3.19% |    -3.17% |    -3.17% |    -3.17% |     -3.15% |       -3.16% |
| Zen5 / GCC 15.2 / -O2       |    `fambo_next5_u1` |    -9.54% |    -9.52% |    -9.53% |    -9.53% |     -9.52% |       -9.52% |
| Zen5 / GCC 15.2 / -O2       |    `fambo_next5_u4` |    -8.01% |    -8.02% |    -8.05% |    -8.07% |     -8.08% |       -8.10% |
| Zen5 / GCC 15.2 / -O2       |       `fambo_next6` |    -6.32% |    -6.32% |    -6.32% |    -6.34% |     -6.36% |       -6.32% |
| Zen5 / GCC 15.2 / -O2       |       `fambo_next7` |    -4.81% |    -4.81% |    -4.81% |    -4.82% |     -4.79% |       -4.81% |
| Zen5 / GCC 15.2 / -O2       |     `tembo5_inline` |    -7.75% |    -7.74% |    -7.76% |    -7.77% |     -7.76% |       -7.78% |
| Zen5 / GCC 15.2 / -O2       | `tembo5_lean_short` |    -9.85% |    -9.85% |    -9.87% |    -9.89% |     -9.91% |       -9.89% |
| Zen5 / Clang 23.1.7 / -O2   |         `fambo_api` |    -3.68% |    -3.68% |    -3.67% |    -3.66% |     -3.71% |       -3.66% |
| Zen5 / Clang 23.1.7 / -O2   |      `fambo_inline` |    -4.78% |    -4.79% |    -4.79% |    -4.79% |     -4.81% |       -4.79% |
| Zen5 / Clang 23.1.7 / -O2   |    `fambo_next5_u1` |    -5.45% |    -5.45% |    -5.45% |    -5.45% |     -5.50% |       -5.45% |
| Zen5 / Clang 23.1.7 / -O2   |    `fambo_next5_u4` |    -3.70% |    -3.71% |    -3.72% |    -3.71% |     -3.77% |       -3.75% |
| Zen5 / Clang 23.1.7 / -O2   |       `fambo_next6` |    -3.78% |    -3.79% |    -3.79% |    -3.79% |     -3.85% |       -3.82% |
| Zen5 / Clang 23.1.7 / -O2   |       `fambo_next7` |    -0.40% |    -0.41% |    -0.43% |    -0.43% |     -0.50% |       -0.46% |
| Zen5 / Clang 23.1.7 / -O2   |     `tembo5_inline` |    -5.91% |    -5.92% |    -5.92% |    -5.92% |     -5.99% |       -5.94% |
| Zen5 / Clang 23.1.7 / -O2   | `tembo5_lean_short` |    -5.38% |    -5.38% |    -5.38% |    -5.38% |     -5.42% |       -5.39% |
| M5 Pro / Clang 23.1.5 / -O3 |         `fambo_api` |    +5.06% |    +5.46% |    +5.72% |    +5.84% |     +5.94% |       +6.34% |
| M5 Pro / Clang 23.1.5 / -O3 |      `fambo_inline` |   +10.40% |   +11.06% |   +11.45% |   +11.75% |    +12.05% |      +12.37% |
| M5 Pro / Clang 23.1.5 / -O3 |    `fambo_next5_u1` |    +2.04% |    +2.42% |    +2.69% |    +2.82% |     +2.94% |       +3.36% |
| M5 Pro / Clang 23.1.5 / -O3 |    `fambo_next5_u4` |    -0.07% |    -0.06% |    -0.05% |    -0.08% |     -0.06% |       +0.03% |
| M5 Pro / Clang 23.1.5 / -O3 |       `fambo_next6` |    -0.82% |    -0.81% |    -0.82% |    -0.87% |     -0.85% |       -0.76% |
| M5 Pro / Clang 23.1.5 / -O3 |       `fambo_next7` |    -1.40% |    -1.41% |    -1.43% |    -1.47% |     -1.40% |       -1.40% |
| M5 Pro / Clang 23.1.5 / -O3 |     `tembo5_inline` |    +3.71% |    +4.15% |    +4.46% |    +4.65% |     +4.88% |       +5.19% |
| M5 Pro / Clang 23.1.5 / -O3 | `tembo5_lean_short` |    +3.29% |    +3.57% |    +3.72% |    +3.79% |     +3.91% |       +4.15% |
| Zen5 / GCC 15.2 / -O3       |         `fambo_api` |    -2.47% |    -2.48% |    -2.48% |    -2.49% |     -2.49% |       -2.51% |
| Zen5 / GCC 15.2 / -O3       |      `fambo_inline` |    -2.42% |    -2.42% |    -2.43% |    -2.44% |     -2.44% |       -2.45% |
| Zen5 / GCC 15.2 / -O3       |    `fambo_next5_u1` |    -9.44% |    -9.43% |    -9.42% |    -9.41% |     -9.35% |       -9.42% |
| Zen5 / GCC 15.2 / -O3       |    `fambo_next5_u4` |    -6.83% |    -6.83% |    -6.84% |    -6.82% |     -6.80% |       -6.86% |
| Zen5 / GCC 15.2 / -O3       |       `fambo_next6` |    -6.60% |    -6.62% |    -6.63% |    -6.63% |     -6.62% |       -6.66% |
| Zen5 / GCC 15.2 / -O3       |       `fambo_next7` |    -5.39% |    -5.41% |    -5.43% |    -5.44% |     -5.45% |       -5.47% |
| Zen5 / GCC 15.2 / -O3       |     `tembo5_inline` |    -7.33% |    -7.31% |    -7.30% |    -7.28% |     -7.26% |       -7.30% |
| Zen5 / GCC 15.2 / -O3       | `tembo5_lean_short` |    -8.21% |    -8.22% |    -8.22% |    -8.22% |     -8.19% |       -8.25% |
| Zen5 / Clang 23.1.7 / -O3   |         `fambo_api` |    -3.98% |    -3.98% |    -3.98% |    -3.99% |     -3.99% |       -3.97% |
| Zen5 / Clang 23.1.7 / -O3   |      `fambo_inline` |    -5.39% |    -5.39% |    -5.38% |    -5.38% |     -5.40% |       -5.37% |
| Zen5 / Clang 23.1.7 / -O3   |    `fambo_next5_u1` |    -5.40% |    -5.38% |    -5.37% |    -5.37% |     -5.38% |       -5.35% |
| Zen5 / Clang 23.1.7 / -O3   |    `fambo_next5_u4` |    -3.72% |    -3.72% |    -3.71% |    -3.70% |     -3.73% |       -3.69% |
| Zen5 / Clang 23.1.7 / -O3   |       `fambo_next6` |    -5.41% |    -5.40% |    -5.39% |    -5.39% |     -5.41% |       -5.37% |
| Zen5 / Clang 23.1.7 / -O3   |       `fambo_next7` |    -1.02% |    -1.03% |    -1.03% |    -1.03% |     -1.06% |       -1.01% |
| Zen5 / Clang 23.1.7 / -O3   |     `tembo5_inline` |    -5.46% |    -5.46% |    -5.44% |    -5.42% |     -5.42% |       -5.40% |
| Zen5 / Clang 23.1.7 / -O3   | `tembo5_lean_short` |    -5.08% |    -5.08% |    -5.08% |    -5.08% |     -5.09% |       -5.08% |

CPU by exact-length range, relative to forced-inline rapid, using the provisional best 7/11 estimator and core lengths. These ranges retain local losses that an overall aggregate can hide.

| Profile                     |      Implementation |  1–16 B | 17–32 B | 33–64 B | 65–512 B | 513–4096 B | 8 KiB–1 MiB |
| --------------------------- | ------------------: | ------: | ------: | ------: | -------: | ---------: | ----------: |
| M5 Pro / Clang 23.1.5 / -O2 |         `fambo_api` |  +7.88% |  -0.26% |  +0.30% |   +7.52% |    +29.03% |     +51.08% |
| M5 Pro / Clang 23.1.5 / -O2 |      `fambo_inline` |  +6.80% |  -2.70% |  +0.56% |   +8.54% |    +30.13% |     +51.14% |
| M5 Pro / Clang 23.1.5 / -O2 |    `fambo_next5_u1` |  -1.23% |  +0.29% |  +4.30% |   +4.10% |    +14.05% |     +26.05% |
| M5 Pro / Clang 23.1.5 / -O2 |    `fambo_next5_u4` |  -6.84% |  -0.74% |  +3.36% |   +4.74% |    +11.24% |     +24.26% |
| M5 Pro / Clang 23.1.5 / -O2 |       `fambo_next6` |  -7.00% |  -1.41% |  +2.62% |   +2.95% |     +1.50% |      +8.27% |
| M5 Pro / Clang 23.1.5 / -O2 |       `fambo_next7` |  -7.02% |  +0.76% |  +5.25% |   +4.03% |     -1.51% |      -1.31% |
| M5 Pro / Clang 23.1.5 / -O2 |     `tembo5_inline` | +12.18% |  -0.93% |  -0.93% |   +9.51% |    +15.31% |     +25.72% |
| M5 Pro / Clang 23.1.5 / -O2 | `tembo5_lean_short` |  -0.61% |  -0.90% |  -1.03% |   +9.02% |    +14.66% |     +25.70% |
| Zen5 / GCC 15.2 / -O2       |         `fambo_api` | -13.91% | -10.58% |  -7.69% |   +3.51% |     +1.51% |     +10.36% |
| Zen5 / GCC 15.2 / -O2       |      `fambo_inline` | -13.92% | -10.69% |  -7.80% |   +3.55% |     +1.55% |     +10.60% |
| Zen5 / GCC 15.2 / -O2       |    `fambo_next5_u1` | -21.09% |  -8.60% |  -7.33% |   -9.70% |     -6.85% |      -6.41% |
| Zen5 / GCC 15.2 / -O2       |    `fambo_next5_u4` | -14.47% |  -3.82% |  -2.25% |   -4.45% |     -7.83% |     -12.01% |
| Zen5 / GCC 15.2 / -O2       |       `fambo_next6` |  -9.63% |  -3.73% |  -2.11% |   -0.45% |     -3.54% |      -6.61% |
| Zen5 / GCC 15.2 / -O2       |       `fambo_next7` |  +0.97% |  -4.05% |  -2.23% |   +1.10% |     +2.34% |      +1.40% |
| Zen5 / GCC 15.2 / -O2       |     `tembo5_inline` |  -7.63% | -12.98% |  -9.28% |   -1.70% |     -3.62% |      -7.00% |
| Zen5 / GCC 15.2 / -O2       | `tembo5_lean_short` | -22.62% | -13.23% |  -9.22% |   -1.82% |     -3.49% |      -7.11% |
| Zen5 / Clang 23.1.7 / -O2   |         `fambo_api` |  +3.60% |  +2.96% |  -4.44% |   -0.20% |    +10.77% |     +27.14% |
| Zen5 / Clang 23.1.7 / -O2   |      `fambo_inline` |  +4.32% |  +2.93% |  -4.47% |   -0.23% |    +10.80% |     +27.41% |
| Zen5 / Clang 23.1.7 / -O2   |    `fambo_next5_u1` |  -2.33% |  +2.56% |  -2.16% |   -5.08% |     +0.21% |      +6.41% |
| Zen5 / Clang 23.1.7 / -O2   |    `fambo_next5_u4` |  -4.66% |  +5.35% |  +3.10% |   -0.09% |     -0.47% |      +6.70% |
| Zen5 / Clang 23.1.7 / -O2   |       `fambo_next6` | +20.84% |  +3.02% |  +0.73% |   -0.90% |     -2.44% |      -2.33% |
| Zen5 / Clang 23.1.7 / -O2   |       `fambo_next7` | +15.42% |  +3.03% |  +3.87% |   +2.73% |     +0.28% |      +0.19% |
| Zen5 / Clang 23.1.7 / -O2   |     `tembo5_inline` |  +0.82% |  -5.58% |  -4.21% |   +3.08% |     +4.95% |      +6.64% |
| Zen5 / Clang 23.1.7 / -O2   | `tembo5_lean_short` |  -2.29% |  -5.46% |  -4.05% |   +2.92% |     +4.88% |      +6.52% |
| M5 Pro / Clang 23.1.5 / -O3 |         `fambo_api` | +10.07% |  -2.83% |  +1.74% |   +8.40% |    +30.13% |     +51.00% |
| M5 Pro / Clang 23.1.5 / -O3 |      `fambo_inline` |  +7.99% |  -2.42% |  +0.23% |   +8.54% |    +30.59% |     +51.04% |
| M5 Pro / Clang 23.1.5 / -O3 |    `fambo_next5_u1` |  -2.55% |  +1.60% |  +3.69% |   +2.63% |    +13.49% |     +25.80% |
| M5 Pro / Clang 23.1.5 / -O3 |    `fambo_next5_u4` |  -7.12% |  -1.74% |  +4.37% |   +3.17% |    +10.78% |     +23.99% |
| M5 Pro / Clang 23.1.5 / -O3 |       `fambo_next6` |  -6.84% |  -1.77% |  +4.16% |   +4.86% |     +1.74% |      +8.18% |
| M5 Pro / Clang 23.1.5 / -O3 |       `fambo_next7` |  -7.03% |  -1.53% |  +3.59% |   +4.74% |     -1.73% |      -1.45% |
| M5 Pro / Clang 23.1.5 / -O3 |     `tembo5_inline` | +10.41% |  -3.72% |  -0.38% |   +8.56% |    +15.32% |     +25.60% |
| M5 Pro / Clang 23.1.5 / -O3 | `tembo5_lean_short` |  -0.80% |  -2.30% |  +0.50% |   +9.23% |    +15.35% |     +25.81% |
| Zen5 / GCC 15.2 / -O3       |         `fambo_api` | -13.29% |  -1.83% |  -7.91% |   +3.37% |     +1.59% |     +10.62% |
| Zen5 / GCC 15.2 / -O3       |      `fambo_inline` | -13.43% |  -1.88% |  -8.00% |   +3.34% |     +1.59% |     +10.52% |
| Zen5 / GCC 15.2 / -O3       |    `fambo_next5_u1` | -22.43% |  -8.58% |  -6.67% |   -9.54% |     -6.78% |      -6.35% |
| Zen5 / GCC 15.2 / -O3       |    `fambo_next5_u4` |  -3.02% |  -3.71% |  -2.16% |   -4.41% |     -7.53% |     -11.99% |
| Zen5 / GCC 15.2 / -O3       |       `fambo_next6` | -14.54% |  -3.71% |  -2.32% |   -0.45% |     -3.55% |      -6.74% |
| Zen5 / GCC 15.2 / -O3       |       `fambo_next7` | -13.76% |  -1.81% |  -2.33% |   +0.89% |     +2.21% |      +1.53% |
| Zen5 / GCC 15.2 / -O3       |     `tembo5_inline` |  -3.49% | -13.25% |  -9.46% |   -1.64% |     -3.49% |      -6.99% |
| Zen5 / GCC 15.2 / -O3       | `tembo5_lean_short` |  -4.42% | -13.20% |  -9.37% |   -1.78% |     -3.50% |      -7.13% |
| Zen5 / Clang 23.1.7 / -O3   |         `fambo_api` | +25.07% |  -5.33% |  -4.33% |   -0.02% |    +11.97% |     +27.43% |
| Zen5 / Clang 23.1.7 / -O3   |      `fambo_inline` |  +0.40% |  -5.32% |  -4.41% |   +0.07% |    +10.78% |     +27.21% |
| Zen5 / Clang 23.1.7 / -O3   |    `fambo_next5_u1` |  +0.01% |  +2.91% |  -1.82% |   -5.03% |     +2.81% |      +7.56% |
| Zen5 / Clang 23.1.7 / -O3   |    `fambo_next5_u4` |  -3.98% |  +5.15% |  +3.32% |   -0.49% |     -0.56% |      +6.74% |
| Zen5 / Clang 23.1.7 / -O3   |       `fambo_next6` |  -3.32% |  -1.10% |  +0.99% |   -1.57% |     -2.44% |      -2.37% |
| Zen5 / Clang 23.1.7 / -O3   |       `fambo_next7` |  +6.24% |  +1.79% |  +4.02% |   +3.11% |     +0.33% |      +0.13% |
| Zen5 / Clang 23.1.7 / -O3   |     `tembo5_inline` |  +5.82% |  -5.25% |  -4.11% |   +2.97% |     +5.18% |      +6.47% |
| Zen5 / Clang 23.1.7 / -O3   | `tembo5_lean_short` |  -1.76% |  +3.08% |  -4.11% |   +3.25% |     +5.06% |      +6.52% |

## Constant placement

Both families retain their exact established hash values. Four source layouts change the placement of data-word XOR constants: `lit` uses compile-time constants at each use; `entry` copies those constants into locals at function entry; `table` reads the same immutable external table at use; `table_entry` loads that table into entry locals. The table is a separate translation unit without LTO. No volatile access or assembly barrier forces loads. Seed expansion and prefix/lane salts remain unchanged. Actual assembly determines whether the compiler folds, hoists, duplicates or defers the constants.

Each family compares with its literal-placement control, isolating constant placement within the same kernel structure. The original FamboNext6 and lean-short Tembo5 remain separate measured controls. The dense experiment measures every exact length 1–256, additional boundaries and sizes through 1 MiB, plus the same 18 Short/Web mixtures.

| Profile                     |     Implementation | Best 3/11 | Best 5/11 | Best 7/11 | Best 9/11 | Mean 11/11 | Median 11/11 |
| --------------------------- | -----------------: | --------: | --------: | --------: | --------: | ---------: | -----------: |
| M5 Pro / Clang 23.1.5 / -O2 |       `f6_c_entry` |    -0.01% |    -0.04% |    -0.05% |    -0.07% |     -0.08% |       -0.10% |
| M5 Pro / Clang 23.1.5 / -O2 |         `f6_c_lit` |    +0.00% |    +0.00% |    +0.00% |    +0.00% |     +0.00% |       +0.00% |
| M5 Pro / Clang 23.1.5 / -O2 |       `f6_c_table` |    +3.41% |    +3.64% |    +3.77% |    +3.86% |     +3.87% |       +4.07% |
| M5 Pro / Clang 23.1.5 / -O2 | `f6_c_table_entry` |    +2.33% |    +2.30% |    +2.27% |    +2.29% |     +2.36% |       +2.19% |
| Zen5 / GCC 15.2 / -O2       |       `f6_c_entry` |    -0.96% |    -0.98% |    -0.98% |    -0.99% |     -1.02% |       -0.99% |
| Zen5 / GCC 15.2 / -O2       |         `f6_c_lit` |    +0.00% |    +0.00% |    +0.00% |    +0.00% |     +0.00% |       +0.00% |
| Zen5 / GCC 15.2 / -O2       |       `f6_c_table` |    -0.65% |    -0.65% |    -0.65% |    -0.65% |     -0.64% |       -0.65% |
| Zen5 / GCC 15.2 / -O2       | `f6_c_table_entry` |    +3.70% |    +3.75% |    +3.78% |    +3.79% |     +3.79% |       +3.84% |
| Zen5 / Clang 23.1.7 / -O2   |       `f6_c_entry` |    -0.43% |    -0.41% |    -0.41% |    -0.41% |     -0.37% |       -0.38% |
| Zen5 / Clang 23.1.7 / -O2   |         `f6_c_lit` |    +0.00% |    +0.00% |    +0.00% |    +0.00% |     +0.00% |       +0.00% |
| Zen5 / Clang 23.1.7 / -O2   |       `f6_c_table` |    +0.30% |    +0.31% |    +0.31% |    +0.32% |     +0.37% |       +0.34% |
| Zen5 / Clang 23.1.7 / -O2   | `f6_c_table_entry` |    +5.11% |    +5.12% |    +5.12% |    +5.14% |     +5.16% |       +5.13% |
| M5 Pro / Clang 23.1.5 / -O3 |       `f6_c_entry` |    +0.32% |    +0.28% |    +0.26% |    +0.22% |     +0.05% |       +0.23% |
| M5 Pro / Clang 23.1.5 / -O3 |         `f6_c_lit` |    +0.00% |    +0.00% |    +0.00% |    +0.00% |     +0.00% |       +0.00% |
| M5 Pro / Clang 23.1.5 / -O3 |       `f6_c_table` |    +3.81% |    +3.90% |    +3.93% |    +3.93% |     +3.72% |       +4.08% |
| M5 Pro / Clang 23.1.5 / -O3 | `f6_c_table_entry` |    +2.17% |    +2.11% |    +2.04% |    +1.96% |     +1.74% |       +1.93% |
| Zen5 / GCC 15.2 / -O3       |       `f6_c_entry` |    -0.05% |    -0.04% |    -0.04% |    -0.06% |     -0.07% |       -0.05% |
| Zen5 / GCC 15.2 / -O3       |         `f6_c_lit` |    +0.00% |    +0.00% |    +0.00% |    +0.00% |     +0.00% |       +0.00% |
| Zen5 / GCC 15.2 / -O3       |       `f6_c_table` |    -2.36% |    -2.32% |    -2.30% |    -2.29% |     -2.29% |       -2.26% |
| Zen5 / GCC 15.2 / -O3       | `f6_c_table_entry` |    -1.12% |    -1.08% |    -1.05% |    -1.01% |     -0.98% |       -0.99% |
| Zen5 / Clang 23.1.7 / -O3   |       `f6_c_entry` |    +1.64% |    +1.64% |    +1.63% |    +1.62% |     +1.70% |       +1.61% |
| Zen5 / Clang 23.1.7 / -O3   |         `f6_c_lit` |    +0.00% |    +0.00% |    +0.00% |    +0.00% |     +0.00% |       +0.00% |
| Zen5 / Clang 23.1.7 / -O3   |       `f6_c_table` |    +1.07% |    +1.07% |    +1.08% |    +1.08% |     +1.12% |       +1.07% |
| Zen5 / Clang 23.1.7 / -O3   | `f6_c_table_entry` |    +8.00% |    +8.06% |    +8.10% |    +8.16% |     +8.25% |       +8.19% |

| Profile                     |     Implementation | Best 3/11 | Best 5/11 | Best 7/11 | Best 9/11 | Mean 11/11 | Median 11/11 |
| --------------------------- | -----------------: | --------: | --------: | --------: | --------: | ---------: | -----------: |
| M5 Pro / Clang 23.1.5 / -O2 |       `t5_c_entry` |    +0.93% |    +1.20% |    +1.36% |    +1.48% |     +1.60% |       +1.72% |
| M5 Pro / Clang 23.1.5 / -O2 |         `t5_c_lit` |    +0.00% |    +0.00% |    +0.00% |    +0.00% |     +0.00% |       +0.00% |
| M5 Pro / Clang 23.1.5 / -O2 |       `t5_c_table` |    +1.91% |    +1.66% |    +1.40% |    +1.19% |     +1.08% |       +0.87% |
| M5 Pro / Clang 23.1.5 / -O2 | `t5_c_table_entry` |    +1.69% |    +1.54% |    +1.37% |    +1.20% |     +1.09% |       +1.01% |
| Zen5 / GCC 15.2 / -O2       |       `t5_c_entry` |    +0.74% |    +0.73% |    +0.72% |    +0.70% |     +0.65% |       +0.70% |
| Zen5 / GCC 15.2 / -O2       |         `t5_c_lit` |    +0.00% |    +0.00% |    +0.00% |    +0.00% |     +0.00% |       +0.00% |
| Zen5 / GCC 15.2 / -O2       |       `t5_c_table` |    -0.93% |    -0.93% |    -0.94% |    -0.95% |     -1.03% |       -0.96% |
| Zen5 / GCC 15.2 / -O2       | `t5_c_table_entry` |    +3.00% |    +3.00% |    +3.02% |    +3.05% |     +3.11% |       +3.06% |
| Zen5 / Clang 23.1.7 / -O2   |       `t5_c_entry` |    -0.98% |    -0.98% |    -0.97% |    -0.98% |     -0.95% |       -0.96% |
| Zen5 / Clang 23.1.7 / -O2   |         `t5_c_lit` |    +0.00% |    +0.00% |    +0.00% |    +0.00% |     +0.00% |       +0.00% |
| Zen5 / Clang 23.1.7 / -O2   |       `t5_c_table` |    -0.20% |    -0.19% |    -0.19% |    -0.21% |     -0.26% |       -0.16% |
| Zen5 / Clang 23.1.7 / -O2   | `t5_c_table_entry` |    -0.17% |    -0.16% |    -0.14% |    -0.14% |     -0.05% |       -0.10% |
| M5 Pro / Clang 23.1.5 / -O3 |       `t5_c_entry` |    +1.09% |    +1.20% |    +1.25% |    +1.35% |     +1.44% |       +1.31% |
| M5 Pro / Clang 23.1.5 / -O3 |         `t5_c_lit` |    +0.00% |    +0.00% |    +0.00% |    +0.00% |     +0.00% |       +0.00% |
| M5 Pro / Clang 23.1.5 / -O3 |       `t5_c_table` |    +1.70% |    +1.60% |    +1.59% |    +1.56% |     +1.55% |       +1.59% |
| M5 Pro / Clang 23.1.5 / -O3 | `t5_c_table_entry` |    +1.72% |    +1.83% |    +1.78% |    +1.75% |     +1.76% |       +1.72% |
| Zen5 / GCC 15.2 / -O3       |       `t5_c_entry` |    +0.09% |    +0.09% |    +0.10% |    +0.10% |     +0.12% |       +0.11% |
| Zen5 / GCC 15.2 / -O3       |         `t5_c_lit` |    +0.00% |    +0.00% |    +0.00% |    +0.00% |     +0.00% |       +0.00% |
| Zen5 / GCC 15.2 / -O3       |       `t5_c_table` |    -0.92% |    -0.92% |    -0.91% |    -0.91% |     -0.90% |       -0.90% |
| Zen5 / GCC 15.2 / -O3       | `t5_c_table_entry` |    +3.03% |    +3.07% |    +3.11% |    +3.16% |     +3.37% |       +3.16% |
| Zen5 / Clang 23.1.7 / -O3   |       `t5_c_entry` |    +2.62% |    +2.62% |    +2.63% |    +2.62% |     +2.62% |       +2.65% |
| Zen5 / Clang 23.1.7 / -O3   |         `t5_c_lit` |    +0.00% |    +0.00% |    +0.00% |    +0.00% |     +0.00% |       +0.00% |
| Zen5 / Clang 23.1.7 / -O3   |       `t5_c_table` |    +2.04% |    +2.06% |    +2.08% |    +2.09% |     +2.10% |       +2.11% |
| Zen5 / Clang 23.1.7 / -O3   | `t5_c_table_entry` |    +2.37% |    +2.40% |    +2.43% |    +2.45% |     +2.53% |       +2.48% |

## Caller profile

The registry and constants profiles convert owned `std::string` inputs to `std::string_view` inside the timed loop. The views profiles preconstruct views before timing, retaining the same bytes, seed and mixture sequence. They are separate caller experiments; no per-size minimum is selected between them. C++ declaration placement is not evidence of runtime load placement.

| Profile                     |      Implementation | Best 3/11 | Best 5/11 | Best 7/11 | Best 9/11 | Mean 11/11 | Median 11/11 |
| --------------------------- | ------------------: | --------: | --------: | --------: | --------: | ---------: | -----------: |
| M5 Pro / Clang 23.1.5 / -O2 |         `fambo_api` |   +12.02% |   +12.57% |   +12.87% |   +13.06% |    +13.18% |      +13.54% |
| M5 Pro / Clang 23.1.5 / -O2 |       `fambo_next6` |    -9.40% |    -9.29% |    -9.31% |    -9.18% |     -9.04% |       -9.22% |
| M5 Pro / Clang 23.1.5 / -O2 |     `tembo5_inline` |    +1.74% |    +2.38% |    +3.01% |    +3.53% |     +3.96% |       +4.36% |
| M5 Pro / Clang 23.1.5 / -O2 | `tembo5_lean_short` |    +3.19% |    +4.05% |    +4.42% |    +4.64% |     +4.84% |       +5.38% |
| Zen5 / GCC 15.2 / -O2       |         `fambo_api` |    -6.03% |    -5.99% |    -5.95% |    -5.92% |     -5.89% |       -5.86% |
| Zen5 / GCC 15.2 / -O2       |       `fambo_next6` |    -5.03% |    -5.03% |    -5.02% |    -4.98% |     -5.08% |       -5.03% |
| Zen5 / GCC 15.2 / -O2       |     `tembo5_inline` |    -9.07% |    -9.06% |    -9.06% |    -9.05% |     -8.86% |       -9.06% |
| Zen5 / GCC 15.2 / -O2       | `tembo5_lean_short` |    -9.20% |    -9.18% |    -9.15% |    -9.02% |     -8.76% |       -9.11% |
| Zen5 / Clang 23.1.7 / -O2   |         `fambo_api` |    -3.08% |    -3.09% |    -3.08% |    -3.16% |     -3.57% |       -3.05% |
| Zen5 / Clang 23.1.7 / -O2   |       `fambo_next6` |    -4.59% |    -4.59% |    -4.59% |    -4.67% |     -4.92% |       -4.58% |
| Zen5 / Clang 23.1.7 / -O2   |     `tembo5_inline` |    -2.90% |    -2.91% |    -2.90% |    -2.96% |     -3.25% |       -2.89% |
| Zen5 / Clang 23.1.7 / -O2   | `tembo5_lean_short` |    -4.53% |    -4.54% |    -4.55% |    -4.61% |     -4.91% |       -4.56% |
| M5 Pro / Clang 23.1.5 / -O3 |         `fambo_api` |   +10.33% |   +10.72% |   +10.98% |   +11.13% |    +11.20% |      +11.59% |
| M5 Pro / Clang 23.1.5 / -O3 |       `fambo_next6` |    -6.86% |    -6.46% |    -6.29% |    -6.21% |     -6.19% |       -5.87% |
| M5 Pro / Clang 23.1.5 / -O3 |     `tembo5_inline` |    +8.37% |    +8.51% |    +8.87% |    +9.23% |     +9.62% |       +9.56% |
| M5 Pro / Clang 23.1.5 / -O3 | `tembo5_lean_short` |    +4.56% |    +4.83% |    +5.17% |    +5.47% |     +5.70% |       +5.85% |
| Zen5 / GCC 15.2 / -O3       |         `fambo_api` |    -5.77% |    -5.77% |    -5.74% |    -5.69% |     -5.63% |       -5.69% |
| Zen5 / GCC 15.2 / -O3       |       `fambo_next6` |    -4.02% |    -4.00% |    -3.97% |    -3.94% |     -3.79% |       -3.89% |
| Zen5 / GCC 15.2 / -O3       |     `tembo5_inline` |    -9.02% |    -9.03% |    -9.03% |    -9.01% |     -8.96% |       -9.01% |
| Zen5 / GCC 15.2 / -O3       | `tembo5_lean_short` |    -9.61% |    -9.62% |    -9.62% |    -9.62% |     -9.58% |       -9.61% |
| Zen5 / Clang 23.1.7 / -O3   |         `fambo_api` |    -3.30% |    -3.31% |    -3.31% |    -3.31% |     -3.40% |       -3.34% |
| Zen5 / Clang 23.1.7 / -O3   |       `fambo_next6` |    -5.10% |    -5.11% |    -5.12% |    -5.14% |     -5.06% |       -5.16% |
| Zen5 / Clang 23.1.7 / -O3   |     `tembo5_inline` |    -4.14% |    -4.14% |    -4.13% |    -4.10% |     -4.24% |       -4.13% |
| Zen5 / Clang 23.1.7 / -O3   | `tembo5_lean_short` |    -4.55% |    -4.55% |    -4.56% |    -4.55% |     -4.66% |       -4.57% |

## Evidence and reproduction

- `captures/`: complete raw shards, source snapshots, commands, fingerprints, timing context and per-capture elapsed time.
- `proofs/`: 787,008 inputs per constant layout and compiler; lengths 0–4096, three patterns, four seeds, all 16 alignments and large buffers through 1 MiB. Compile-time and runtime regression tests use twenty representative inputs in the standalone workspace.
- `codegen/`: exact and mixed benchmark assembly from the measured executables, including native 128-bit entries. Instruction totals cover complete benchmark functions; they are not hot-loop operation counts.
- No public defaults, hash values or production implementation change. Existing actual-source quality records remain authoritative; output-equivalent layouts inherit their identity through differential checks.
- MBO code uses Apache-2.0. Existing reference algorithms retain their recorded licenses and notice requirements, including rapid’s MIT notice. No reference implementation or constants are copied into MBO candidates.
- Viewer curves and exports round each metric at a shared per-point unit to at most five significant digits and four decimal places. Complete CSVs retain nine decimal places; raw observations are unchanged. All selectable means are embedded in each offline HTML; no data fetch or runtime library is required.
- Regenerate with `python3 mbo/hash/measurements/hash_remeasure_20261231/generate_report.py`. Generated charts show selected contenders; viewers retain every measured entry and metadata filter. CSV parts retain all exact sizes, both mixtures, all selectable means, the median and sample CPU variation.

Elapsed capture time includes source archival, calibration, timing and raw-output compression; it excludes the separately completed compiler builds and correctness probes. It is not the sum of minimum timed sample durations.

| Capture                    | Cases | Samples per case | Elapsed capture time |
| -------------------------- | ----: | ---------------: | -------------------: |
| `registry-macos`           |  5310 |               11 |              449.2 s |
| `registry-linux-gcc`       |  5310 |               11 |              434.4 s |
| `registry-linux-clang`     |  5310 |               11 |              433.5 s |
| `registry-macos-o3`        |  5310 |               11 |              450.4 s |
| `registry-linux-gcc-o3`    |  5310 |               11 |              433.3 s |
| `registry-linux-clang-o3`  |  5310 |               11 |              433.4 s |
| `constants-macos`          |  4433 |               11 |              369.0 s |
| `constants-linux-gcc`      |  4433 |               11 |              362.3 s |
| `constants-linux-clang`    |  4433 |               11 |              363.3 s |
| `constants-macos-o3`       |  4433 |               11 |              368.8 s |
| `constants-linux-gcc-o3`   |  4433 |               11 |              361.3 s |
| `constants-linux-clang-o3` |  4433 |               11 |              363.0 s |
| `views-macos`              |  4433 |               11 |              370.6 s |
| `views-linux-gcc`          |  4433 |               11 |              362.0 s |
| `views-linux-clang`        |  4433 |               11 |              362.4 s |
| `views-macos-o3`           |  4433 |               11 |              368.6 s |
| `views-linux-gcc-o3`       |  4433 |               11 |              361.2 s |
| `views-linux-clang-o3`     |  4433 |               11 |              362.8 s |

## Charts and complete CSVs

### M5 Pro / Clang 23.1.5 / registry / -O2

[Relative CPU](visualizer.html#profile=registry-macos&workload=exact)

[Medium latency](visualizer.html#profile=registry-macos&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=registry-macos&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=registry-macos&workload=web)

[registry-macos-exact-00](visualizer.html#profile=registry-macos&workload=exact) · [registry-macos-exact-01](visualizer.html#profile=registry-macos&workload=exact) · [registry-macos-exact-02](visualizer.html#profile=registry-macos&workload=exact) · [registry-macos-short-00](visualizer.html#profile=registry-macos&workload=short) · [registry-macos-web-00](visualizer.html#profile=registry-macos&workload=web)

### Zen5 / GCC 15.2 / registry / -O2

[Relative CPU](visualizer.html#profile=registry-linux-gcc&workload=exact)

[Medium latency](visualizer.html#profile=registry-linux-gcc&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=registry-linux-gcc&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=registry-linux-gcc&workload=web)

[registry-linux-gcc-exact-00](visualizer.html#profile=registry-linux-gcc&workload=exact) · [registry-linux-gcc-exact-01](visualizer.html#profile=registry-linux-gcc&workload=exact) · [registry-linux-gcc-exact-02](visualizer.html#profile=registry-linux-gcc&workload=exact) · [registry-linux-gcc-short-00](visualizer.html#profile=registry-linux-gcc&workload=short) · [registry-linux-gcc-web-00](visualizer.html#profile=registry-linux-gcc&workload=web)

### Zen5 / Clang 23.1.7 / registry / -O2

[Relative CPU](visualizer.html#profile=registry-linux-clang&workload=exact)

[Medium latency](visualizer.html#profile=registry-linux-clang&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=registry-linux-clang&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=registry-linux-clang&workload=web)

[registry-linux-clang-exact-00](visualizer.html#profile=registry-linux-clang&workload=exact) · [registry-linux-clang-exact-01](visualizer.html#profile=registry-linux-clang&workload=exact) · [registry-linux-clang-exact-02](visualizer.html#profile=registry-linux-clang&workload=exact) · [registry-linux-clang-short-00](visualizer.html#profile=registry-linux-clang&workload=short) · [registry-linux-clang-web-00](visualizer.html#profile=registry-linux-clang&workload=web)

### M5 Pro / Clang 23.1.5 / registry / -O3

[Relative CPU](visualizer.html#profile=registry-macos-o3&workload=exact)

[Medium latency](visualizer.html#profile=registry-macos-o3&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=registry-macos-o3&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=registry-macos-o3&workload=web)

[registry-macos-o3-exact-00](visualizer.html#profile=registry-macos-o3&workload=exact) · [registry-macos-o3-exact-01](visualizer.html#profile=registry-macos-o3&workload=exact) · [registry-macos-o3-exact-02](visualizer.html#profile=registry-macos-o3&workload=exact) · [registry-macos-o3-short-00](visualizer.html#profile=registry-macos-o3&workload=short) · [registry-macos-o3-web-00](visualizer.html#profile=registry-macos-o3&workload=web)

### Zen5 / GCC 15.2 / registry / -O3

[Relative CPU](visualizer.html#profile=registry-linux-gcc-o3&workload=exact)

[Medium latency](visualizer.html#profile=registry-linux-gcc-o3&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=registry-linux-gcc-o3&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=registry-linux-gcc-o3&workload=web)

[registry-linux-gcc-o3-exact-00](visualizer.html#profile=registry-linux-gcc-o3&workload=exact) · [registry-linux-gcc-o3-exact-01](visualizer.html#profile=registry-linux-gcc-o3&workload=exact) · [registry-linux-gcc-o3-exact-02](visualizer.html#profile=registry-linux-gcc-o3&workload=exact) · [registry-linux-gcc-o3-short-00](visualizer.html#profile=registry-linux-gcc-o3&workload=short) · [registry-linux-gcc-o3-web-00](visualizer.html#profile=registry-linux-gcc-o3&workload=web)

### Zen5 / Clang 23.1.7 / registry / -O3

[Relative CPU](visualizer.html#profile=registry-linux-clang-o3&workload=exact)

[Medium latency](visualizer.html#profile=registry-linux-clang-o3&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=registry-linux-clang-o3&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=registry-linux-clang-o3&workload=web)

[registry-linux-clang-o3-exact-00](visualizer.html#profile=registry-linux-clang-o3&workload=exact) · [registry-linux-clang-o3-exact-01](visualizer.html#profile=registry-linux-clang-o3&workload=exact) · [registry-linux-clang-o3-exact-02](visualizer.html#profile=registry-linux-clang-o3&workload=exact) · [registry-linux-clang-o3-short-00](visualizer.html#profile=registry-linux-clang-o3&workload=short) · [registry-linux-clang-o3-web-00](visualizer.html#profile=registry-linux-clang-o3&workload=web)

### M5 Pro / Clang 23.1.5 / constants / -O2

[Relative CPU](constants.html#profile=constants-macos&workload=exact)

[Medium latency](constants.html#profile=constants-macos&workload=exact&minimum=17&maximum=64) · [Bulk throughput](constants.html#profile=constants-macos&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](constants.html#profile=constants-macos&workload=web)

[constants-macos-exact-00](constants.html#profile=constants-macos&workload=exact) · [constants-macos-exact-01](constants.html#profile=constants-macos&workload=exact) · [constants-macos-exact-02](constants.html#profile=constants-macos&workload=exact) · [constants-macos-short-00](constants.html#profile=constants-macos&workload=short) · [constants-macos-web-00](constants.html#profile=constants-macos&workload=web)

[f6 constant-placement CPU](constants.html#profile=constants-macos&workload=exact)

[f6 17–64-byte detail](constants.html#profile=constants-macos&workload=exact&minimum=17&maximum=64)

[t5 constant-placement CPU](constants.html#profile=constants-macos&workload=exact)

[t5 17–64-byte detail](constants.html#profile=constants-macos&workload=exact&minimum=17&maximum=64)

### Zen5 / GCC 15.2 / constants / -O2

[Relative CPU](constants.html#profile=constants-linux-gcc&workload=exact)

[Medium latency](constants.html#profile=constants-linux-gcc&workload=exact&minimum=17&maximum=64) · [Bulk throughput](constants.html#profile=constants-linux-gcc&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](constants.html#profile=constants-linux-gcc&workload=web)

[constants-linux-gcc-exact-00](constants.html#profile=constants-linux-gcc&workload=exact) · [constants-linux-gcc-exact-01](constants.html#profile=constants-linux-gcc&workload=exact) · [constants-linux-gcc-exact-02](constants.html#profile=constants-linux-gcc&workload=exact) · [constants-linux-gcc-short-00](constants.html#profile=constants-linux-gcc&workload=short) · [constants-linux-gcc-web-00](constants.html#profile=constants-linux-gcc&workload=web)

[f6 constant-placement CPU](constants.html#profile=constants-linux-gcc&workload=exact)

[f6 17–64-byte detail](constants.html#profile=constants-linux-gcc&workload=exact&minimum=17&maximum=64)

[t5 constant-placement CPU](constants.html#profile=constants-linux-gcc&workload=exact)

[t5 17–64-byte detail](constants.html#profile=constants-linux-gcc&workload=exact&minimum=17&maximum=64)

### Zen5 / Clang 23.1.7 / constants / -O2

[Relative CPU](constants.html#profile=constants-linux-clang&workload=exact)

[Medium latency](constants.html#profile=constants-linux-clang&workload=exact&minimum=17&maximum=64) · [Bulk throughput](constants.html#profile=constants-linux-clang&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](constants.html#profile=constants-linux-clang&workload=web)

[constants-linux-clang-exact-00](constants.html#profile=constants-linux-clang&workload=exact) · [constants-linux-clang-exact-01](constants.html#profile=constants-linux-clang&workload=exact) · [constants-linux-clang-exact-02](constants.html#profile=constants-linux-clang&workload=exact) · [constants-linux-clang-short-00](constants.html#profile=constants-linux-clang&workload=short) · [constants-linux-clang-web-00](constants.html#profile=constants-linux-clang&workload=web)

[f6 constant-placement CPU](constants.html#profile=constants-linux-clang&workload=exact)

[f6 17–64-byte detail](constants.html#profile=constants-linux-clang&workload=exact&minimum=17&maximum=64)

[t5 constant-placement CPU](constants.html#profile=constants-linux-clang&workload=exact)

[t5 17–64-byte detail](constants.html#profile=constants-linux-clang&workload=exact&minimum=17&maximum=64)

### M5 Pro / Clang 23.1.5 / constants / -O3

[Relative CPU](constants.html#profile=constants-macos-o3&workload=exact)

[Medium latency](constants.html#profile=constants-macos-o3&workload=exact&minimum=17&maximum=64) · [Bulk throughput](constants.html#profile=constants-macos-o3&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](constants.html#profile=constants-macos-o3&workload=web)

[constants-macos-o3-exact-00](constants.html#profile=constants-macos-o3&workload=exact) · [constants-macos-o3-exact-01](constants.html#profile=constants-macos-o3&workload=exact) · [constants-macos-o3-exact-02](constants.html#profile=constants-macos-o3&workload=exact) · [constants-macos-o3-short-00](constants.html#profile=constants-macos-o3&workload=short) · [constants-macos-o3-web-00](constants.html#profile=constants-macos-o3&workload=web)

[f6 constant-placement CPU](constants.html#profile=constants-macos-o3&workload=exact)

[f6 17–64-byte detail](constants.html#profile=constants-macos-o3&workload=exact&minimum=17&maximum=64)

[t5 constant-placement CPU](constants.html#profile=constants-macos-o3&workload=exact)

[t5 17–64-byte detail](constants.html#profile=constants-macos-o3&workload=exact&minimum=17&maximum=64)

### Zen5 / GCC 15.2 / constants / -O3

[Relative CPU](constants.html#profile=constants-linux-gcc-o3&workload=exact)

[Medium latency](constants.html#profile=constants-linux-gcc-o3&workload=exact&minimum=17&maximum=64) · [Bulk throughput](constants.html#profile=constants-linux-gcc-o3&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](constants.html#profile=constants-linux-gcc-o3&workload=web)

[constants-linux-gcc-o3-exact-00](constants.html#profile=constants-linux-gcc-o3&workload=exact) · [constants-linux-gcc-o3-exact-01](constants.html#profile=constants-linux-gcc-o3&workload=exact) · [constants-linux-gcc-o3-exact-02](constants.html#profile=constants-linux-gcc-o3&workload=exact) · [constants-linux-gcc-o3-short-00](constants.html#profile=constants-linux-gcc-o3&workload=short) · [constants-linux-gcc-o3-web-00](constants.html#profile=constants-linux-gcc-o3&workload=web)

[f6 constant-placement CPU](constants.html#profile=constants-linux-gcc-o3&workload=exact)

[f6 17–64-byte detail](constants.html#profile=constants-linux-gcc-o3&workload=exact&minimum=17&maximum=64)

[t5 constant-placement CPU](constants.html#profile=constants-linux-gcc-o3&workload=exact)

[t5 17–64-byte detail](constants.html#profile=constants-linux-gcc-o3&workload=exact&minimum=17&maximum=64)

### Zen5 / Clang 23.1.7 / constants / -O3

[Relative CPU](constants.html#profile=constants-linux-clang-o3&workload=exact)

[Medium latency](constants.html#profile=constants-linux-clang-o3&workload=exact&minimum=17&maximum=64) · [Bulk throughput](constants.html#profile=constants-linux-clang-o3&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](constants.html#profile=constants-linux-clang-o3&workload=web)

[constants-linux-clang-o3-exact-00](constants.html#profile=constants-linux-clang-o3&workload=exact) · [constants-linux-clang-o3-exact-01](constants.html#profile=constants-linux-clang-o3&workload=exact) · [constants-linux-clang-o3-exact-02](constants.html#profile=constants-linux-clang-o3&workload=exact) · [constants-linux-clang-o3-short-00](constants.html#profile=constants-linux-clang-o3&workload=short) · [constants-linux-clang-o3-web-00](constants.html#profile=constants-linux-clang-o3&workload=web)

[f6 constant-placement CPU](constants.html#profile=constants-linux-clang-o3&workload=exact)

[f6 17–64-byte detail](constants.html#profile=constants-linux-clang-o3&workload=exact&minimum=17&maximum=64)

[t5 constant-placement CPU](constants.html#profile=constants-linux-clang-o3&workload=exact)

[t5 17–64-byte detail](constants.html#profile=constants-linux-clang-o3&workload=exact&minimum=17&maximum=64)

### M5 Pro / Clang 23.1.5 / views / -O2

[Relative CPU](views.html#profile=views-macos&workload=exact)

[Medium latency](views.html#profile=views-macos&workload=exact&minimum=17&maximum=64) · [Bulk throughput](views.html#profile=views-macos&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](views.html#profile=views-macos&workload=web)

[views-macos-exact-00](views.html#profile=views-macos&workload=exact) · [views-macos-exact-01](views.html#profile=views-macos&workload=exact) · [views-macos-exact-02](views.html#profile=views-macos&workload=exact) · [views-macos-short-00](views.html#profile=views-macos&workload=short) · [views-macos-web-00](views.html#profile=views-macos&workload=web)

[f6 constant-placement CPU](views.html#profile=views-macos&workload=exact)

[f6 17–64-byte detail](views.html#profile=views-macos&workload=exact&minimum=17&maximum=64)

[t5 constant-placement CPU](views.html#profile=views-macos&workload=exact)

[t5 17–64-byte detail](views.html#profile=views-macos&workload=exact&minimum=17&maximum=64)

### Zen5 / GCC 15.2 / views / -O2

[Relative CPU](views.html#profile=views-linux-gcc&workload=exact)

[Medium latency](views.html#profile=views-linux-gcc&workload=exact&minimum=17&maximum=64) · [Bulk throughput](views.html#profile=views-linux-gcc&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](views.html#profile=views-linux-gcc&workload=web)

[views-linux-gcc-exact-00](views.html#profile=views-linux-gcc&workload=exact) · [views-linux-gcc-exact-01](views.html#profile=views-linux-gcc&workload=exact) · [views-linux-gcc-exact-02](views.html#profile=views-linux-gcc&workload=exact) · [views-linux-gcc-short-00](views.html#profile=views-linux-gcc&workload=short) · [views-linux-gcc-web-00](views.html#profile=views-linux-gcc&workload=web)

[f6 constant-placement CPU](views.html#profile=views-linux-gcc&workload=exact)

[f6 17–64-byte detail](views.html#profile=views-linux-gcc&workload=exact&minimum=17&maximum=64)

[t5 constant-placement CPU](views.html#profile=views-linux-gcc&workload=exact)

[t5 17–64-byte detail](views.html#profile=views-linux-gcc&workload=exact&minimum=17&maximum=64)

### Zen5 / Clang 23.1.7 / views / -O2

[Relative CPU](views.html#profile=views-linux-clang&workload=exact)

[Medium latency](views.html#profile=views-linux-clang&workload=exact&minimum=17&maximum=64) · [Bulk throughput](views.html#profile=views-linux-clang&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](views.html#profile=views-linux-clang&workload=web)

[views-linux-clang-exact-00](views.html#profile=views-linux-clang&workload=exact) · [views-linux-clang-exact-01](views.html#profile=views-linux-clang&workload=exact) · [views-linux-clang-exact-02](views.html#profile=views-linux-clang&workload=exact) · [views-linux-clang-short-00](views.html#profile=views-linux-clang&workload=short) · [views-linux-clang-web-00](views.html#profile=views-linux-clang&workload=web)

[f6 constant-placement CPU](views.html#profile=views-linux-clang&workload=exact)

[f6 17–64-byte detail](views.html#profile=views-linux-clang&workload=exact&minimum=17&maximum=64)

[t5 constant-placement CPU](views.html#profile=views-linux-clang&workload=exact)

[t5 17–64-byte detail](views.html#profile=views-linux-clang&workload=exact&minimum=17&maximum=64)

### M5 Pro / Clang 23.1.5 / views / -O3

[Relative CPU](views.html#profile=views-macos-o3&workload=exact)

[Medium latency](views.html#profile=views-macos-o3&workload=exact&minimum=17&maximum=64) · [Bulk throughput](views.html#profile=views-macos-o3&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](views.html#profile=views-macos-o3&workload=web)

[views-macos-o3-exact-00](views.html#profile=views-macos-o3&workload=exact) · [views-macos-o3-exact-01](views.html#profile=views-macos-o3&workload=exact) · [views-macos-o3-exact-02](views.html#profile=views-macos-o3&workload=exact) · [views-macos-o3-short-00](views.html#profile=views-macos-o3&workload=short) · [views-macos-o3-web-00](views.html#profile=views-macos-o3&workload=web)

[f6 constant-placement CPU](views.html#profile=views-macos-o3&workload=exact)

[f6 17–64-byte detail](views.html#profile=views-macos-o3&workload=exact&minimum=17&maximum=64)

[t5 constant-placement CPU](views.html#profile=views-macos-o3&workload=exact)

[t5 17–64-byte detail](views.html#profile=views-macos-o3&workload=exact&minimum=17&maximum=64)

### Zen5 / GCC 15.2 / views / -O3

[Relative CPU](views.html#profile=views-linux-gcc-o3&workload=exact)

[Medium latency](views.html#profile=views-linux-gcc-o3&workload=exact&minimum=17&maximum=64) · [Bulk throughput](views.html#profile=views-linux-gcc-o3&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](views.html#profile=views-linux-gcc-o3&workload=web)

[views-linux-gcc-o3-exact-00](views.html#profile=views-linux-gcc-o3&workload=exact) · [views-linux-gcc-o3-exact-01](views.html#profile=views-linux-gcc-o3&workload=exact) · [views-linux-gcc-o3-exact-02](views.html#profile=views-linux-gcc-o3&workload=exact) · [views-linux-gcc-o3-short-00](views.html#profile=views-linux-gcc-o3&workload=short) · [views-linux-gcc-o3-web-00](views.html#profile=views-linux-gcc-o3&workload=web)

[f6 constant-placement CPU](views.html#profile=views-linux-gcc-o3&workload=exact)

[f6 17–64-byte detail](views.html#profile=views-linux-gcc-o3&workload=exact&minimum=17&maximum=64)

[t5 constant-placement CPU](views.html#profile=views-linux-gcc-o3&workload=exact)

[t5 17–64-byte detail](views.html#profile=views-linux-gcc-o3&workload=exact&minimum=17&maximum=64)

### Zen5 / Clang 23.1.7 / views / -O3

[Relative CPU](views.html#profile=views-linux-clang-o3&workload=exact)

[Medium latency](views.html#profile=views-linux-clang-o3&workload=exact&minimum=17&maximum=64) · [Bulk throughput](views.html#profile=views-linux-clang-o3&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](views.html#profile=views-linux-clang-o3&workload=web)

[views-linux-clang-o3-exact-00](views.html#profile=views-linux-clang-o3&workload=exact) · [views-linux-clang-o3-exact-01](views.html#profile=views-linux-clang-o3&workload=exact) · [views-linux-clang-o3-exact-02](views.html#profile=views-linux-clang-o3&workload=exact) · [views-linux-clang-o3-short-00](views.html#profile=views-linux-clang-o3&workload=short) · [views-linux-clang-o3-web-00](views.html#profile=views-linux-clang-o3&workload=web)

[f6 constant-placement CPU](views.html#profile=views-linux-clang-o3&workload=exact)

[f6 17–64-byte detail](views.html#profile=views-linux-clang-o3&workload=exact&minimum=17&maximum=64)

[t5 constant-placement CPU](views.html#profile=views-linux-clang-o3&workload=exact)

[t5 17–64-byte detail](views.html#profile=views-linux-clang-o3&workload=exact&minimum=17&maximum=64)
