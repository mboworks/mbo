# Explicit CPU-target hash measurements

Chart and CSV links open the corresponding viewer selection. Use its SVG/CSV export controls. Raw repetitions, assembly and runner logs remain local research evidence.

[Interactive comparison](visualizer.html) · [Lane-specific experiments](../lane_hybrids_20261231/README.md)

## Measured targets

| Physical machine |               Compiler |                                   Compiler targets | Optimization |
| ---------------- | ---------------------: | -------------------------------------------------: | -----------: |
| Apple M5 Pro     |           Clang 23.1.5 |                             `apple-m1`, `apple-m5` | `-O2`, `-O3` |
| AMD Zen5         | GCC 15.2, Clang 23.1.7 | `x86-64-v1`, `x86-64-v2`, `x86-64-v3`, `x86-64-v4` | `-O2`, `-O3` |

Apple M1 targeting is measured on the M5 Pro; this report contains no measurements from physical M1 hardware. Apple builds use `-mcpu=apple-m1` or `-mcpu=apple-m5`. Linux v1 uses `-march=x86-64`; v2/v3/v4 use the corresponding `-march=x86-64-vN`. There is no additional `-mtune`, LTO, `-Ofast`, or fast-math option. Drogon reports support for v2, v3 and v4.

The application translation units use the selected target and optimization level. Each host reuses the same cached Google Benchmark 1.10.0 static library across its target matrix; its fingerprint is retained in every capture. All compilers and dependencies are reused from existing local caches.

## Value-equivalent controls

The following entries preserve the same hash values while changing access or implementation layout. The retained cross-target probe checks these relationships on twenty representative inputs per entry.

| Measured entries                                                                                                                             |                Value identity |                                                      Variation |
| -------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------: | -------------------------------------------------------------: |
| `fambo`, `fambo_api`, `fambo_inline`                                                                                                         | Captured Fambo implementation |            Descriptor, public facade and forced-inline wrapper |
| `fambo_next5_u1`, `fambo_next5_u4`                                                                                                           |                    FamboNext5 |                                                 Bulk unrolling |
| `fambo6_u1`, `fambo_next6`                                                                                                                   |                    FamboNext6 |                                                 Bulk unrolling |
| `fambo7_u1`, `fambo_next7`                                                                                                                   |                    FamboNext7 |                                                 Bulk unrolling |
| `tembo4_inline`                                                                                                                              |                 `tembo_4_4_X` |                             Forced-inline XOR-reduction kernel |
| `tembo5_end_bulk`, `tembo5_end_large`, `tembo5_flat_u1`, `tembo5_inline`, `tembo5_lean_short`, `tembo5_outline_bulk`, `tembo5_preload_final` |                   `tembo_5_4` | Multiply reduction; loader, loop, layout and inlining controls |
| `tembo7_inline`                                                                                                                              |                 `tembo_7_4_X` |                             Forced-inline XOR-reduction kernel |

## Aggregate CPU relative to forced-inline rapid

Negative uses less CPU. Exact, Short and Web receive equal weight; Exact uses the established 72 lengths through 1 MiB. These are means of the lowest seven of eleven CPU observations. The viewer selects the average best 3/5/7/9 or all eleven, with matched baselines in every profile. No minimum is selected across targets, compilers or optimization levels.

| Physical machine / compiler |  CPU target | Optimization | fambo_api | fambo_inline | fambo_next6 | fambo_next7 | tembo5_inline | tembo5_lean_short | rapid_inline |
| --------------------------- | ----------: | -----------: | --------: | -----------: | ----------: | ----------: | ------------: | ----------------: | -----------: |
| M5 Pro / Clang 23.1.5       |  `apple-m1` |          -O2 |    +5.08% |       +5.26% |      -1.19% |      -1.79% |        +3.74% |            +3.10% |       +0.00% |
| M5 Pro / Clang 23.1.5       |  `apple-m1` |          -O3 |    +5.31% |      +10.46% |      -1.22% |      -1.76% |        +4.25% |            +2.74% |       +0.00% |
| M5 Pro / Clang 23.1.5       |  `apple-m5` |          -O2 |    +5.38% |       +5.70% |      -1.26% |      -1.63% |        +3.77% |            +3.54% |       +0.00% |
| M5 Pro / Clang 23.1.5       |  `apple-m5` |          -O3 |    +5.85% |       +6.59% |      -0.87% |      -1.10% |        +4.38% |            +3.78% |       +0.00% |
| Zen5 / GCC 15.2             | `x86-64-v1` |          -O2 |    -3.19% |       -3.18% |      -6.35% |      -4.83% |        -7.73% |            -9.89% |       +0.00% |
| Zen5 / GCC 15.2             | `x86-64-v1` |          -O3 |    -2.02% |       -1.96% |      -6.15% |      -4.94% |        -6.84% |            -7.88% |       +0.00% |
| Zen5 / GCC 15.2             | `x86-64-v2` |          -O2 |    -3.23% |       -3.25% |      -6.30% |      -4.80% |        -7.83% |            -9.90% |       +0.00% |
| Zen5 / GCC 15.2             | `x86-64-v2` |          -O3 |    -1.97% |       -1.99% |      -6.16% |      -4.94% |        -6.89% |            -7.86% |       +0.00% |
| Zen5 / GCC 15.2             | `x86-64-v3` |          -O2 |    -6.57% |       -3.52% |      -8.51% |      -8.38% |       -11.97% |           -12.71% |       +0.00% |
| Zen5 / GCC 15.2             | `x86-64-v3` |          -O3 |    -4.63% |       -4.79% |      -8.48% |      -7.95% |       -11.52% |           -11.32% |       +0.00% |
| Zen5 / GCC 15.2             | `x86-64-v4` |          -O2 |   -12.48% |      -12.63% |     -11.37% |      -6.29% |       -14.64% |           -16.04% |       +0.00% |
| Zen5 / GCC 15.2             | `x86-64-v4` |          -O3 |    -8.63% |       -8.32% |      -8.08% |     -10.70% |       -13.56% |           -15.96% |       +0.00% |
| Zen5 / Clang 23.1.7         | `x86-64-v1` |          -O2 |    -4.18% |       -5.24% |      -4.27% |      -0.93% |        -6.39% |            -5.85% |       +0.00% |
| Zen5 / Clang 23.1.7         | `x86-64-v1` |          -O3 |    -3.92% |       -5.34% |      -5.33% |      -1.00% |        -5.37% |            -5.05% |       +0.00% |
| Zen5 / Clang 23.1.7         | `x86-64-v2` |          -O2 |    -6.23% |       -3.85% |      -6.42% |      -1.98% |        -5.20% |            -5.98% |       +0.00% |
| Zen5 / Clang 23.1.7         | `x86-64-v2` |          -O3 |    -4.04% |       -5.36% |      -5.37% |      -1.03% |        -5.49% |            -5.08% |       +0.00% |
| Zen5 / Clang 23.1.7         | `x86-64-v3` |          -O2 |    -6.33% |       -6.29% |      -7.00% |      -5.89% |        -6.81% |            -6.81% |       +0.00% |
| Zen5 / Clang 23.1.7         | `x86-64-v3` |          -O3 |    -4.77% |       -6.73% |      -7.34% |      -6.12% |        -7.13% |            -7.12% |       +0.00% |
| Zen5 / Clang 23.1.7         | `x86-64-v4` |          -O2 |    -2.13% |       -2.97% |      -2.90% |      +2.31% |        -3.60% |            -4.23% |       +0.00% |
| Zen5 / Clang 23.1.7         | `x86-64-v4` |          -O3 |    -2.09% |       -1.65% |      -2.20% |      +2.83% |        -2.30% |            -3.37% |       +0.00% |

## Output-preserving bulk loop layouts

The one-window controls retain the corresponding six- or seven-lane hash values. CPU is relative to the four-window entry, with Exact, Short and Web equally weighted; negative uses less CPU. Bulk throughput uses 8 KiB–1 MiB; positive processes more bytes per second. All entries are measured together in each capture, using best 7/11 means. Changing bulk unrolling can also change generated code outside the bulk loop. The viewer retains these controls as `fambo6_u1` and `fambo7_u1`.

| Physical machine / compiler |  CPU target | Optimization | 6-lane U1 CPU | 6-lane U1 bulk | 7-lane U1 CPU | 7-lane U1 bulk |
| --------------------------- | ----------: | -----------: | ------------: | -------------: | ------------: | -------------: |
| M5 Pro / Clang 23.1.5       |  `apple-m1` |          -O2 |        +2.64% |         -2.72% |        +3.46% |         -4.65% |
| M5 Pro / Clang 23.1.5       |  `apple-m1` |          -O3 |        +2.60% |         -3.04% |        +3.70% |         -4.80% |
| M5 Pro / Clang 23.1.5       |  `apple-m5` |          -O2 |        +3.13% |         -2.64% |        +3.34% |         -4.11% |
| M5 Pro / Clang 23.1.5       |  `apple-m5` |          -O3 |        +2.68% |         -2.81% |        +2.69% |         -4.48% |
| Zen5 / GCC 15.2             | `x86-64-v1` |          -O2 |        -1.53% |         +3.58% |        -0.47% |        +12.46% |
| Zen5 / GCC 15.2             | `x86-64-v1` |          -O3 |        -0.77% |         +3.62% |        +1.19% |        +12.57% |
| Zen5 / GCC 15.2             | `x86-64-v2` |          -O2 |        -1.59% |         +3.66% |        -0.43% |        +12.39% |
| Zen5 / GCC 15.2             | `x86-64-v2` |          -O3 |        -0.81% |         +3.57% |        +1.11% |        +12.41% |
| Zen5 / GCC 15.2             | `x86-64-v3` |          -O2 |        -5.41% |         -1.63% |        -2.80% |         +6.48% |
| Zen5 / GCC 15.2             | `x86-64-v3` |          -O3 |        -5.08% |         -1.59% |        -3.55% |         +6.39% |
| Zen5 / GCC 15.2             | `x86-64-v4` |          -O2 |        +1.86% |         +7.22% |        -0.85% |         +5.69% |
| Zen5 / GCC 15.2             | `x86-64-v4` |          -O3 |        -8.17% |         +7.10% |        -1.89% |         +5.71% |
| Zen5 / Clang 23.1.7         | `x86-64-v1` |          -O2 |        -1.37% |         -1.96% |        -4.19% |         -1.50% |
| Zen5 / Clang 23.1.7         | `x86-64-v1` |          -O3 |        +0.15% |         -2.02% |        -3.26% |         -1.48% |
| Zen5 / Clang 23.1.7         | `x86-64-v2` |          -O2 |        +0.43% |         -2.01% |        -3.58% |         -1.57% |
| Zen5 / Clang 23.1.7         | `x86-64-v2` |          -O3 |        +0.11% |         -1.96% |        -3.40% |         -1.45% |
| Zen5 / Clang 23.1.7         | `x86-64-v3` |          -O2 |        +1.03% |         -5.30% |        +1.41% |         -7.29% |
| Zen5 / Clang 23.1.7         | `x86-64-v3` |          -O3 |        +1.13% |         -5.19% |        +0.57% |         -7.34% |
| Zen5 / Clang 23.1.7         | `x86-64-v4` |          -O2 |        +0.32% |         -6.11% |        -3.91% |         -4.77% |
| Zen5 / Clang 23.1.7         | `x86-64-v4` |          -O3 |        +1.20% |         -5.94% |        -3.55% |         -4.89% |

## Compiler-target impact

CPU relative to the same implementation at the lowest target on each physical host, with Exact, Short and Web equally weighted. Negative uses less CPU. These comparisons span separate captures and can include run variation.

### M5 Pro / Clang 23.1.5 / -O2

| Algorithm           | apple-m1 | apple-m5 |
| ------------------- | -------: | -------: |
| `fambo_api`         |   +0.00% |   +0.31% |
| `fambo_inline`      |   +0.00% |   +0.44% |
| `fambo_next6`       |   +0.00% |   -0.04% |
| `fambo_next7`       |   +0.00% |   +0.19% |
| `tembo5_inline`     |   +0.00% |   +0.06% |
| `tembo5_lean_short` |   +0.00% |   +0.46% |
| `rapid_inline`      |   +0.00% |   +0.03% |

### M5 Pro / Clang 23.1.5 / -O3

| Algorithm           | apple-m1 | apple-m5 |
| ------------------- | -------: | -------: |
| `fambo_api`         |   +0.00% |   +0.24% |
| `fambo_inline`      |   +0.00% |   -3.77% |
| `fambo_next6`       |   +0.00% |   +0.07% |
| `fambo_next7`       |   +0.00% |   +0.40% |
| `tembo5_inline`     |   +0.00% |   -0.15% |
| `tembo5_lean_short` |   +0.00% |   +0.73% |
| `rapid_inline`      |   +0.00% |   -0.28% |

### Zen5 / GCC 15.2 / -O2

| Algorithm           | x86-64-v1 | x86-64-v2 | x86-64-v3 | x86-64-v4 |
| ------------------- | --------: | --------: | --------: | --------: |
| `fambo_api`         |    +0.00% |    -0.66% |    +0.93% |    -2.43% |
| `fambo_inline`      |    +0.00% |    -0.69% |    +4.22% |    -2.62% |
| `fambo_next6`       |    +0.00% |    -0.56% |    +2.17% |    +2.14% |
| `fambo_next7`       |    +0.00% |    -0.60% |    +0.68% |    +6.26% |
| `tembo5_inline`     |    +0.00% |    -0.73% |    -0.22% |    -0.16% |
| `tembo5_lean_short` |    +0.00% |    -0.64% |    +1.30% |    +0.55% |
| `rapid_inline`      |    +0.00% |    -0.62% |    +4.58% |    +7.92% |

### Zen5 / GCC 15.2 / -O3

| Algorithm           | x86-64-v1 | x86-64-v2 | x86-64-v3 | x86-64-v4 |
| ------------------- | --------: | --------: | --------: | --------: |
| `fambo_api`         |    +0.00% |    +0.06% |    +2.73% |    +4.21% |
| `fambo_inline`      |    +0.00% |    -0.03% |    +2.48% |    +4.50% |
| `fambo_next6`       |    +0.00% |    -0.00% |    +2.92% |    +9.44% |
| `fambo_next7`       |    +0.00% |    +0.01% |    +2.20% |    +4.98% |
| `tembo5_inline`     |    +0.00% |    -0.06% |    +0.23% |    +3.67% |
| `tembo5_lean_short` |    +0.00% |    +0.03% |    +1.60% |    +1.95% |
| `rapid_inline`      |    +0.00% |    +0.00% |    +5.53% |   +11.74% |

### Zen5 / Clang 23.1.7 / -O2

| Algorithm           | x86-64-v1 | x86-64-v2 | x86-64-v3 | x86-64-v4 |
| ------------------- | --------: | --------: | --------: | --------: |
| `fambo_api`         |    +0.00% |    -1.69% |    -1.88% |    -0.38% |
| `fambo_inline`      |    +0.00% |    +1.93% |    -0.76% |    -0.13% |
| `fambo_next6`       |    +0.00% |    -1.80% |    -2.51% |    -1.07% |
| `fambo_next7`       |    +0.00% |    -0.62% |    -4.66% |    +0.73% |
| `tembo5_inline`     |    +0.00% |    +1.74% |    -0.09% |    +0.45% |
| `tembo5_lean_short` |    +0.00% |    +0.32% |    -0.66% |    -0.78% |
| `rapid_inline`      |    +0.00% |    +0.45% |    +0.36% |    -2.46% |

### Zen5 / Clang 23.1.7 / -O3

| Algorithm           | x86-64-v1 | x86-64-v2 | x86-64-v3 | x86-64-v4 |
| ------------------- | --------: | --------: | --------: | --------: |
| `fambo_api`         |    +0.00% |    -0.01% |    +0.52% |    -0.86% |
| `fambo_inline`      |    +0.00% |    +0.09% |    -0.08% |    +1.08% |
| `fambo_next6`       |    +0.00% |    +0.07% |    -0.74% |    +0.50% |
| `fambo_next7`       |    +0.00% |    +0.09% |    -3.84% |    +1.05% |
| `tembo5_inline`     |    +0.00% |    -0.02% |    -0.48% |    +0.44% |
| `tembo5_lean_short` |    +0.00% |    +0.09% |    -0.80% |    -0.99% |
| `rapid_inline`      |    +0.00% |    +0.12% |    +1.41% |    -2.71% |

[All algorithms by compiler target](TARGETS.md)

## Protocol and retained evidence

- Twenty separate configurations; all 59 algorithms, 72 exact sizes and 18 mixed cases in each. Both ordinary rapidhash and the forced-inline rapid control are measured anew in every executable.
- Eleven randomized interleaved repetitions; 0.005 s minimum per repetition, seed 5381, exceptions disabled, C++23. All raw observations, sources, commands, timestamps and fingerprints remain in `captures/`. CPU selects the lowest observations; throughput independently selects the highest.
- The timed-loop source converts owned `std::string` inputs to `std::string_view`. The [preconstructed-view experiment](../hash_remeasure_20261231/README.md#caller-profile) retains its separate default-target measurements. The compiler controls actual metadata loads and hoisting.
- Builds and differential checks finish before timings on each host. Timings run serially. M5 measurements were restarted in full after the user declared the host free; interrupted captures are excluded.
- Target and optimization comparisons use separate captures and can include run variation. Algorithm-versus-rapid comparisons use the same executable and interleaved capture. Fastest-observation summaries do not establish statistical significance.
- The source registry and all C++ implementation headers match across profiles. Compiler and benchmark-library fingerprints match within each machine/compiler family. The associated lane study checks 787,008 inputs per implementation in all twenty configurations.
- Four adjacent HTML files retain all sample means and work from `file://` without a server or data fetch. Changing CPU targets may navigate to an adjacent file. Keep the four files together for offline use. Bookmarks, algorithms, averaging, ranges, baseline and highlight survive navigation.
- The [data-format size comparison](DATA_FORMATS.md) records equal-precision compressed-column and SQLite payloads with gzip and zstd. It does not add a browser dependency.
- Viewer values retain the established five-significant-digit/four-decimal display precision. CSV parts retain nine decimal places. Every generated artifact remains below 500 KiB.
- Algorithm quality, licensing and notices remain those recorded for each implementation. MBO candidates remain experimental; no production algorithm, hash value or default changes.

Regenerate with `python3 mbo/hash/measurements/hash_targets_20261231/generate_report.py`.

## Charts and complete CSVs

### M5 Pro / Clang 23.1.5 / apple-m1 / -O2

[Relative CPU](visualizer.html#profile=registry-macos-apple-m1-o2&workload=exact)

[17–64-byte CPU](visualizer.html#profile=registry-macos-apple-m1-o2&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=registry-macos-apple-m1-o2&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=registry-macos-apple-m1-o2&workload=web)

[registry-macos-apple-m1-o2-exact-00](visualizer.html#profile=registry-macos-apple-m1-o2&workload=exact) · [registry-macos-apple-m1-o2-exact-01](visualizer.html#profile=registry-macos-apple-m1-o2&workload=exact) · [registry-macos-apple-m1-o2-exact-02](visualizer.html#profile=registry-macos-apple-m1-o2&workload=exact) · [registry-macos-apple-m1-o2-short-00](visualizer.html#profile=registry-macos-apple-m1-o2&workload=short) · [registry-macos-apple-m1-o2-web-00](visualizer.html#profile=registry-macos-apple-m1-o2&workload=web)

### M5 Pro / Clang 23.1.5 / apple-m1 / -O3

[Relative CPU](visualizer.html#profile=registry-macos-apple-m1-o3&workload=exact)

[17–64-byte CPU](visualizer.html#profile=registry-macos-apple-m1-o3&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=registry-macos-apple-m1-o3&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=registry-macos-apple-m1-o3&workload=web)

[registry-macos-apple-m1-o3-exact-00](visualizer.html#profile=registry-macos-apple-m1-o3&workload=exact) · [registry-macos-apple-m1-o3-exact-01](visualizer.html#profile=registry-macos-apple-m1-o3&workload=exact) · [registry-macos-apple-m1-o3-exact-02](visualizer.html#profile=registry-macos-apple-m1-o3&workload=exact) · [registry-macos-apple-m1-o3-short-00](visualizer.html#profile=registry-macos-apple-m1-o3&workload=short) · [registry-macos-apple-m1-o3-web-00](visualizer.html#profile=registry-macos-apple-m1-o3&workload=web)

### M5 Pro / Clang 23.1.5 / apple-m5 / -O2

[Relative CPU](advanced.html#profile=registry-macos-apple-m5-o2&workload=exact)

[17–64-byte CPU](advanced.html#profile=registry-macos-apple-m5-o2&workload=exact&minimum=17&maximum=64) · [Bulk throughput](advanced.html#profile=registry-macos-apple-m5-o2&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](advanced.html#profile=registry-macos-apple-m5-o2&workload=web)

[registry-macos-apple-m5-o2-exact-00](advanced.html#profile=registry-macos-apple-m5-o2&workload=exact) · [registry-macos-apple-m5-o2-exact-01](advanced.html#profile=registry-macos-apple-m5-o2&workload=exact) · [registry-macos-apple-m5-o2-exact-02](advanced.html#profile=registry-macos-apple-m5-o2&workload=exact) · [registry-macos-apple-m5-o2-short-00](advanced.html#profile=registry-macos-apple-m5-o2&workload=short) · [registry-macos-apple-m5-o2-web-00](advanced.html#profile=registry-macos-apple-m5-o2&workload=web)

### M5 Pro / Clang 23.1.5 / apple-m5 / -O3

[Relative CPU](advanced.html#profile=registry-macos-apple-m5-o3&workload=exact)

[17–64-byte CPU](advanced.html#profile=registry-macos-apple-m5-o3&workload=exact&minimum=17&maximum=64) · [Bulk throughput](advanced.html#profile=registry-macos-apple-m5-o3&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](advanced.html#profile=registry-macos-apple-m5-o3&workload=web)

[registry-macos-apple-m5-o3-exact-00](advanced.html#profile=registry-macos-apple-m5-o3&workload=exact) · [registry-macos-apple-m5-o3-exact-01](advanced.html#profile=registry-macos-apple-m5-o3&workload=exact) · [registry-macos-apple-m5-o3-exact-02](advanced.html#profile=registry-macos-apple-m5-o3&workload=exact) · [registry-macos-apple-m5-o3-short-00](advanced.html#profile=registry-macos-apple-m5-o3&workload=short) · [registry-macos-apple-m5-o3-web-00](advanced.html#profile=registry-macos-apple-m5-o3&workload=web)

### Zen5 / GCC 15.2 / x86-64-v1 / -O2

[Relative CPU](visualizer.html#profile=registry-linux-gcc-x86-64-v1-o2&workload=exact)

[17–64-byte CPU](visualizer.html#profile=registry-linux-gcc-x86-64-v1-o2&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=registry-linux-gcc-x86-64-v1-o2&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=registry-linux-gcc-x86-64-v1-o2&workload=web)

[registry-linux-gcc-x86-64-v1-o2-exact-00](visualizer.html#profile=registry-linux-gcc-x86-64-v1-o2&workload=exact) · [registry-linux-gcc-x86-64-v1-o2-exact-01](visualizer.html#profile=registry-linux-gcc-x86-64-v1-o2&workload=exact) · [registry-linux-gcc-x86-64-v1-o2-exact-02](visualizer.html#profile=registry-linux-gcc-x86-64-v1-o2&workload=exact) · [registry-linux-gcc-x86-64-v1-o2-short-00](visualizer.html#profile=registry-linux-gcc-x86-64-v1-o2&workload=short) · [registry-linux-gcc-x86-64-v1-o2-web-00](visualizer.html#profile=registry-linux-gcc-x86-64-v1-o2&workload=web)

### Zen5 / GCC 15.2 / x86-64-v1 / -O3

[Relative CPU](visualizer.html#profile=registry-linux-gcc-x86-64-v1-o3&workload=exact)

[17–64-byte CPU](visualizer.html#profile=registry-linux-gcc-x86-64-v1-o3&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=registry-linux-gcc-x86-64-v1-o3&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=registry-linux-gcc-x86-64-v1-o3&workload=web)

[registry-linux-gcc-x86-64-v1-o3-exact-00](visualizer.html#profile=registry-linux-gcc-x86-64-v1-o3&workload=exact) · [registry-linux-gcc-x86-64-v1-o3-exact-01](visualizer.html#profile=registry-linux-gcc-x86-64-v1-o3&workload=exact) · [registry-linux-gcc-x86-64-v1-o3-exact-02](visualizer.html#profile=registry-linux-gcc-x86-64-v1-o3&workload=exact) · [registry-linux-gcc-x86-64-v1-o3-short-00](visualizer.html#profile=registry-linux-gcc-x86-64-v1-o3&workload=short) · [registry-linux-gcc-x86-64-v1-o3-web-00](visualizer.html#profile=registry-linux-gcc-x86-64-v1-o3&workload=web)

### Zen5 / GCC 15.2 / x86-64-v2 / -O2

[Relative CPU](advanced.html#profile=registry-linux-gcc-x86-64-v2-o2&workload=exact)

[17–64-byte CPU](advanced.html#profile=registry-linux-gcc-x86-64-v2-o2&workload=exact&minimum=17&maximum=64) · [Bulk throughput](advanced.html#profile=registry-linux-gcc-x86-64-v2-o2&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](advanced.html#profile=registry-linux-gcc-x86-64-v2-o2&workload=web)

[registry-linux-gcc-x86-64-v2-o2-exact-00](advanced.html#profile=registry-linux-gcc-x86-64-v2-o2&workload=exact) · [registry-linux-gcc-x86-64-v2-o2-exact-01](advanced.html#profile=registry-linux-gcc-x86-64-v2-o2&workload=exact) · [registry-linux-gcc-x86-64-v2-o2-exact-02](advanced.html#profile=registry-linux-gcc-x86-64-v2-o2&workload=exact) · [registry-linux-gcc-x86-64-v2-o2-short-00](advanced.html#profile=registry-linux-gcc-x86-64-v2-o2&workload=short) · [registry-linux-gcc-x86-64-v2-o2-web-00](advanced.html#profile=registry-linux-gcc-x86-64-v2-o2&workload=web)

### Zen5 / GCC 15.2 / x86-64-v2 / -O3

[Relative CPU](advanced.html#profile=registry-linux-gcc-x86-64-v2-o3&workload=exact)

[17–64-byte CPU](advanced.html#profile=registry-linux-gcc-x86-64-v2-o3&workload=exact&minimum=17&maximum=64) · [Bulk throughput](advanced.html#profile=registry-linux-gcc-x86-64-v2-o3&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](advanced.html#profile=registry-linux-gcc-x86-64-v2-o3&workload=web)

[registry-linux-gcc-x86-64-v2-o3-exact-00](advanced.html#profile=registry-linux-gcc-x86-64-v2-o3&workload=exact) · [registry-linux-gcc-x86-64-v2-o3-exact-01](advanced.html#profile=registry-linux-gcc-x86-64-v2-o3&workload=exact) · [registry-linux-gcc-x86-64-v2-o3-exact-02](advanced.html#profile=registry-linux-gcc-x86-64-v2-o3&workload=exact) · [registry-linux-gcc-x86-64-v2-o3-short-00](advanced.html#profile=registry-linux-gcc-x86-64-v2-o3&workload=short) · [registry-linux-gcc-x86-64-v2-o3-web-00](advanced.html#profile=registry-linux-gcc-x86-64-v2-o3&workload=web)

### Zen5 / GCC 15.2 / x86-64-v3 / -O2

[Relative CPU](v3.html#profile=registry-linux-gcc-x86-64-v3-o2&workload=exact)

[17–64-byte CPU](v3.html#profile=registry-linux-gcc-x86-64-v3-o2&workload=exact&minimum=17&maximum=64) · [Bulk throughput](v3.html#profile=registry-linux-gcc-x86-64-v3-o2&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](v3.html#profile=registry-linux-gcc-x86-64-v3-o2&workload=web)

[registry-linux-gcc-x86-64-v3-o2-exact-00](v3.html#profile=registry-linux-gcc-x86-64-v3-o2&workload=exact) · [registry-linux-gcc-x86-64-v3-o2-exact-01](v3.html#profile=registry-linux-gcc-x86-64-v3-o2&workload=exact) · [registry-linux-gcc-x86-64-v3-o2-exact-02](v3.html#profile=registry-linux-gcc-x86-64-v3-o2&workload=exact) · [registry-linux-gcc-x86-64-v3-o2-short-00](v3.html#profile=registry-linux-gcc-x86-64-v3-o2&workload=short) · [registry-linux-gcc-x86-64-v3-o2-web-00](v3.html#profile=registry-linux-gcc-x86-64-v3-o2&workload=web)

### Zen5 / GCC 15.2 / x86-64-v3 / -O3

[Relative CPU](v3.html#profile=registry-linux-gcc-x86-64-v3-o3&workload=exact)

[17–64-byte CPU](v3.html#profile=registry-linux-gcc-x86-64-v3-o3&workload=exact&minimum=17&maximum=64) · [Bulk throughput](v3.html#profile=registry-linux-gcc-x86-64-v3-o3&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](v3.html#profile=registry-linux-gcc-x86-64-v3-o3&workload=web)

[registry-linux-gcc-x86-64-v3-o3-exact-00](v3.html#profile=registry-linux-gcc-x86-64-v3-o3&workload=exact) · [registry-linux-gcc-x86-64-v3-o3-exact-01](v3.html#profile=registry-linux-gcc-x86-64-v3-o3&workload=exact) · [registry-linux-gcc-x86-64-v3-o3-exact-02](v3.html#profile=registry-linux-gcc-x86-64-v3-o3&workload=exact) · [registry-linux-gcc-x86-64-v3-o3-short-00](v3.html#profile=registry-linux-gcc-x86-64-v3-o3&workload=short) · [registry-linux-gcc-x86-64-v3-o3-web-00](v3.html#profile=registry-linux-gcc-x86-64-v3-o3&workload=web)

### Zen5 / GCC 15.2 / x86-64-v4 / -O2

[Relative CPU](v4.html#profile=registry-linux-gcc-x86-64-v4-o2&workload=exact)

[17–64-byte CPU](v4.html#profile=registry-linux-gcc-x86-64-v4-o2&workload=exact&minimum=17&maximum=64) · [Bulk throughput](v4.html#profile=registry-linux-gcc-x86-64-v4-o2&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](v4.html#profile=registry-linux-gcc-x86-64-v4-o2&workload=web)

[registry-linux-gcc-x86-64-v4-o2-exact-00](v4.html#profile=registry-linux-gcc-x86-64-v4-o2&workload=exact) · [registry-linux-gcc-x86-64-v4-o2-exact-01](v4.html#profile=registry-linux-gcc-x86-64-v4-o2&workload=exact) · [registry-linux-gcc-x86-64-v4-o2-exact-02](v4.html#profile=registry-linux-gcc-x86-64-v4-o2&workload=exact) · [registry-linux-gcc-x86-64-v4-o2-short-00](v4.html#profile=registry-linux-gcc-x86-64-v4-o2&workload=short) · [registry-linux-gcc-x86-64-v4-o2-web-00](v4.html#profile=registry-linux-gcc-x86-64-v4-o2&workload=web)

### Zen5 / GCC 15.2 / x86-64-v4 / -O3

[Relative CPU](v4.html#profile=registry-linux-gcc-x86-64-v4-o3&workload=exact)

[17–64-byte CPU](v4.html#profile=registry-linux-gcc-x86-64-v4-o3&workload=exact&minimum=17&maximum=64) · [Bulk throughput](v4.html#profile=registry-linux-gcc-x86-64-v4-o3&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](v4.html#profile=registry-linux-gcc-x86-64-v4-o3&workload=web)

[registry-linux-gcc-x86-64-v4-o3-exact-00](v4.html#profile=registry-linux-gcc-x86-64-v4-o3&workload=exact) · [registry-linux-gcc-x86-64-v4-o3-exact-01](v4.html#profile=registry-linux-gcc-x86-64-v4-o3&workload=exact) · [registry-linux-gcc-x86-64-v4-o3-exact-02](v4.html#profile=registry-linux-gcc-x86-64-v4-o3&workload=exact) · [registry-linux-gcc-x86-64-v4-o3-short-00](v4.html#profile=registry-linux-gcc-x86-64-v4-o3&workload=short) · [registry-linux-gcc-x86-64-v4-o3-web-00](v4.html#profile=registry-linux-gcc-x86-64-v4-o3&workload=web)

### Zen5 / Clang 23.1.7 / x86-64-v1 / -O2

[Relative CPU](visualizer.html#profile=registry-linux-clang-x86-64-v1-o2&workload=exact)

[17–64-byte CPU](visualizer.html#profile=registry-linux-clang-x86-64-v1-o2&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=registry-linux-clang-x86-64-v1-o2&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=registry-linux-clang-x86-64-v1-o2&workload=web)

[registry-linux-clang-x86-64-v1-o2-exact-00](visualizer.html#profile=registry-linux-clang-x86-64-v1-o2&workload=exact) · [registry-linux-clang-x86-64-v1-o2-exact-01](visualizer.html#profile=registry-linux-clang-x86-64-v1-o2&workload=exact) · [registry-linux-clang-x86-64-v1-o2-exact-02](visualizer.html#profile=registry-linux-clang-x86-64-v1-o2&workload=exact) · [registry-linux-clang-x86-64-v1-o2-short-00](visualizer.html#profile=registry-linux-clang-x86-64-v1-o2&workload=short) · [registry-linux-clang-x86-64-v1-o2-web-00](visualizer.html#profile=registry-linux-clang-x86-64-v1-o2&workload=web)

### Zen5 / Clang 23.1.7 / x86-64-v1 / -O3

[Relative CPU](visualizer.html#profile=registry-linux-clang-x86-64-v1-o3&workload=exact)

[17–64-byte CPU](visualizer.html#profile=registry-linux-clang-x86-64-v1-o3&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=registry-linux-clang-x86-64-v1-o3&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=registry-linux-clang-x86-64-v1-o3&workload=web)

[registry-linux-clang-x86-64-v1-o3-exact-00](visualizer.html#profile=registry-linux-clang-x86-64-v1-o3&workload=exact) · [registry-linux-clang-x86-64-v1-o3-exact-01](visualizer.html#profile=registry-linux-clang-x86-64-v1-o3&workload=exact) · [registry-linux-clang-x86-64-v1-o3-exact-02](visualizer.html#profile=registry-linux-clang-x86-64-v1-o3&workload=exact) · [registry-linux-clang-x86-64-v1-o3-short-00](visualizer.html#profile=registry-linux-clang-x86-64-v1-o3&workload=short) · [registry-linux-clang-x86-64-v1-o3-web-00](visualizer.html#profile=registry-linux-clang-x86-64-v1-o3&workload=web)

### Zen5 / Clang 23.1.7 / x86-64-v2 / -O2

[Relative CPU](advanced.html#profile=registry-linux-clang-x86-64-v2-o2&workload=exact)

[17–64-byte CPU](advanced.html#profile=registry-linux-clang-x86-64-v2-o2&workload=exact&minimum=17&maximum=64) · [Bulk throughput](advanced.html#profile=registry-linux-clang-x86-64-v2-o2&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](advanced.html#profile=registry-linux-clang-x86-64-v2-o2&workload=web)

[registry-linux-clang-x86-64-v2-o2-exact-00](advanced.html#profile=registry-linux-clang-x86-64-v2-o2&workload=exact) · [registry-linux-clang-x86-64-v2-o2-exact-01](advanced.html#profile=registry-linux-clang-x86-64-v2-o2&workload=exact) · [registry-linux-clang-x86-64-v2-o2-exact-02](advanced.html#profile=registry-linux-clang-x86-64-v2-o2&workload=exact) · [registry-linux-clang-x86-64-v2-o2-short-00](advanced.html#profile=registry-linux-clang-x86-64-v2-o2&workload=short) · [registry-linux-clang-x86-64-v2-o2-web-00](advanced.html#profile=registry-linux-clang-x86-64-v2-o2&workload=web)

### Zen5 / Clang 23.1.7 / x86-64-v2 / -O3

[Relative CPU](advanced.html#profile=registry-linux-clang-x86-64-v2-o3&workload=exact)

[17–64-byte CPU](advanced.html#profile=registry-linux-clang-x86-64-v2-o3&workload=exact&minimum=17&maximum=64) · [Bulk throughput](advanced.html#profile=registry-linux-clang-x86-64-v2-o3&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](advanced.html#profile=registry-linux-clang-x86-64-v2-o3&workload=web)

[registry-linux-clang-x86-64-v2-o3-exact-00](advanced.html#profile=registry-linux-clang-x86-64-v2-o3&workload=exact) · [registry-linux-clang-x86-64-v2-o3-exact-01](advanced.html#profile=registry-linux-clang-x86-64-v2-o3&workload=exact) · [registry-linux-clang-x86-64-v2-o3-exact-02](advanced.html#profile=registry-linux-clang-x86-64-v2-o3&workload=exact) · [registry-linux-clang-x86-64-v2-o3-short-00](advanced.html#profile=registry-linux-clang-x86-64-v2-o3&workload=short) · [registry-linux-clang-x86-64-v2-o3-web-00](advanced.html#profile=registry-linux-clang-x86-64-v2-o3&workload=web)

### Zen5 / Clang 23.1.7 / x86-64-v3 / -O2

[Relative CPU](v3.html#profile=registry-linux-clang-x86-64-v3-o2&workload=exact)

[17–64-byte CPU](v3.html#profile=registry-linux-clang-x86-64-v3-o2&workload=exact&minimum=17&maximum=64) · [Bulk throughput](v3.html#profile=registry-linux-clang-x86-64-v3-o2&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](v3.html#profile=registry-linux-clang-x86-64-v3-o2&workload=web)

[registry-linux-clang-x86-64-v3-o2-exact-00](v3.html#profile=registry-linux-clang-x86-64-v3-o2&workload=exact) · [registry-linux-clang-x86-64-v3-o2-exact-01](v3.html#profile=registry-linux-clang-x86-64-v3-o2&workload=exact) · [registry-linux-clang-x86-64-v3-o2-exact-02](v3.html#profile=registry-linux-clang-x86-64-v3-o2&workload=exact) · [registry-linux-clang-x86-64-v3-o2-short-00](v3.html#profile=registry-linux-clang-x86-64-v3-o2&workload=short) · [registry-linux-clang-x86-64-v3-o2-web-00](v3.html#profile=registry-linux-clang-x86-64-v3-o2&workload=web)

### Zen5 / Clang 23.1.7 / x86-64-v3 / -O3

[Relative CPU](v3.html#profile=registry-linux-clang-x86-64-v3-o3&workload=exact)

[17–64-byte CPU](v3.html#profile=registry-linux-clang-x86-64-v3-o3&workload=exact&minimum=17&maximum=64) · [Bulk throughput](v3.html#profile=registry-linux-clang-x86-64-v3-o3&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](v3.html#profile=registry-linux-clang-x86-64-v3-o3&workload=web)

[registry-linux-clang-x86-64-v3-o3-exact-00](v3.html#profile=registry-linux-clang-x86-64-v3-o3&workload=exact) · [registry-linux-clang-x86-64-v3-o3-exact-01](v3.html#profile=registry-linux-clang-x86-64-v3-o3&workload=exact) · [registry-linux-clang-x86-64-v3-o3-exact-02](v3.html#profile=registry-linux-clang-x86-64-v3-o3&workload=exact) · [registry-linux-clang-x86-64-v3-o3-short-00](v3.html#profile=registry-linux-clang-x86-64-v3-o3&workload=short) · [registry-linux-clang-x86-64-v3-o3-web-00](v3.html#profile=registry-linux-clang-x86-64-v3-o3&workload=web)

### Zen5 / Clang 23.1.7 / x86-64-v4 / -O2

[Relative CPU](v4.html#profile=registry-linux-clang-x86-64-v4-o2&workload=exact)

[17–64-byte CPU](v4.html#profile=registry-linux-clang-x86-64-v4-o2&workload=exact&minimum=17&maximum=64) · [Bulk throughput](v4.html#profile=registry-linux-clang-x86-64-v4-o2&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](v4.html#profile=registry-linux-clang-x86-64-v4-o2&workload=web)

[registry-linux-clang-x86-64-v4-o2-exact-00](v4.html#profile=registry-linux-clang-x86-64-v4-o2&workload=exact) · [registry-linux-clang-x86-64-v4-o2-exact-01](v4.html#profile=registry-linux-clang-x86-64-v4-o2&workload=exact) · [registry-linux-clang-x86-64-v4-o2-exact-02](v4.html#profile=registry-linux-clang-x86-64-v4-o2&workload=exact) · [registry-linux-clang-x86-64-v4-o2-short-00](v4.html#profile=registry-linux-clang-x86-64-v4-o2&workload=short) · [registry-linux-clang-x86-64-v4-o2-web-00](v4.html#profile=registry-linux-clang-x86-64-v4-o2&workload=web)

### Zen5 / Clang 23.1.7 / x86-64-v4 / -O3

[Relative CPU](v4.html#profile=registry-linux-clang-x86-64-v4-o3&workload=exact)

[17–64-byte CPU](v4.html#profile=registry-linux-clang-x86-64-v4-o3&workload=exact&minimum=17&maximum=64) · [Bulk throughput](v4.html#profile=registry-linux-clang-x86-64-v4-o3&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](v4.html#profile=registry-linux-clang-x86-64-v4-o3&workload=web)

[registry-linux-clang-x86-64-v4-o3-exact-00](v4.html#profile=registry-linux-clang-x86-64-v4-o3&workload=exact) · [registry-linux-clang-x86-64-v4-o3-exact-01](v4.html#profile=registry-linux-clang-x86-64-v4-o3&workload=exact) · [registry-linux-clang-x86-64-v4-o3-exact-02](v4.html#profile=registry-linux-clang-x86-64-v4-o3&workload=exact) · [registry-linux-clang-x86-64-v4-o3-short-00](v4.html#profile=registry-linux-clang-x86-64-v4-o3&workload=short) · [registry-linux-clang-x86-64-v4-o3-web-00](v4.html#profile=registry-linux-clang-x86-64-v4-o3&workload=web)
