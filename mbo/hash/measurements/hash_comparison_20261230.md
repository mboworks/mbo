# Hash algorithm comparison

[Open the interactive viewer](https://mboworks.github.io/mbo/hash/) or save the [standalone HTML](hash_visualizer.html) for offline use.

The complete-registry profiles contain **46 algorithms and variants**: the public 64-bit hashes,
three native 128-bit outputs, all eleven Tembo multiply variants, their eleven XOR counterparts,
three explicit-length variants, the four Fambo candidates, and the retained entry-point controls.

Three fresh generic `-O2` profiles cover M5 Clang and Zen5 GCC/Clang. Each has 3772 cases and nine
randomized repetitions across 64 exact lengths and 18 mixed workloads. The nine focused candidate
profiles remain available separately; algorithms absent from a focused profile are not mixed into it.

The [Fambo finalist study](fambo_finalists_20261230/README.md) adds twelve confirmation profiles
with normal API, old facade, seed and registration-order controls, extending exact sizes to 1 MiB.
Its additional algorithms appear only in those profiles; the original complete-registry measurements
remain available with their recorded source versions.

## Viewer controls

- Output width: 64-bit only, 128-bit only, or both. Only native 128-bit implementations are measured.
- SMHasher: any result, PASS, FAIL, or unknown/untested. Scores retain their actual battery size.
- Starlark, streaming, constexpr support, seed/key handling, algorithm license, and additional notices.
- Family group checkboxes select or clear visible members; a gray mixed state marks partial selection.
- Algorithm selection, highlighting, exact/mixed workloads, CPU/throughput, and absolute/relative values.
- URL bookmarks and SVG/CSV exports. Hidden selections survive width and capability changes.

Unknown status is not failure or lack of support. A 128-bit SMHasher result does not qualify a separate
64-bit truncation. Jumbo provides native 128-bit one-shot hashing and a 64-bit streaming face;
the details table identifies the streaming output width.

License and additional-notice metadata derives from the existing hash metadata and the project
[LICENSE](https://github.com/mboworks/mbo/blob/main/LICENSE) and
[NOTICE](https://github.com/mboworks/mbo/blob/main/NOTICE). The notice filter identifies additional
third-party notices and does not replace the project license.

The HTML embeds compressed data and needs no server, third-party client library, or network fetch.
It uses the browser's native gzip decompression. Original observations, precise CSVs, commands,
source snapshots, compiler/binary hashes, and current Fambo qualification are retained alongside it.

## Recorded capabilities

| Algorithm           | Bits |              SMHasher | Starlark |     Streaming |       License | Additional notice |
| ------------------- | ---: | --------------------: | -------: | ------------: | ------------: | ----------------: |
| `dumbo`             |   64 |          PASS 188/188 |      yes |            no |    Apache-2.0 |              none |
| `fambo`             |   64 |          PASS 188/188 |       no |            no |    Apache-2.0 |              none |
| `fambo_inline`      |   64 |          PASS 188/188 |       no |            no |    Apache-2.0 |              none |
| `fambo_next6`       |   64 |          PASS 188/188 |       no |            no |    Apache-2.0 |              none |
| `fambo_next7`       |   64 |          PASS 188/188 |       no |            no |    Apache-2.0 |              none |
| `fambo_next7_add`   |   64 |          PASS 188/188 |       no |            no |    Apache-2.0 |              none |
| `fambo_next7_scale` |   64 |          PASS 188/188 |       no |            no |    Apache-2.0 |              none |
| `fnv1a`             |   64 |            FAIL 7/186 |      yes |            no | Public domain |              none |
| `jumbo`             |  128 |          PASS 188/188 |       no | 64-bit output |    Apache-2.0 |              none |
| `mumbo`             |   64 |          PASS 188/188 |      yes |           yes |    Apache-2.0 |              none |
| `murmur3`           |   64 |               Unknown |       no |            no | Public domain |              none |
| `murmur3_128`       |  128 |          FAIL 123/188 |       no |            no | Public domain |              none |
| `rapid_inline`      |   64 |          PASS 188/188 |       no |            no |           MIT |          required |
| `rapidhash`         |   64 |          PASS 188/188 |       no |            no |           MIT |          required |
| `siphash24`         |   64 |          PASS 186/186 |       no |           yes |       CC0-1.0 |              none |
| `tembo4_inline`     |   64 |          PASS 188/188 |       no |            no |    Apache-2.0 |              none |
| `tembo5_inline`     |   64 |          PASS 188/188 |       no |            no |    Apache-2.0 |              none |
| `tembo7_inline`     |   64 |          PASS 188/188 |       no |            no |    Apache-2.0 |              none |
| `tembo_12_4`        |   64 |          PASS 188/188 |       no |            no |    Apache-2.0 |              none |
| `tembo_12_4_X`      |   64 |          PASS 188/188 |       no |            no |    Apache-2.0 |              none |
| `tembo_12_8`        |   64 |          PASS 188/188 |       no |            no |    Apache-2.0 |              none |
| `tembo_12_8_X`      |   64 |          PASS 188/188 |       no |            no |    Apache-2.0 |              none |
| `tembo_16_4`        |   64 |          PASS 188/188 |       no |            no |    Apache-2.0 |              none |
| `tembo_16_4_X`      |   64 |          PASS 188/188 |       no |            no |    Apache-2.0 |              none |
| `tembo_16_8`        |   64 |          PASS 188/188 |       no |            no |    Apache-2.0 |              none |
| `tembo_16_8_X`      |   64 |          PASS 188/188 |       no |            no |    Apache-2.0 |              none |
| `tembo_3_4`         |   64 |          PASS 188/188 |       no |            no |    Apache-2.0 |              none |
| `tembo_3_4_L`       |   64 |          PASS 188/188 |       no |            no |    Apache-2.0 |              none |
| `tembo_3_4_X`       |   64 |          PASS 188/188 |       no |            no |    Apache-2.0 |              none |
| `tembo_4_4`         |   64 |          PASS 188/188 |       no |            no |    Apache-2.0 |              none |
| `tembo_4_4_L`       |   64 |          PASS 188/188 |       no |            no |    Apache-2.0 |              none |
| `tembo_4_4_X`       |   64 |          PASS 188/188 |       no |            no |    Apache-2.0 |              none |
| `tembo_5_4`         |   64 |          PASS 188/188 |       no |            no |    Apache-2.0 |              none |
| `tembo_5_4_L`       |   64 |          PASS 188/188 |       no |            no |    Apache-2.0 |              none |
| `tembo_5_4_X`       |   64 | FAIL (focused screen) |       no |            no |    Apache-2.0 |              none |
| `tembo_6_4`         |   64 |          PASS 188/188 |       no |            no |    Apache-2.0 |              none |
| `tembo_6_4_X`       |   64 |          PASS 188/188 |       no |            no |    Apache-2.0 |              none |
| `tembo_7_4`         |   64 |          PASS 188/188 |       no |            no |    Apache-2.0 |              none |
| `tembo_7_4_X`       |   64 |          PASS 188/188 |       no |            no |    Apache-2.0 |              none |
| `tembo_8_4`         |   64 |          PASS 188/188 |       no |            no |    Apache-2.0 |              none |
| `tembo_8_4_X`       |   64 |          PASS 188/188 |       no |            no |    Apache-2.0 |              none |
| `tembo_8_8`         |   64 |          PASS 188/188 |       no |            no |    Apache-2.0 |              none |
| `tembo_8_8_X`       |   64 |          PASS 188/188 |       no |            no |    Apache-2.0 |              none |
| `xxh3`              |   64 |          FAIL 166/188 |       no |            no |  BSD-2-Clause |          required |
| `xxh3_128`          |  128 |          FAIL 162/188 |       no |            no |  BSD-2-Clause |          required |
| `xxh64`             |   64 |          FAIL 181/188 |       no |           yes |  BSD-2-Clause |          required |

## M5 Pro / Clang 23.1.5 / all algorithms

Negative values use less CPU than the inlined 64-bit reference. Output widths are shown explicitly;
a native 128-bit hash performs different work from a 64-bit hash.

| Algorithm           | Bits | Exact CPU vs inline rapid | Short CPU vs inline rapid | Web CPU vs inline rapid |
| ------------------- | ---: | ------------------------: | ------------------------: | ----------------------: |
| `dumbo`             |   64 |                  +214.00% |                   +53.21% |                +113.17% |
| `fambo`             |   64 |                   +50.09% |                   +45.10% |                 +28.67% |
| `fambo_inline`      |   64 |                   +10.30% |                    +1.85% |                  +2.00% |
| `fambo_next6`       |   64 |                    -0.01% |                    -3.61% |                  +0.13% |
| `fambo_next7`       |   64 |                    -0.22% |                    -3.60% |                  -0.03% |
| `fambo_next7_add`   |   64 |                    +0.29% |                    -3.43% |                  +0.98% |
| `fambo_next7_scale` |   64 |                    +0.80% |                    -3.40% |                  +1.62% |
| `fnv1a`             |   64 |                 +1430.89% |                  +387.00% |               +1002.49% |
| `jumbo`             |  128 |                  +127.56% |                   +98.77% |                 +87.38% |
| `mumbo`             |   64 |                   +73.65% |                   +73.53% |                 +49.32% |
| `murmur3`           |   64 |                  +335.13% |                  +142.81% |                +190.74% |
| `murmur3_128`       |  128 |                  +335.86% |                  +143.47% |                +191.32% |
| `rapid_inline`      |   64 |                    +0.00% |                    +0.00% |                  +0.00% |
| `rapidhash`         |   64 |                   +36.93% |                   +36.61% |                 +31.16% |
| `siphash24`         |   64 |                 +1243.03% |                  +499.89% |                +714.79% |
| `tembo4_inline`     |   64 |                    +8.46% |                    +1.79% |                  +0.79% |
| `tembo5_inline`     |   64 |                    +6.46% |                    +1.91% |                  +1.52% |
| `tembo7_inline`     |   64 |                    +2.92% |                    +2.14% |                  +2.05% |
| `tembo_12_4`        |   64 |                   +57.59% |                   +39.28% |                 +42.43% |
| `tembo_12_4_X`      |   64 |                   +53.87% |                   +43.27% |                 +38.93% |
| `tembo_12_8`        |   64 |                   +66.12% |                   +48.63% |                 +50.38% |
| `tembo_12_8_X`      |   64 |                   +63.22% |                   +65.83% |                 +62.16% |
| `tembo_16_4`        |   64 |                   +64.53% |                   +41.46% |                 +47.35% |
| `tembo_16_4_X`      |   64 |                   +61.26% |                   +45.31% |                 +44.81% |
| `tembo_16_8`        |   64 |                   +70.57% |                   +54.32% |                 +66.63% |
| `tembo_16_8_X`      |   64 |                   +66.76% |                   +50.94% |                 +61.13% |
| `tembo_3_4`         |   64 |                   +63.20% |                   +39.97% |                 +26.47% |
| `tembo_3_4_L`       |   64 |                   +66.50% |                   +47.62% |                 +30.95% |
| `tembo_3_4_X`       |   64 |                   +58.59% |                   +44.16% |                 +30.87% |
| `tembo_4_4`         |   64 |                   +53.29% |                   +40.86% |                 +27.42% |
| `tembo_4_4_L`       |   64 |                   +57.62% |                   +47.50% |                 +36.54% |
| `tembo_4_4_X`       |   64 |                   +52.17% |                   +42.60% |                 +27.89% |
| `tembo_5_4`         |   64 |                   +49.90% |                   +44.14% |                 +27.52% |
| `tembo_5_4_L`       |   64 |                   +54.84% |                   +48.21% |                 +34.60% |
| `tembo_5_4_X`       |   64 |                   +46.69% |                   +45.89% |                 +27.50% |
| `tembo_6_4`         |   64 |                   +52.84% |                   +45.32% |                 +32.59% |
| `tembo_6_4_X`       |   64 |                   +49.77% |                   +42.63% |                 +31.06% |
| `tembo_7_4`         |   64 |                   +53.17% |                   +62.63% |                 +44.38% |
| `tembo_7_4_X`       |   64 |                   +47.37% |                   +41.17% |                 +30.37% |
| `tembo_8_4`         |   64 |                   +54.09% |                   +39.84% |                 +34.59% |
| `tembo_8_4_X`       |   64 |                   +49.58% |                   +39.66% |                 +34.74% |
| `tembo_8_8`         |   64 |                   +58.65% |                   +43.65% |                 +44.05% |
| `tembo_8_8_X`       |   64 |                   +53.60% |                   +46.89% |                 +44.15% |
| `xxh3`              |   64 |                  +131.86% |                   +66.81% |                 +68.71% |
| `xxh3_128`          |  128 |                  +181.35% |                  +108.80% |                +110.51% |
| `xxh64`             |   64 |                  +196.24% |                  +140.00% |                +157.61% |

[All measurements as CSV](fambo_search_20261230/macos-all.csv).

## Zen5 / GCC 15.2 / all algorithms

Negative values use less CPU than the inlined 64-bit reference. Output widths are shown explicitly;
a native 128-bit hash performs different work from a 64-bit hash.

| Algorithm           | Bits | Exact CPU vs inline rapid | Short CPU vs inline rapid | Web CPU vs inline rapid |
| ------------------- | ---: | ------------------------: | ------------------------: | ----------------------: |
| `dumbo`             |   64 |                  +200.17% |                  +101.11% |                +158.70% |
| `fambo`             |   64 |                   +45.07% |                   +82.76% |                 +41.00% |
| `fambo_inline`      |   64 |                    -4.96% |                    -1.63% |                  +0.13% |
| `fambo_next6`       |   64 |                    -3.86% |                    -8.62% |                  -4.37% |
| `fambo_next7`       |   64 |                    -3.29% |                    -8.32% |                  -3.43% |
| `fambo_next7_add`   |   64 |                    +0.88% |                    -8.16% |                  -2.43% |
| `fambo_next7_scale` |   64 |                    -2.67% |                    -8.48% |                  -2.68% |
| `fnv1a`             |   64 |                 +1087.46% |                  +283.41% |                +875.86% |
| `jumbo`             |  128 |                  +107.79% |                  +156.85% |                +113.99% |
| `mumbo`             |   64 |                   +43.40% |                   +58.85% |                 +38.66% |
| `murmur3`           |   64 |                  +263.92% |                  +235.30% |                +212.99% |
| `murmur3_128`       |  128 |                  +276.86% |                  +256.60% |                +226.65% |
| `rapid_inline`      |   64 |                    +0.00% |                    +0.00% |                  +0.00% |
| `rapidhash`         |   64 |                   +36.15% |                   +55.13% |                 +32.13% |
| `siphash24`         |   64 |                  +893.69% |                  +639.27% |                +678.45% |
| `tembo4_inline`     |   64 |                    -5.98% |                    -1.67% |                  -1.20% |
| `tembo5_inline`     |   64 |                    -6.41% |                    -6.48% |                  -6.73% |
| `tembo7_inline`     |   64 |                    -5.44% |                    -0.25% |                  +2.39% |
| `tembo_12_4`        |   64 |                   +47.74% |                   +53.95% |                 +36.77% |
| `tembo_12_4_X`      |   64 |                   +46.41% |                   +56.41% |                 +36.97% |
| `tembo_12_8`        |   64 |                   +48.40% |                   +54.04% |                 +36.80% |
| `tembo_12_8_X`      |   64 |                   +45.22% |                   +54.89% |                 +35.48% |
| `tembo_16_4`        |   64 |                   +63.88% |                   +68.99% |                 +47.17% |
| `tembo_16_4_X`      |   64 |                   +56.09% |                   +57.30% |                 +40.02% |
| `tembo_16_8`        |   64 |                   +70.86% |                   +72.35% |                 +48.42% |
| `tembo_16_8_X`      |   64 |                   +66.08% |                   +68.79% |                 +47.54% |
| `tembo_3_4`         |   64 |                   +37.48% |                   +41.91% |                 +25.24% |
| `tembo_3_4_L`       |   64 |                   +38.64% |                   +42.60% |                 +26.67% |
| `tembo_3_4_X`       |   64 |                   +35.28% |                   +42.10% |                 +23.08% |
| `tembo_4_4`         |   64 |                   +40.42% |                   +52.11% |                 +32.16% |
| `tembo_4_4_L`       |   64 |                   +41.39% |                   +53.45% |                 +33.95% |
| `tembo_4_4_X`       |   64 |                   +38.17% |                   +51.96% |                 +30.58% |
| `tembo_5_4`         |   64 |                   +31.80% |                   +42.43% |                 +24.42% |
| `tembo_5_4_L`       |   64 |                   +33.87% |                   +43.52% |                 +26.10% |
| `tembo_5_4_X`       |   64 |                   +28.97% |                   +43.06% |                 +22.81% |
| `tembo_6_4`         |   64 |                   +36.70% |                   +49.91% |                 +30.04% |
| `tembo_6_4_X`       |   64 |                   +31.88% |                   +49.31% |                 +28.13% |
| `tembo_7_4`         |   64 |                   +40.22% |                   +54.31% |                 +33.83% |
| `tembo_7_4_X`       |   64 |                   +33.63% |                   +54.63% |                 +32.60% |
| `tembo_8_4`         |   64 |                   +46.70% |                   +58.53% |                 +36.60% |
| `tembo_8_4_X`       |   64 |                   +39.45% |                   +56.65% |                 +35.06% |
| `tembo_8_8`         |   64 |                   +42.33% |                   +56.38% |                 +35.67% |
| `tembo_8_8_X`       |   64 |                   +38.93% |                   +59.11% |                 +34.89% |
| `xxh3`              |   64 |                  +119.45% |                   +29.60% |                 +68.98% |
| `xxh3_128`          |  128 |                  +196.45% |                  +123.77% |                +142.51% |
| `xxh64`             |   64 |                  +194.35% |                  +204.37% |                +203.21% |

[All measurements as CSV](fambo_search_20261230/linux-gcc-all.csv).

## Zen5 / Clang 23.1.7 / all algorithms

Negative values use less CPU than the inlined 64-bit reference. Output widths are shown explicitly;
a native 128-bit hash performs different work from a 64-bit hash.

| Algorithm           | Bits | Exact CPU vs inline rapid | Short CPU vs inline rapid | Web CPU vs inline rapid |
| ------------------- | ---: | ------------------------: | ------------------------: | ----------------------: |
| `dumbo`             |   64 |                  +189.89% |                   +77.35% |                +132.81% |
| `fambo`             |   64 |                   +28.69% |                   +29.89% |                 +16.29% |
| `fambo_inline`      |   64 |                    -4.98% |                   -10.25% |                  -8.40% |
| `fambo_next6`       |   64 |                    -3.81% |                    -9.37% |                  -4.92% |
| `fambo_next7`       |   64 |                    -2.74% |                    -5.44% |                  +0.03% |
| `fambo_next7_add`   |   64 |                    -4.69% |                    -5.07% |                  +0.65% |
| `fambo_next7_scale` |   64 |                    -3.13% |                    -5.34% |                  +0.37% |
| `fnv1a`             |   64 |                 +1027.78% |                  +246.35% |                +773.02% |
| `jumbo`             |  128 |                   +93.26% |                  +123.77% |                 +92.62% |
| `mumbo`             |   64 |                   +38.49% |                   +38.70% |                 +32.04% |
| `murmur3`           |   64 |                  +262.31% |                  +199.59% |                +201.27% |
| `murmur3_128`       |  128 |                  +267.60% |                  +205.89% |                +205.18% |
| `rapid_inline`      |   64 |                    +0.00% |                    +0.00% |                  +0.00% |
| `rapidhash`         |   64 |                   +28.52% |                   +39.02% |                 +22.52% |
| `siphash24`         |   64 |                  +830.59% |                  +537.75% |                +617.21% |
| `tembo4_inline`     |   64 |                    -4.35% |                    -8.79% |                  -7.85% |
| `tembo5_inline`     |   64 |                    -7.02% |                   -10.38% |                  -8.19% |
| `tembo7_inline`     |   64 |                    -6.76% |                    -7.27% |                  -3.33% |
| `tembo_12_4`        |   64 |                   +34.64% |                   +27.85% |                 +24.24% |
| `tembo_12_4_X`      |   64 |                   +43.20% |                   +54.32% |                 +31.59% |
| `tembo_12_8`        |   64 |                   +41.48% |                   +44.39% |                 +31.42% |
| `tembo_12_8_X`      |   64 |                   +43.49% |                   +71.74% |                 +37.02% |
| `tembo_16_4`        |   64 |                   +39.54% |                   +27.70% |                 +25.73% |
| `tembo_16_4_X`      |   64 |                   +43.86% |                   +40.74% |                 +29.64% |
| `tembo_16_8`        |   64 |                   +49.03% |                   +42.41% |                 +31.79% |
| `tembo_16_8_X`      |   64 |                   +45.54% |                   +40.67% |                 +29.92% |
| `tembo_3_4`         |   64 |                   +28.92% |                   +26.26% |                 +14.76% |
| `tembo_3_4_L`       |   64 |                   +36.09% |                   +27.29% |                 +17.00% |
| `tembo_3_4_X`       |   64 |                   +26.24% |                   +25.21% |                 +11.60% |
| `tembo_4_4`         |   64 |                   +25.89% |                   +39.03% |                 +18.72% |
| `tembo_4_4_L`       |   64 |                   +29.94% |                   +33.21% |                 +19.05% |
| `tembo_4_4_X`       |   64 |                   +30.48% |                   +41.81% |                 +17.44% |
| `tembo_5_4`         |   64 |                   +32.90% |                   +34.26% |                 +19.63% |
| `tembo_5_4_L`       |   64 |                   +30.79% |                   +37.87% |                 +22.19% |
| `tembo_5_4_X`       |   64 |                   +26.77% |                   +34.29% |                 +17.78% |
| `tembo_6_4`         |   64 |                   +38.41% |                   +56.63% |                 +27.40% |
| `tembo_6_4_X`       |   64 |                   +29.09% |                   +49.02% |                 +24.73% |
| `tembo_7_4`         |   64 |                   +38.63% |                   +42.60% |                 +26.86% |
| `tembo_7_4_X`       |   64 |                   +30.10% |                   +40.98% |                 +25.26% |
| `tembo_8_4`         |   64 |                   +30.82% |                   +29.46% |                 +22.48% |
| `tembo_8_4_X`       |   64 |                   +32.90% |                   +27.85% |                 +20.66% |
| `tembo_8_8`         |   64 |                   +39.91% |                   +44.57% |                 +28.16% |
| `tembo_8_8_X`       |   64 |                   +32.45% |                   +41.99% |                 +26.03% |
| `xxh3`              |   64 |                   +91.72% |                   +45.07% |                 +49.65% |
| `xxh3_128`          |  128 |                  +144.98% |                  +112.12% |                +108.55% |
| `xxh64`             |   64 |                  +191.78% |                  +183.89% |                +189.32% |

[All measurements as CSV](fambo_search_20261230/linux-clang-all.csv).

## Reproduction

The benchmark derives its registry from `algo::AllAlgorithms` and `algo::TemboXorAlgorithms`;
the explicit length modes match the existing benchmark registrations. Capability metadata derives from
`hash_algorithms.json`, committed SMHasher logs/bundles, the Tembo quality records, and Fambo qualification.

```sh
python3 mbo/hash/experimental/prepare.py --output /tmp/mbo-hash-research
cd /tmp/mbo-hash-research
python3 mbo/hash/measurements/fambo_search_20261230/generate_report.py
```

Raw `captures-all/` archives are split below the file-size limit without discarding observations.
Every profile records the ordered archive list and hashes, exact build/run commands, and source snapshots.
