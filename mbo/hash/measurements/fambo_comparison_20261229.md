# Fambo comparisons

Matched measurements of Fambo, all 11 working Tembo defaults, Dumbo, Mumbo, rapidhash, and XXH3.

## Interactive comparison

[Open the visualizer](fambo_comparison_20261229/visualizer.html) in the release documentation, or download that self-contained
HTML file and open it locally. It needs no server, network connection, or external assets.

- Select a machine/compiler and any subset of algorithms.
- Compare absolute CPU time or throughput, or values relative to a chosen algorithm or the fastest selected variant.
- Switch between exact lengths and the Short/Web mixed-length distributions; restrict the displayed size range.
- Highlight one line, choose a linear or logarithmic axis, and export the displayed SVG or CSV.
- Bookmark the URL to preserve the selection.

## Measurements

Each profile contains 16 algorithms at 64 exact lengths from 1 through 4096 bytes, plus nine Short and
nine Web bounds: **1312 cases in each of nine randomized rounds**. Every algorithm in a profile uses
the same executable, compiler, seeds, and input generator. CPU time is the mean fastest three samples;
throughput is the mean highest three. Builds and quality tests run separately from timing campaigns.

Range means weight the measured lengths equally. The fastest result describes these sampled lengths,
rather than every possible workload; small gaps can change with compiler, code layout, and timing variation.
This comparison changes no hash implementation, default, seed, or verification value.

### M5 Pro / Clang 23.1.5

| Key bytes | Fambo ns/hash |      Fastest ns/hash | Fastest Tembo ns/hash | Fambo extra CPU |
| --------- | ------------: | -------------------: | --------------------: | --------------: |
| 1-16      |         1.930 |      `dumbo` (1.584) |   `tembo_5_4` (2.004) |         +21.87% |
| 17-32     |         2.109 |      `fambo` (2.109) |   `tembo_3_4` (2.116) |          +0.00% |
| 33-64     |         2.632 |      `fambo` (2.632) |   `tembo_5_4` (2.688) |          +0.00% |
| 65-128    |         4.233 |  `rapidhash` (4.025) |   `tembo_3_4` (4.191) |          +5.16% |
| 129-256   |         6.756 |  `rapidhash` (6.621) |   `tembo_4_4` (6.763) |          +2.03% |
| 257-512   |        11.433 | `rapidhash` (10.204) |  `tembo_5_4` (11.091) |         +12.05% |
| 513-1024  |        23.783 | `rapidhash` (19.066) |  `tembo_7_4` (20.694) |         +24.74% |
| 1025-4096 |        67.195 | `rapidhash` (50.622) | `tembo_12_8` (50.664) |         +32.74% |

![Absolute CPU time](fambo_comparison_20261229/macos-cpu.svg)

![CPU time relative to Fambo](fambo_comparison_20261229/macos-relative.svg)

![Short mixed throughput](fambo_comparison_20261229/macos-short.svg)

![Web mixed throughput](fambo_comparison_20261229/macos-web.svg)

[All 1312 cases as CSV](fambo_comparison_20261229/macos.csv) · [Profile JSON](fambo_comparison_20261229/macos-data.json)

### Zen 5 / GCC 15.2.0

| Key bytes | Fambo ns/hash |      Fastest ns/hash | Fastest Tembo ns/hash | Fambo extra CPU |
| --------- | ------------: | -------------------: | --------------------: | --------------: |
| 1-16      |         1.532 |       `xxh3` (0.935) |   `tembo_5_4` (1.313) |         +63.95% |
| 17-32     |         1.821 |  `tembo_3_4` (1.475) |   `tembo_3_4` (1.475) |         +23.47% |
| 33-64     |         2.041 |  `tembo_5_4` (1.962) |   `tembo_5_4` (1.962) |          +4.06% |
| 65-128    |         3.355 |  `tembo_3_4` (2.922) |   `tembo_3_4` (2.922) |         +14.81% |
| 129-256   |         5.023 |  `tembo_3_4` (4.856) |   `tembo_3_4` (4.856) |          +3.45% |
| 257-512   |         8.135 |  `tembo_5_4` (7.802) |   `tembo_5_4` (7.802) |          +4.27% |
| 513-1024  |        15.816 | `tembo_7_4` (15.310) |  `tembo_7_4` (15.310) |          +3.30% |
| 1025-4096 |        43.206 | `tembo_6_4` (37.131) |  `tembo_6_4` (37.131) |         +16.36% |

![Absolute CPU time](fambo_comparison_20261229/linux-gcc-cpu.svg)

![CPU time relative to Fambo](fambo_comparison_20261229/linux-gcc-relative.svg)

![Short mixed throughput](fambo_comparison_20261229/linux-gcc-short.svg)

![Web mixed throughput](fambo_comparison_20261229/linux-gcc-web.svg)

[All 1312 cases as CSV](fambo_comparison_20261229/linux-gcc.csv) · [Profile JSON](fambo_comparison_20261229/linux-gcc-data.json)

### Zen 5 / Clang 23.1.7

| Key bytes | Fambo ns/hash |      Fastest ns/hash | Fastest Tembo ns/hash | Fambo extra CPU |
| --------- | ------------: | -------------------: | --------------------: | --------------: |
| 1-16      |         1.450 |  `rapidhash` (1.073) |  `tembo_12_4` (1.073) |         +35.11% |
| 17-32     |         1.652 |  `tembo_3_4` (1.330) |   `tembo_3_4` (1.330) |         +24.21% |
| 33-64     |         2.180 |  `tembo_4_4` (1.879) |   `tembo_4_4` (1.879) |         +16.00% |
| 65-128    |         2.964 |  `tembo_3_4` (2.850) |   `tembo_3_4` (2.850) |          +4.03% |
| 129-256   |         4.718 |  `tembo_4_4` (4.715) |   `tembo_4_4` (4.715) |          +0.06% |
| 257-512   |         7.908 |  `tembo_5_4` (7.778) |   `tembo_5_4` (7.778) |          +1.67% |
| 513-1024  |        15.746 | `rapidhash` (14.714) |  `tembo_7_4` (15.545) |          +7.02% |
| 1025-4096 |        43.323 | `tembo_6_4` (37.480) |  `tembo_6_4` (37.480) |         +15.59% |

![Absolute CPU time](fambo_comparison_20261229/linux-clang-cpu.svg)

![CPU time relative to Fambo](fambo_comparison_20261229/linux-clang-relative.svg)

![Short mixed throughput](fambo_comparison_20261229/linux-clang-short.svg)

![Web mixed throughput](fambo_comparison_20261229/linux-clang-web.svg)

[All 1312 cases as CSV](fambo_comparison_20261229/linux-clang.csv) · [Profile JSON](fambo_comparison_20261229/linux-clang-data.json)

Download a chart SVG and open it in a browser to choose another highlighted line through its legend.
Embedded Markdown previews show Fambo in the foreground and the comparison curves in gray.

## Reproduction and provenance

- [Capture program](fambo_comparison_20261229/capture.py).
- [Report and visualizer generator](fambo_comparison_20261229/generate.py).
- [Visualizer dataset manifest](fambo_comparison_20261229/data.json).
- [Visualizer source](visualizer/viewer.mjs).

The `{platform}-0..2.json.xz` files retain the nine raw rounds, command lines, toolchain context,
executable hash, and source hashes. Each `{platform}-sources.json.xz` retains the corresponding source snapshots.

- M5 Pro / Clang 23.1.5: `f57fb230c963aaf7357d52e361aeb730fcc26aff`, measured `2026-12-29T20:01:07.488064+00:00`.
- Zen 5 / GCC 15.2.0: `f57fb230c963aaf7357d52e361aeb730fcc26aff`, measured `2026-12-29T20:01:10.998197+00:00`.
- Zen 5 / Clang 23.1.7: `f57fb230c963aaf7357d52e361aeb730fcc26aff`, measured `2026-12-29T20:09:41.102977+00:00`.

Build `//mbo/hash:hash_benchmark` in optimized mode, then capture each profile:

```sh
python3 mbo/hash/measurements/fambo_comparison_20261229/capture.py \
  --binary BINARY --output PREFIX --source CHECKOUT
```

Regenerate the report, charts, dataset, and standalone HTML from the retained captures:

```sh
python3 mbo/hash/measurements/fambo_comparison_20261229/generate.py
```

The existing [Tembo quality report](tembo_quality_20261229.md) provides complete 188/188 results for
the measured Tembo defaults. The [hash library quality table](../README.md#quality-smhasher3) covers the references.
