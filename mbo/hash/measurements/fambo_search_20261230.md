# Fambo/Tembo candidates

[Design and experiments](fambo_search_20261230/DESIGN.md).

[Interactive measurements](fambo_search_20261230/visualizer.html): select profiles, algorithms, absolute CPU,
relative CPU, throughput, size ranges, and a highlighted line. SVG and CSV exports are available.

## Qualification

| Candidate           |  Passed | LE verification | BE verification |
| ------------------- | ------: | --------------: | --------------: |
| `fambo_next6`       | 188/188 |      `963E8F95` |      `1B1FD9F6` |
| `fambo_next7`       | 188/188 |      `A4560A7D` |      `8521574E` |
| `fambo_next7_add`   | 188/188 |      `58A4DD75` |      `B105C1D3` |
| `fambo_next7_scale` | 188/188 |      `CEB39526` |      `E41ADD18` |

The number in each name is the bulk lane count. All four use distinct existing table entries per lane,
four-window unrolling, parallel medium prefixes, and original-length injection before the final product.
The Add and Scale suffixes select alternative medium-prefix reductions. Hash values are fixed across
architectures. No released Fambo implementation or default changes.

## Measurements

Each profile measures 64 exact lengths from 1 to 4096 bytes and 18 bounded Short/Web workloads, with
nine randomized repetitions. CPU time is the mean fastest three; throughput is the mean highest three.
The CSV also retains median CPU time and variation. Range means weight sampled lengths equally.
Mixed throughput uses the benchmark's integer average bytes per key; CPU time remains per key.
M5 is the local Apple M5 Pro machine. Zen5 is the AMD Ryzen 9 9950X Linux virtual machine on drogon.
Mac Clang uses libc++; Linux GCC and Clang use libstdc++. These are measurements of these machines,
not isolated CPU-microarchitecture guarantees.
Generic and CPU-targeted builds use `-O2`; runtime-seed profiles hide the value 5381 from constant folding.
The fixed seed profiles pass 5381 as a constant. Builds and quality jobs run separately from timings.

### M5 Pro / Clang 23.1.5 / generic

| Algorithm           | Exact CPU vs inline Fambo | Short CPU vs inline Fambo | Web CPU vs inline Fambo |
| ------------------- | ------------------------: | ------------------------: | ----------------------: |
| `fambo`             |                   +38.64% |                   +42.57% |                 +30.09% |
| `fambo_inline`      |                    +0.00% |                    +0.00% |                  +0.00% |
| `fambo_next6`       |                    -8.27% |                    -5.36% |                  -1.75% |
| `fambo_next7`       |                    -8.57% |                    -5.35% |                  -1.53% |
| `fambo_next7_add`   |                    -8.02% |                    -5.41% |                  -0.68% |
| `fambo_next7_scale` |                    -7.89% |                    -5.31% |                  -0.35% |
| `tembo4_inline`     |                    -2.59% |                    +0.51% |                  -0.11% |
| `tembo5_inline`     |                    -2.60% |                    +0.19% |                  -0.36% |
| `tembo7_inline`     |                    -4.85% |                    +0.42% |                  +0.06% |

![Exact CPU time](fambo_search_20261230/candidates-macos-generic-cpu.svg)

![Relative CPU](fambo_search_20261230/candidates-macos-generic-relative.svg)

![Short mixed throughput](fambo_search_20261230/candidates-macos-generic-short.svg)

![Web mixed throughput](fambo_search_20261230/candidates-macos-generic-web.svg)

[All cases as CSV](fambo_search_20261230/macos-generic.csv).

### M5 Pro / Clang 23.1.5 / apple-m5

| Algorithm           | Exact CPU vs inline Fambo | Short CPU vs inline Fambo | Web CPU vs inline Fambo |
| ------------------- | ------------------------: | ------------------------: | ----------------------: |
| `fambo`             |                   +39.89% |                   +44.60% |                 +31.12% |
| `fambo_inline`      |                    +0.00% |                    +0.00% |                  +0.00% |
| `fambo_next6`       |                    -8.26% |                    -5.11% |                  -2.03% |
| `fambo_next7`       |                    -8.64% |                    -5.04% |                  -1.33% |
| `fambo_next7_add`   |                    -7.53% |                    -4.93% |                  -0.64% |
| `fambo_next7_scale` |                    -7.75% |                    -4.95% |                  -0.30% |
| `tembo4_inline`     |                    -1.09% |                    -0.37% |                  -0.87% |
| `tembo5_inline`     |                    -2.23% |                    +0.75% |                  -0.21% |
| `tembo7_inline`     |                    -4.46% |                    +0.20% |                  +0.03% |

[All cases as CSV](fambo_search_20261230/macos-m5.csv).

### M5 Pro / Clang 23.1.5 / runtime seed

| Algorithm           | Exact CPU vs inline Fambo | Short CPU vs inline Fambo | Web CPU vs inline Fambo |
| ------------------- | ------------------------: | ------------------------: | ----------------------: |
| `fambo`             |                   +22.35% |                   +36.18% |                 +27.83% |
| `fambo_inline`      |                    +0.00% |                    +0.00% |                  +0.00% |
| `fambo_next6`       |                    -5.91% |                    -6.05% |                  -3.50% |
| `fambo_next7`       |                    -7.47% |                    -6.29% |                  -3.56% |
| `fambo_next7_add`   |                    -6.60% |                    -6.16% |                  -3.04% |
| `fambo_next7_scale` |                    -5.87% |                    -6.16% |                  -2.87% |
| `tembo4_inline`     |                    -1.50% |                    -0.91% |                  -1.67% |
| `tembo5_inline`     |                    -0.37% |                    +0.03% |                  -0.30% |
| `tembo7_inline`     |                    -4.69% |                    +1.17% |                  +2.21% |

[All cases as CSV](fambo_search_20261230/macos-runtime.csv).

### Zen5 / GCC 15.2 / generic

| Algorithm           | Exact CPU vs inline Fambo | Short CPU vs inline Fambo | Web CPU vs inline Fambo |
| ------------------- | ------------------------: | ------------------------: | ----------------------: |
| `fambo`             |                   +58.60% |                   +72.08% |                 +35.58% |
| `fambo_inline`      |                    +0.00% |                    +0.00% |                  +0.00% |
| `fambo_next6`       |                    +8.16% |                    -5.27% |                  -4.36% |
| `fambo_next7`       |                    +1.04% |                    -4.76% |                  -3.39% |
| `fambo_next7_add`   |                    +1.90% |                    -4.93% |                  -2.56% |
| `fambo_next7_scale` |                    +3.00% |                    -4.69% |                  -2.51% |
| `tembo4_inline`     |                    +0.25% |                    +0.07% |                  -1.15% |
| `tembo5_inline`     |                    -3.74% |                    -4.67% |                  -6.83% |
| `tembo7_inline`     |                    +0.33% |                    +3.78% |                  +2.28% |

![Exact CPU time](fambo_search_20261230/candidates-linux-gcc-generic-cpu.svg)

![Relative CPU](fambo_search_20261230/candidates-linux-gcc-generic-relative.svg)

![Short mixed throughput](fambo_search_20261230/candidates-linux-gcc-generic-short.svg)

![Web mixed throughput](fambo_search_20261230/candidates-linux-gcc-generic-web.svg)

[All cases as CSV](fambo_search_20261230/linux-gcc-generic.csv).

### Zen5 / GCC 15.2 / znver5

| Algorithm           | Exact CPU vs inline Fambo | Short CPU vs inline Fambo | Web CPU vs inline Fambo |
| ------------------- | ------------------------: | ------------------------: | ----------------------: |
| `fambo`             |                   +46.85% |                   +77.52% |                 +40.94% |
| `fambo_inline`      |                    +0.00% |                    +0.00% |                  +0.00% |
| `fambo_next6`       |                    +4.75% |                   +12.31% |                  +9.99% |
| `fambo_next7`       |                    +3.23% |                   +11.07% |                 +11.21% |
| `fambo_next7_add`   |                    +6.82% |                   +11.13% |                 +12.72% |
| `fambo_next7_scale` |                    +6.77% |                   +11.28% |                 +12.60% |
| `tembo4_inline`     |                    -0.96% |                    +1.28% |                  +0.74% |
| `tembo5_inline`     |                    -2.22% |                   +14.05% |                  +2.42% |
| `tembo7_inline`     |                    +0.14% |                    +2.85% |                  -0.29% |

[All cases as CSV](fambo_search_20261230/linux-gcc-zen5.csv).

### Zen5 / GCC 15.2 / runtime seed

| Algorithm           | Exact CPU vs inline Fambo | Short CPU vs inline Fambo | Web CPU vs inline Fambo |
| ------------------- | ------------------------: | ------------------------: | ----------------------: |
| `fambo`             |                   +39.71% |                   +64.70% |                 +28.70% |
| `fambo_inline`      |                    +0.00% |                    +0.00% |                  +0.00% |
| `fambo_next6`       |                    +1.34% |                    -4.12% |                  -1.52% |
| `fambo_next7`       |                    +3.79% |                    -3.57% |                  -0.39% |
| `fambo_next7_add`   |                    +2.31% |                    -4.15% |                  -0.54% |
| `fambo_next7_scale` |                    +2.50% |                    -3.58% |                  -0.55% |
| `tembo4_inline`     |                    -1.52% |                    -0.11% |                  -1.36% |
| `tembo5_inline`     |                    -0.75% |                    -3.61% |                  -5.80% |
| `tembo7_inline`     |                    -2.71% |                    +2.35% |                  +0.29% |

[All cases as CSV](fambo_search_20261230/linux-gcc-runtime.csv).

### Zen5 / Clang 23.1.7 / generic

| Algorithm           | Exact CPU vs inline Fambo | Short CPU vs inline Fambo | Web CPU vs inline Fambo |
| ------------------- | ------------------------: | ------------------------: | ----------------------: |
| `fambo`             |                   +28.59% |                   +46.76% |                 +25.95% |
| `fambo_inline`      |                    +0.00% |                    +0.00% |                  +0.00% |
| `fambo_next6`       |                    -6.93% |                    -0.44% |                  +2.22% |
| `fambo_next7`       |                    -2.29% |                    +3.70% |                  +7.36% |
| `fambo_next7_add`   |                    -0.59% |                    +3.80% |                  +7.71% |
| `fambo_next7_scale` |                    +1.10% |                    +3.75% |                  +7.89% |
| `tembo4_inline`     |                    -6.32% |                    -1.24% |                  -2.88% |
| `tembo5_inline`     |                    -3.28% |                    -0.12% |                  +0.84% |
| `tembo7_inline`     |                    -6.50% |                    +1.80% |                  +4.02% |

![Exact CPU time](fambo_search_20261230/candidates-linux-clang-generic-cpu.svg)

![Relative CPU](fambo_search_20261230/candidates-linux-clang-generic-relative.svg)

![Short mixed throughput](fambo_search_20261230/candidates-linux-clang-generic-short.svg)

![Web mixed throughput](fambo_search_20261230/candidates-linux-clang-generic-web.svg)

[All cases as CSV](fambo_search_20261230/linux-clang-generic.csv).

### Zen5 / Clang 23.1.7 / znver5

| Algorithm           | Exact CPU vs inline Fambo | Short CPU vs inline Fambo | Web CPU vs inline Fambo |
| ------------------- | ------------------------: | ------------------------: | ----------------------: |
| `fambo`             |                   +34.67% |                   +44.84% |                 +26.04% |
| `fambo_inline`      |                    +0.00% |                    +0.00% |                  +0.00% |
| `fambo_next6`       |                    -1.14% |                    +0.98% |                  +1.70% |
| `fambo_next7`       |                    -1.61% |                    +0.74% |                  +3.33% |
| `fambo_next7_add`   |                    -1.47% |                    +1.05% |                  +3.53% |
| `fambo_next7_scale` |                    -1.45% |                    +1.13% |                  +3.64% |
| `tembo4_inline`     |                   +40.59% |                    -0.40% |                 +21.21% |
| `tembo5_inline`     |                   +29.13% |                    +2.04% |                 +13.96% |
| `tembo7_inline`     |                   +21.76% |                    +0.86% |                  +8.07% |

[All cases as CSV](fambo_search_20261230/linux-clang-zen5.csv).

### Zen5 / Clang 23.1.7 / runtime seed

| Algorithm           | Exact CPU vs inline Fambo | Short CPU vs inline Fambo | Web CPU vs inline Fambo |
| ------------------- | ------------------------: | ------------------------: | ----------------------: |
| `fambo`             |                   +16.82% |                   +18.89% |                 +13.55% |
| `fambo_inline`      |                    +0.00% |                    +0.00% |                  +0.00% |
| `fambo_next6`       |                    -2.93% |                    +0.89% |                  +4.07% |
| `fambo_next7`       |                    +2.41% |                    +4.52% |                  +9.31% |
| `fambo_next7_add`   |                    +2.86% |                    +4.42% |                  +9.23% |
| `fambo_next7_scale` |                    +2.86% |                    +4.73% |                  +9.40% |
| `tembo4_inline`     |                    -2.19% |                    +7.59% |                  +0.02% |
| `tembo5_inline`     |                    -0.73% |                    -0.42% |                  +0.74% |
| `tembo7_inline`     |                    -1.52% |                    +0.98% |                  +3.25% |

[All cases as CSV](fambo_search_20261230/linux-clang-runtime.csv).

## Reproduction

The `captures/` files contain raw observations, exact compile/run commands, executable and compiler hashes,
and compressed source snapshots. The `quality/` directory retains full logs, pinned verification values,
the actual-source plugin, and harness provenance. `generate_report.py` verifies source hashes and rejects
incomplete timing matrices or candidates that did not pass 188/188.

```sh
python3 mbo/hash/measurements/fambo_search_20261230/generate_report.py
```

Build the fixed-seed and opaque-seed benchmark executables with the repository configuration:

```sh
bazel build --config=clang -c opt \
  //mbo/hash/measurements/fambo_search_20261230:fambo_candidate_benchmark \
  //mbo/hash/measurements/fambo_search_20261230:fambo_candidate_runtime_benchmark
```

For exact compiler/target replication, use each retained `*.provenance.json` compile command with local
include/library paths. `capture_confirmation.py` takes `--binary`, `--compiler`, `--repo`, `--profile`,
`--output`, and `--compile-command` (a JSON argv array). It refuses to overwrite completed captures.

The pinned SMHasher3 harness and its local build-only patch are described in the experiment evidence.
With that harness built, prepare actual-source registrations and repeat the complete battery:

```sh
python3 mbo/hash/measurements/fambo_search_20261230/quality.py --phase prepare \
  --repo . --smhasher /path/to/smhasher3 --output /tmp/fambo-quality
python3 mbo/hash/measurements/fambo_search_20261230/quality.py --phase full \
  --repo . --output /tmp/fambo-quality \
  --candidates fambo_next6,fambo_next7,fambo_next7_add,fambo_next7_scale
```
