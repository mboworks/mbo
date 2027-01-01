# Rejected multiplication-free lane experiments

Chart and CSV links open the corresponding viewer selection. Use its SVG/CSV export controls. Raw repetitions, assembly and runner logs remain local research evidence.

All candidates in this table failed actual-source qualification. CPU values are relative to the matching clone control; negative uses less CPU. Bulk throughput uses 8 KiB–1 MiB; positive processes more bytes per second. Exact, Short and Web have equal weight in Overall CPU. Best 7/11 means.

| Machine / compiler    |  CPU target | Optimization |   Candidate |      Recorded quality | Overall CPU | Bulk throughput |
| --------------------- | ----------: | -----------: | ----------: | --------------------: | ----------: | --------------: |
| M5 Pro / Clang 23.1.5 |  `apple-m1` |          -O2 | `f6_arx_a1` | FAIL focused TwoBytes |      -1.22% |          +2.20% |
| M5 Pro / Clang 23.1.5 |  `apple-m1` |          -O2 | `f6_arx_a2` | FAIL focused TwoBytes |      -1.16% |          +4.93% |
| M5 Pro / Clang 23.1.5 |  `apple-m1` |          -O2 | `f6_arx_b1` | FAIL focused TwoBytes |      -0.13% |          +0.86% |
| M5 Pro / Clang 23.1.5 |  `apple-m1` |          -O2 | `f6_arx_b2` | FAIL focused TwoBytes |      -0.00% |          +1.90% |
| M5 Pro / Clang 23.1.5 |  `apple-m1` |          -O2 | `f6_arx_c1` | FAIL focused TwoBytes |      -0.32% |          -2.19% |
| M5 Pro / Clang 23.1.5 |  `apple-m1` |          -O2 | `f6_arx_c2` | FAIL focused TwoBytes |      +1.66% |          -7.04% |
| M5 Pro / Clang 23.1.5 |  `apple-m1` |          -O2 | `t5_arx_a1` | FAIL focused TwoBytes |      -1.91% |          +2.29% |
| M5 Pro / Clang 23.1.5 |  `apple-m1` |          -O2 | `t5_arx_a2` | FAIL focused TwoBytes |      -1.36% |          +4.49% |
| M5 Pro / Clang 23.1.5 |  `apple-m1` |          -O2 | `t5_arx_b1` | FAIL focused TwoBytes |      +3.05% |          +0.21% |
| M5 Pro / Clang 23.1.5 |  `apple-m1` |          -O2 | `t5_arx_b2` | FAIL focused TwoBytes |      +0.09% |          +0.34% |
| M5 Pro / Clang 23.1.5 |  `apple-m1` |          -O2 | `t5_arx_c1` |          FAIL 182/188 |      -0.00% |          -1.99% |
| M5 Pro / Clang 23.1.5 |  `apple-m1` |          -O2 | `t5_arx_c2` |          FAIL 182/188 |      +0.95% |          -5.21% |
| M5 Pro / Clang 23.1.5 |  `apple-m1` |          -O3 | `f6_arx_a1` | FAIL focused TwoBytes |      -0.67% |          +2.14% |
| M5 Pro / Clang 23.1.5 |  `apple-m1` |          -O3 | `f6_arx_a2` | FAIL focused TwoBytes |      +0.12% |          +4.79% |
| M5 Pro / Clang 23.1.5 |  `apple-m1` |          -O3 | `f6_arx_b1` | FAIL focused TwoBytes |      +0.83% |          +0.81% |
| M5 Pro / Clang 23.1.5 |  `apple-m1` |          -O3 | `f6_arx_b2` | FAIL focused TwoBytes |      +3.18% |          +1.88% |
| M5 Pro / Clang 23.1.5 |  `apple-m1` |          -O3 | `f6_arx_c1` | FAIL focused TwoBytes |      +1.04% |          -2.23% |
| M5 Pro / Clang 23.1.5 |  `apple-m1` |          -O3 | `f6_arx_c2` | FAIL focused TwoBytes |      +1.49% |          -7.09% |
| M5 Pro / Clang 23.1.5 |  `apple-m1` |          -O3 | `t5_arx_a1` | FAIL focused TwoBytes |      -0.70% |          +2.03% |
| M5 Pro / Clang 23.1.5 |  `apple-m1` |          -O3 | `t5_arx_a2` | FAIL focused TwoBytes |      -1.66% |          +4.27% |
| M5 Pro / Clang 23.1.5 |  `apple-m1` |          -O3 | `t5_arx_b1` | FAIL focused TwoBytes |      +0.77% |          +0.02% |
| M5 Pro / Clang 23.1.5 |  `apple-m1` |          -O3 | `t5_arx_b2` | FAIL focused TwoBytes |      +0.49% |          +0.09% |
| M5 Pro / Clang 23.1.5 |  `apple-m1` |          -O3 | `t5_arx_c1` |          FAIL 182/188 |      +1.48% |          -1.99% |
| M5 Pro / Clang 23.1.5 |  `apple-m1` |          -O3 | `t5_arx_c2` |          FAIL 182/188 |      +1.01% |          -5.40% |
| M5 Pro / Clang 23.1.5 |  `apple-m5` |          -O2 | `f6_arx_a1` | FAIL focused TwoBytes |      -1.87% |          +2.22% |
| M5 Pro / Clang 23.1.5 |  `apple-m5` |          -O2 | `f6_arx_a2` | FAIL focused TwoBytes |      -1.80% |          +4.95% |
| M5 Pro / Clang 23.1.5 |  `apple-m5` |          -O2 | `f6_arx_b1` | FAIL focused TwoBytes |      -0.49% |          +0.79% |
| M5 Pro / Clang 23.1.5 |  `apple-m5` |          -O2 | `f6_arx_b2` | FAIL focused TwoBytes |      -0.73% |          +1.95% |
| M5 Pro / Clang 23.1.5 |  `apple-m5` |          -O2 | `f6_arx_c1` | FAIL focused TwoBytes |      -0.63% |          -2.09% |
| M5 Pro / Clang 23.1.5 |  `apple-m5` |          -O2 | `f6_arx_c2` | FAIL focused TwoBytes |      +0.70% |          -6.97% |
| M5 Pro / Clang 23.1.5 |  `apple-m5` |          -O2 | `t5_arx_a1` | FAIL focused TwoBytes |      -0.52% |          +2.22% |
| M5 Pro / Clang 23.1.5 |  `apple-m5` |          -O2 | `t5_arx_a2` | FAIL focused TwoBytes |      -2.20% |          +4.35% |
| M5 Pro / Clang 23.1.5 |  `apple-m5` |          -O2 | `t5_arx_b1` | FAIL focused TwoBytes |      +4.27% |          +0.20% |
| M5 Pro / Clang 23.1.5 |  `apple-m5` |          -O2 | `t5_arx_b2` | FAIL focused TwoBytes |      -0.34% |          +0.19% |
| M5 Pro / Clang 23.1.5 |  `apple-m5` |          -O2 | `t5_arx_c1` |          FAIL 182/188 |      +0.94% |          -1.90% |
| M5 Pro / Clang 23.1.5 |  `apple-m5` |          -O2 | `t5_arx_c2` |          FAIL 182/188 |      +0.76% |          -5.31% |
| M5 Pro / Clang 23.1.5 |  `apple-m5` |          -O3 | `f6_arx_a1` | FAIL focused TwoBytes |      -1.27% |          +2.24% |
| M5 Pro / Clang 23.1.5 |  `apple-m5` |          -O3 | `f6_arx_a2` | FAIL focused TwoBytes |      -1.23% |          +4.93% |
| M5 Pro / Clang 23.1.5 |  `apple-m5` |          -O3 | `f6_arx_b1` | FAIL focused TwoBytes |      -0.04% |          +0.81% |
| M5 Pro / Clang 23.1.5 |  `apple-m5` |          -O3 | `f6_arx_b2` | FAIL focused TwoBytes |      -0.20% |          +1.84% |
| M5 Pro / Clang 23.1.5 |  `apple-m5` |          -O3 | `f6_arx_c1` | FAIL focused TwoBytes |      +0.71% |          -2.03% |
| M5 Pro / Clang 23.1.5 |  `apple-m5` |          -O3 | `f6_arx_c2` | FAIL focused TwoBytes |      +0.78% |          -6.95% |
| M5 Pro / Clang 23.1.5 |  `apple-m5` |          -O3 | `t5_arx_a1` | FAIL focused TwoBytes |      -1.66% |          +2.21% |
| M5 Pro / Clang 23.1.5 |  `apple-m5` |          -O3 | `t5_arx_a2` | FAIL focused TwoBytes |      -1.86% |          +4.45% |
| M5 Pro / Clang 23.1.5 |  `apple-m5` |          -O3 | `t5_arx_b1` | FAIL focused TwoBytes |      -0.90% |          +0.15% |
| M5 Pro / Clang 23.1.5 |  `apple-m5` |          -O3 | `t5_arx_b2` | FAIL focused TwoBytes |      -0.54% |          +0.18% |
| M5 Pro / Clang 23.1.5 |  `apple-m5` |          -O3 | `t5_arx_c1` |          FAIL 182/188 |      -0.22% |          -1.91% |
| M5 Pro / Clang 23.1.5 |  `apple-m5` |          -O3 | `t5_arx_c2` |          FAIL 182/188 |      +0.38% |          -5.32% |
| Zen5 / GCC 15.2       | `x86-64-v1` |          -O2 | `f6_arx_a1` | FAIL focused TwoBytes |      -1.87% |          +8.43% |
| Zen5 / GCC 15.2       | `x86-64-v1` |          -O2 | `f6_arx_a2` | FAIL focused TwoBytes |      -4.76% |         +12.64% |
| Zen5 / GCC 15.2       | `x86-64-v1` |          -O2 | `f6_arx_b1` | FAIL focused TwoBytes |      +1.94% |          -3.70% |
| Zen5 / GCC 15.2       | `x86-64-v1` |          -O2 | `f6_arx_b2` | FAIL focused TwoBytes |      +4.40% |          -8.41% |
| Zen5 / GCC 15.2       | `x86-64-v1` |          -O2 | `f6_arx_c1` | FAIL focused TwoBytes |      +2.51% |          -8.54% |
| Zen5 / GCC 15.2       | `x86-64-v1` |          -O2 | `f6_arx_c2` | FAIL focused TwoBytes |      +7.04% |         -18.22% |
| Zen5 / GCC 15.2       | `x86-64-v1` |          -O2 | `t5_arx_a1` | FAIL focused TwoBytes |      -0.80% |          +3.44% |
| Zen5 / GCC 15.2       | `x86-64-v1` |          -O2 | `t5_arx_a2` | FAIL focused TwoBytes |      -1.47% |          +6.87% |
| Zen5 / GCC 15.2       | `x86-64-v1` |          -O2 | `t5_arx_b1` | FAIL focused TwoBytes |      +0.11% |          +1.38% |
| Zen5 / GCC 15.2       | `x86-64-v1` |          -O2 | `t5_arx_b2` | FAIL focused TwoBytes |      +0.31% |          +0.56% |
| Zen5 / GCC 15.2       | `x86-64-v1` |          -O2 | `t5_arx_c1` |          FAIL 182/188 |      +0.88% |          -2.54% |
| Zen5 / GCC 15.2       | `x86-64-v1` |          -O2 | `t5_arx_c2` |          FAIL 182/188 |      +2.09% |         -10.95% |
| Zen5 / GCC 15.2       | `x86-64-v1` |          -O3 | `f6_arx_a1` | FAIL focused TwoBytes |      -1.89% |          +8.41% |
| Zen5 / GCC 15.2       | `x86-64-v1` |          -O3 | `f6_arx_a2` | FAIL focused TwoBytes |      -3.20% |         +12.53% |
| Zen5 / GCC 15.2       | `x86-64-v1` |          -O3 | `f6_arx_b1` | FAIL focused TwoBytes |      +1.43% |          -3.66% |
| Zen5 / GCC 15.2       | `x86-64-v1` |          -O3 | `f6_arx_b2` | FAIL focused TwoBytes |      +3.79% |          -8.44% |
| Zen5 / GCC 15.2       | `x86-64-v1` |          -O3 | `f6_arx_c1` | FAIL focused TwoBytes |      +1.93% |          -8.67% |
| Zen5 / GCC 15.2       | `x86-64-v1` |          -O3 | `f6_arx_c2` | FAIL focused TwoBytes |      +6.52% |         -18.26% |
| Zen5 / GCC 15.2       | `x86-64-v1` |          -O3 | `t5_arx_a1` | FAIL focused TwoBytes |      -1.57% |          +3.47% |
| Zen5 / GCC 15.2       | `x86-64-v1` |          -O3 | `t5_arx_a2` | FAIL focused TwoBytes |      -2.16% |          +6.92% |
| Zen5 / GCC 15.2       | `x86-64-v1` |          -O3 | `t5_arx_b1` | FAIL focused TwoBytes |      -0.38% |          +1.36% |
| Zen5 / GCC 15.2       | `x86-64-v1` |          -O3 | `t5_arx_b2` | FAIL focused TwoBytes |      -0.19% |          +0.58% |
| Zen5 / GCC 15.2       | `x86-64-v1` |          -O3 | `t5_arx_c1` |          FAIL 182/188 |      +0.35% |          -2.44% |
| Zen5 / GCC 15.2       | `x86-64-v1` |          -O3 | `t5_arx_c2` |          FAIL 182/188 |      +1.19% |         -10.93% |
| Zen5 / GCC 15.2       | `x86-64-v4` |          -O2 | `f6_arx_a1` | FAIL focused TwoBytes |      -2.19% |          +7.64% |
| Zen5 / GCC 15.2       | `x86-64-v4` |          -O2 | `f6_arx_a2` | FAIL focused TwoBytes |      -9.38% |         +11.29% |
| Zen5 / GCC 15.2       | `x86-64-v4` |          -O2 | `f6_arx_b1` | FAIL focused TwoBytes |      -3.90% |          -3.17% |
| Zen5 / GCC 15.2       | `x86-64-v4` |          -O2 | `f6_arx_b2` | FAIL focused TwoBytes |      +0.64% |          -5.89% |
| Zen5 / GCC 15.2       | `x86-64-v4` |          -O2 | `f6_arx_c1` | FAIL focused TwoBytes |      -5.63% |          -6.50% |
| Zen5 / GCC 15.2       | `x86-64-v4` |          -O2 | `f6_arx_c2` | FAIL focused TwoBytes |      -6.29% |         -13.77% |
| Zen5 / GCC 15.2       | `x86-64-v4` |          -O2 | `t5_arx_a1` | FAIL focused TwoBytes |      -2.10% |          +1.67% |
| Zen5 / GCC 15.2       | `x86-64-v4` |          -O2 | `t5_arx_a2` | FAIL focused TwoBytes |      +4.70% |          +8.59% |
| Zen5 / GCC 15.2       | `x86-64-v4` |          -O2 | `t5_arx_b1` | FAIL focused TwoBytes |      -2.39% |          +0.13% |
| Zen5 / GCC 15.2       | `x86-64-v4` |          -O2 | `t5_arx_b2` | FAIL focused TwoBytes |      +5.49% |          -2.39% |
| Zen5 / GCC 15.2       | `x86-64-v4` |          -O2 | `t5_arx_c1` |          FAIL 182/188 |      -1.60% |          -5.28% |
| Zen5 / GCC 15.2       | `x86-64-v4` |          -O2 | `t5_arx_c2` |          FAIL 182/188 |      +7.21% |         -12.39% |
| Zen5 / GCC 15.2       | `x86-64-v4` |          -O3 | `f6_arx_a1` | FAIL focused TwoBytes |      -6.12% |          +6.40% |
| Zen5 / GCC 15.2       | `x86-64-v4` |          -O3 | `f6_arx_a2` | FAIL focused TwoBytes |      -9.24% |         +13.94% |
| Zen5 / GCC 15.2       | `x86-64-v4` |          -O3 | `f6_arx_b1` | FAIL focused TwoBytes |      -2.09% |          -3.30% |
| Zen5 / GCC 15.2       | `x86-64-v4` |          -O3 | `f6_arx_b2` | FAIL focused TwoBytes |      -6.39% |          -5.95% |
| Zen5 / GCC 15.2       | `x86-64-v4` |          -O3 | `f6_arx_c1` | FAIL focused TwoBytes |      +0.25% |          -6.64% |
| Zen5 / GCC 15.2       | `x86-64-v4` |          -O3 | `f6_arx_c2` | FAIL focused TwoBytes |      -6.22% |         -13.92% |
| Zen5 / GCC 15.2       | `x86-64-v4` |          -O3 | `t5_arx_a1` | FAIL focused TwoBytes |      +5.98% |          +4.02% |
| Zen5 / GCC 15.2       | `x86-64-v4` |          -O3 | `t5_arx_a2` | FAIL focused TwoBytes |      +5.18% |          +8.57% |
| Zen5 / GCC 15.2       | `x86-64-v4` |          -O3 | `t5_arx_b1` | FAIL focused TwoBytes |      -1.26% |          +0.17% |
| Zen5 / GCC 15.2       | `x86-64-v4` |          -O3 | `t5_arx_b2` | FAIL focused TwoBytes |      +5.65% |          -2.68% |
| Zen5 / GCC 15.2       | `x86-64-v4` |          -O3 | `t5_arx_c1` |          FAIL 182/188 |      +6.07% |          -5.04% |
| Zen5 / GCC 15.2       | `x86-64-v4` |          -O3 | `t5_arx_c2` |          FAIL 182/188 |      +7.50% |         -12.37% |
| Zen5 / Clang 23.1.7   | `x86-64-v1` |          -O2 | `f6_arx_a1` | FAIL focused TwoBytes |      +0.93% |          -5.39% |
| Zen5 / Clang 23.1.7   | `x86-64-v1` |          -O2 | `f6_arx_a2` | FAIL focused TwoBytes |      -0.26% |          -2.03% |
| Zen5 / Clang 23.1.7   | `x86-64-v1` |          -O2 | `f6_arx_b1` | FAIL focused TwoBytes |      +2.78% |         -15.16% |
| Zen5 / Clang 23.1.7   | `x86-64-v1` |          -O2 | `f6_arx_b2` | FAIL focused TwoBytes |      +2.31% |         -17.78% |
| Zen5 / Clang 23.1.7   | `x86-64-v1` |          -O2 | `f6_arx_c1` | FAIL focused TwoBytes |      +3.62% |         -18.21% |
| Zen5 / Clang 23.1.7   | `x86-64-v1` |          -O2 | `f6_arx_c2` | FAIL focused TwoBytes |      +6.72% |         -24.25% |
| Zen5 / Clang 23.1.7   | `x86-64-v1` |          -O2 | `t5_arx_a1` | FAIL focused TwoBytes |      -1.01% |          +2.12% |
| Zen5 / Clang 23.1.7   | `x86-64-v1` |          -O2 | `t5_arx_a2` | FAIL focused TwoBytes |      -1.03% |          +5.77% |
| Zen5 / Clang 23.1.7   | `x86-64-v1` |          -O2 | `t5_arx_b1` | FAIL focused TwoBytes |      -0.79% |          -0.93% |
| Zen5 / Clang 23.1.7   | `x86-64-v1` |          -O2 | `t5_arx_b2` | FAIL focused TwoBytes |      +0.42% |          -1.84% |
| Zen5 / Clang 23.1.7   | `x86-64-v1` |          -O2 | `t5_arx_c1` |          FAIL 182/188 |      +0.64% |          -6.34% |
| Zen5 / Clang 23.1.7   | `x86-64-v1` |          -O2 | `t5_arx_c2` |          FAIL 182/188 |      +4.71% |         -14.41% |
| Zen5 / Clang 23.1.7   | `x86-64-v1` |          -O3 | `f6_arx_a1` | FAIL focused TwoBytes |      +1.32% |          -5.36% |
| Zen5 / Clang 23.1.7   | `x86-64-v1` |          -O3 | `f6_arx_a2` | FAIL focused TwoBytes |      +0.61% |          -2.05% |
| Zen5 / Clang 23.1.7   | `x86-64-v1` |          -O3 | `f6_arx_b1` | FAIL focused TwoBytes |      +2.85% |         -15.07% |
| Zen5 / Clang 23.1.7   | `x86-64-v1` |          -O3 | `f6_arx_b2` | FAIL focused TwoBytes |      +2.19% |         -17.84% |
| Zen5 / Clang 23.1.7   | `x86-64-v1` |          -O3 | `f6_arx_c1` | FAIL focused TwoBytes |      +4.14% |         -18.12% |
| Zen5 / Clang 23.1.7   | `x86-64-v1` |          -O3 | `f6_arx_c2` | FAIL focused TwoBytes |      +7.10% |         -24.19% |
| Zen5 / Clang 23.1.7   | `x86-64-v1` |          -O3 | `t5_arx_a1` | FAIL focused TwoBytes |      -1.27% |          +2.15% |
| Zen5 / Clang 23.1.7   | `x86-64-v1` |          -O3 | `t5_arx_a2` | FAIL focused TwoBytes |      -1.37% |          +5.88% |
| Zen5 / Clang 23.1.7   | `x86-64-v1` |          -O3 | `t5_arx_b1` | FAIL focused TwoBytes |      -1.06% |          -1.41% |
| Zen5 / Clang 23.1.7   | `x86-64-v1` |          -O3 | `t5_arx_b2` | FAIL focused TwoBytes |      +0.18% |          -1.82% |
| Zen5 / Clang 23.1.7   | `x86-64-v1` |          -O3 | `t5_arx_c1` |          FAIL 182/188 |      +0.31% |          -6.27% |
| Zen5 / Clang 23.1.7   | `x86-64-v1` |          -O3 | `t5_arx_c2` |          FAIL 182/188 |      +4.33% |         -14.39% |
| Zen5 / Clang 23.1.7   | `x86-64-v4` |          -O2 | `f6_arx_a1` | FAIL focused TwoBytes |      -0.72% |          +2.09% |
| Zen5 / Clang 23.1.7   | `x86-64-v4` |          -O2 | `f6_arx_a2` | FAIL focused TwoBytes |      -1.15% |          +6.65% |
| Zen5 / Clang 23.1.7   | `x86-64-v4` |          -O2 | `f6_arx_b1` | FAIL focused TwoBytes |      +0.04% |          -5.23% |
| Zen5 / Clang 23.1.7   | `x86-64-v4` |          -O2 | `f6_arx_b2` | FAIL focused TwoBytes |      +0.62% |          -9.93% |
| Zen5 / Clang 23.1.7   | `x86-64-v4` |          -O2 | `f6_arx_c1` | FAIL focused TwoBytes |      +0.59% |          -9.21% |
| Zen5 / Clang 23.1.7   | `x86-64-v4` |          -O2 | `f6_arx_c2` | FAIL focused TwoBytes |      +3.01% |         -18.26% |
| Zen5 / Clang 23.1.7   | `x86-64-v4` |          -O2 | `t5_arx_a1` | FAIL focused TwoBytes |      -0.95% |          +3.40% |
| Zen5 / Clang 23.1.7   | `x86-64-v4` |          -O2 | `t5_arx_a2` | FAIL focused TwoBytes |      -1.78% |          +7.37% |
| Zen5 / Clang 23.1.7   | `x86-64-v4` |          -O2 | `t5_arx_b1` | FAIL focused TwoBytes |      +0.41% |          +0.07% |
| Zen5 / Clang 23.1.7   | `x86-64-v4` |          -O2 | `t5_arx_b2` | FAIL focused TwoBytes |      +0.52% |          -0.55% |
| Zen5 / Clang 23.1.7   | `x86-64-v4` |          -O2 | `t5_arx_c1` |          FAIL 182/188 |      +0.45% |          -2.75% |
| Zen5 / Clang 23.1.7   | `x86-64-v4` |          -O2 | `t5_arx_c2` |          FAIL 182/188 |      +2.19% |         -13.14% |
| Zen5 / Clang 23.1.7   | `x86-64-v4` |          -O3 | `f6_arx_a1` | FAIL focused TwoBytes |      -0.33% |          +2.22% |
| Zen5 / Clang 23.1.7   | `x86-64-v4` |          -O3 | `f6_arx_a2` | FAIL focused TwoBytes |      -1.28% |          +6.60% |
| Zen5 / Clang 23.1.7   | `x86-64-v4` |          -O3 | `f6_arx_b1` | FAIL focused TwoBytes |      +0.44% |          -5.01% |
| Zen5 / Clang 23.1.7   | `x86-64-v4` |          -O3 | `f6_arx_b2` | FAIL focused TwoBytes |      +1.62% |          -9.92% |
| Zen5 / Clang 23.1.7   | `x86-64-v4` |          -O3 | `f6_arx_c1` | FAIL focused TwoBytes |      +1.14% |          -9.18% |
| Zen5 / Clang 23.1.7   | `x86-64-v4` |          -O3 | `f6_arx_c2` | FAIL focused TwoBytes |      +3.61% |         -18.13% |
| Zen5 / Clang 23.1.7   | `x86-64-v4` |          -O3 | `t5_arx_a1` | FAIL focused TwoBytes |      -0.49% |          +3.23% |
| Zen5 / Clang 23.1.7   | `x86-64-v4` |          -O3 | `t5_arx_a2` | FAIL focused TwoBytes |      -1.66% |          +7.29% |
| Zen5 / Clang 23.1.7   | `x86-64-v4` |          -O3 | `t5_arx_b1` | FAIL focused TwoBytes |      +0.31% |          +0.37% |
| Zen5 / Clang 23.1.7   | `x86-64-v4` |          -O3 | `t5_arx_b2` | FAIL focused TwoBytes |      +0.09% |          +0.12% |
| Zen5 / Clang 23.1.7   | `x86-64-v4` |          -O3 | `t5_arx_c1` |          FAIL 182/188 |      +1.10% |          -2.80% |
| Zen5 / Clang 23.1.7   | `x86-64-v4` |          -O3 | `t5_arx_c2` |          FAIL 182/188 |      +2.55% |         -13.30% |
