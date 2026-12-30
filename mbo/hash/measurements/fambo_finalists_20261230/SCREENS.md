# Bounded layout screens

These screens selected the confirmation set; they are not the longer final measurements.
Each screen uses nine randomized repetitions and a 0.005-second minimum sample time.
The first screen measures 18 entries at 64 exact sizes plus 18 mixed workloads. The extended
screen measures 13 entries at 72 exact sizes plus 18 mixed workloads. Comparisons below use
the unchanged directly inlined Fambo kernel in the same executable.

Considered: unroll factors one, two, and four; a separated long kernel; explicit medium-prefix
dispatch; a small/medium/large split at 512 bytes; six/seven-lane output-preserving backends;
and eight/twelve-lane bulk algorithms. Separate kernels and split dispatch were not retained
for confirmation because they did not show a consistent workload advantage. Loop layout and
medium dispatch remain compiler-sensitive; the independent confirmation checks that sensitivity.

| Screen                  |              Algorithm | Exact CPU vs inline Fambo | Short CPU vs inline Fambo | Web CPU vs inline Fambo |
| ----------------------- | ---------------------: | ------------------------: | ------------------------: | ----------------------: |
| bulk-screen-linux-clang |         `fambo12_bulk` |                    -2.30% |                    +0.86% |                  +7.37% |
| bulk-screen-linux-clang |      `fambo6_dispatch` |                    -6.38% |                    -0.13% |                  +3.49% |
| bulk-screen-linux-clang |         `fambo6_split` |                    -1.12% |                    +0.52% |                  +4.71% |
| bulk-screen-linux-clang |            `fambo6_u1` |                    -5.27% |                    +1.51% |                  +3.46% |
| bulk-screen-linux-clang |         `fambo7_split` |                    +1.39% |                    +2.49% |                  +8.19% |
| bulk-screen-linux-clang |          `fambo8_bulk` |                    +0.60% |                    +3.24% |                  +8.74% |
| bulk-screen-linux-clang |            `fambo_api` |                    -2.14% |                    +0.35% |                  +0.15% |
| bulk-screen-linux-clang |         `fambo_inline` |                    +0.00% |                    +0.00% |                  +0.00% |
| bulk-screen-linux-clang |          `fambo_next6` |                    -1.84% |                    +0.98% |                  +3.86% |
| bulk-screen-linux-clang |          `fambo_next7` |                    -0.69% |                    +5.39% |                  +9.09% |
| bulk-screen-linux-clang |        `tembo4_inline` |                    -2.49% |                    +1.66% |                  +0.56% |
| bulk-screen-linux-clang |        `tembo5_inline` |                    -3.13% |                    +0.37% |                  +0.56% |
| bulk-screen-linux-gcc   |         `fambo12_bulk` |                    +5.91% |                    -4.58% |                  -0.81% |
| bulk-screen-linux-gcc   |      `fambo6_dispatch` |                    -0.04% |                    -2.17% |                  +1.07% |
| bulk-screen-linux-gcc   |         `fambo6_split` |                    +0.09% |                    -2.08% |                  -0.83% |
| bulk-screen-linux-gcc   |            `fambo6_u1` |                    -6.76% |                    -3.77% |                  -3.44% |
| bulk-screen-linux-gcc   |         `fambo7_split` |                    -2.10% |                    -3.09% |                  -0.79% |
| bulk-screen-linux-gcc   |          `fambo8_bulk` |                    +9.71% |                    -0.61% |                  +2.07% |
| bulk-screen-linux-gcc   |            `fambo_api` |                    +1.60% |                    +2.29% |                  +0.32% |
| bulk-screen-linux-gcc   |         `fambo_inline` |                    +0.00% |                    +0.00% |                  +0.00% |
| bulk-screen-linux-gcc   |          `fambo_next6` |                    +5.68% |                    -3.78% |                  -2.69% |
| bulk-screen-linux-gcc   |          `fambo_next7` |                    +0.58% |                    -4.72% |                  -3.40% |
| bulk-screen-linux-gcc   |        `tembo4_inline` |                    +0.70% |                    +0.09% |                  -1.10% |
| bulk-screen-linux-gcc   |        `tembo5_inline` |                    -4.60% |                    -4.51% |                  -6.70% |
| bulk-screen-macos       |         `fambo12_bulk` |                   -10.82% |                   -11.98% |                  -0.08% |
| bulk-screen-macos       |      `fambo6_dispatch` |                   -10.68% |                   -15.96% |                  -3.16% |
| bulk-screen-macos       |         `fambo6_split` |                    -8.97% |                   -14.06% |                  -3.19% |
| bulk-screen-macos       |            `fambo6_u1` |                    -9.32% |                   -10.76% |                  -2.38% |
| bulk-screen-macos       |         `fambo7_split` |                   -10.15% |                   -14.04% |                  -2.52% |
| bulk-screen-macos       |          `fambo8_bulk` |                   -11.59% |                   -15.29% |                  -4.60% |
| bulk-screen-macos       |            `fambo_api` |                    -0.81% |                   -10.85% |                  -3.24% |
| bulk-screen-macos       |         `fambo_inline` |                    +0.00% |                    +0.00% |                  +0.00% |
| bulk-screen-macos       |          `fambo_next6` |                   -11.21% |                   -15.41% |                  -4.59% |
| bulk-screen-macos       |          `fambo_next7` |                   -12.86% |                   -15.58% |                  -4.80% |
| bulk-screen-macos       |        `tembo4_inline` |                    -2.39% |                    -5.56% |                  -1.09% |
| bulk-screen-macos       |        `tembo5_inline` |                    -5.44% |                    -9.94% |                  -2.96% |
| screen-linux-clang      |      `fambo6_dispatch` |                    +2.40% |                    -1.29% |                  +1.78% |
| screen-linux-clang      |      `fambo6_separate` |                    +1.64% |                    -0.87% |                  +4.91% |
| screen-linux-clang      |            `fambo6_u1` |                    -1.40% |                    -0.40% |                  +1.46% |
| screen-linux-clang      |            `fambo6_u2` |                    -1.95% |                    -0.79% |                  +1.40% |
| screen-linux-clang      |      `fambo7_dispatch` |                    +3.30% |                    -1.89% |                  +3.55% |
| screen-linux-clang      |      `fambo7_separate` |                    +2.01% |                    -0.75% |                  +5.59% |
| screen-linux-clang      |            `fambo7_u1` |                    -0.54% |                    -0.77% |                  +2.60% |
| screen-linux-clang      |            `fambo7_u2` |                    -0.40% |                    -1.01% |                  +2.04% |
| screen-linux-clang      |            `fambo_api` |                    +6.41% |                    -1.75% |                  -1.75% |
| screen-linux-clang      | `fambo_facade_control` |                   +35.98% |                   +41.56% |                 +24.21% |
| screen-linux-clang      |         `fambo_inline` |                    +0.00% |                    +0.00% |                  +0.00% |
| screen-linux-clang      |          `fambo_next6` |                    -2.41% |                    -0.95% |                  +1.59% |
| screen-linux-clang      |          `fambo_next7` |                    +5.50% |                    +3.29% |                  +7.14% |
| screen-linux-clang      |        `tembo4_inline` |                    -1.64% |                    -1.62% |                  -3.27% |
| screen-linux-clang      |    `tembo4_mul_inline` |                    +2.61% |                    -1.93% |                  -1.78% |
| screen-linux-clang      |        `tembo5_inline` |                    +5.35% |                    -0.25% |                  +0.89% |
| screen-linux-gcc        |      `fambo6_dispatch` |                    +8.48% |                    -4.65% |                  +0.44% |
| screen-linux-gcc        |      `fambo6_separate` |                    +1.78% |                    -9.38% |                  -0.45% |
| screen-linux-gcc        |            `fambo6_u1` |                    -5.36% |                    -6.29% |                  -3.65% |
| screen-linux-gcc        |            `fambo6_u2` |                    +5.60% |                    -2.98% |                  +0.10% |
| screen-linux-gcc        |      `fambo7_dispatch` |                    +9.64% |                    -4.36% |                  +1.30% |
| screen-linux-gcc        |      `fambo7_separate` |                    +3.53% |                    -9.38% |                  +0.30% |
| screen-linux-gcc        |            `fambo7_u1` |                    -1.38% |                    -4.66% |                  -0.04% |
| screen-linux-gcc        |            `fambo7_u2` |                    +8.59% |                    -3.06% |                  +1.21% |
| screen-linux-gcc        |            `fambo_api` |                    +1.82% |                    -2.33% |                  -0.38% |
| screen-linux-gcc        | `fambo_facade_control` |                   +49.31% |                   +57.73% |                 +33.73% |
| screen-linux-gcc        |         `fambo_inline` |                    +0.00% |                    +0.00% |                  +0.00% |
| screen-linux-gcc        |          `fambo_next6` |                    +0.21% |                    -6.48% |                  -4.72% |
| screen-linux-gcc        |          `fambo_next7` |                    +1.27% |                    -6.83% |                  -3.60% |
| screen-linux-gcc        |        `tembo4_inline` |                    +0.75% |                    -2.20% |                  -1.53% |
| screen-linux-gcc        |    `tembo4_mul_inline` |                    +2.85% |                    -0.03% |                  +0.24% |
| screen-linux-gcc        |        `tembo5_inline` |                    -3.20% |                    -6.76% |                  -6.94% |
| screen-macos            |      `fambo6_dispatch` |                    -8.86% |                    -5.94% |                  +0.86% |
| screen-macos            |      `fambo6_separate` |                    -2.32% |                    +0.58% |                  +4.02% |
| screen-macos            |            `fambo6_u1` |                    -6.59% |                    +0.30% |                  +1.91% |
| screen-macos            |            `fambo6_u2` |                    -7.24% |                    +2.30% |                  +1.41% |
| screen-macos            |      `fambo7_dispatch` |                    -9.10% |                    -5.75% |                  +0.09% |
| screen-macos            |      `fambo7_separate` |                    -1.74% |                    -0.59% |                  +3.90% |
| screen-macos            |            `fambo7_u1` |                    -7.35% |                    -1.14% |                  +1.14% |
| screen-macos            |            `fambo7_u2` |                    -7.87% |                    -0.58% |                  +1.79% |
| screen-macos            |            `fambo_api` |                    +0.13% |                    +0.02% |                  +0.65% |
| screen-macos            | `fambo_facade_control` |                   +36.96% |                   +40.27% |                 +27.67% |
| screen-macos            |         `fambo_inline` |                    +0.00% |                    +0.00% |                  +0.00% |
| screen-macos            |          `fambo_next6` |                    -8.75% |                    -5.13% |                  -1.31% |
| screen-macos            |          `fambo_next7` |                    -9.46% |                    -5.36% |                  -1.27% |
| screen-macos            |        `tembo4_inline` |                    -1.80% |                    +0.76% |                  -0.40% |
| screen-macos            |    `tembo4_mul_inline` |                    -0.34% |                    +0.23% |                  +0.40% |
| screen-macos            |        `tembo5_inline` |                    -3.31% |                    +0.76% |                  +0.81% |

Each retained source archive includes the exact registry, generator, headers and workload code.
Provenance contains all nine repetitions, archive hashes, build/run commands and compiler/binary hashes.
