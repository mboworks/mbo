# Next6/Next7 dense implementation measurements

Chart and CSV links open the corresponding viewer selection. Use its SVG/CSV export controls. Raw repetitions, assembly and runner logs remain local research evidence.

[Complete measurement catalog](../hash_all_20261231/visualizer.html) · [This study](visualizer.html) · [Measured code generation](CODEGEN.md) · [Protocol and reproduction](EXPERIMENT.md) · [M5 confirmations](M5_FINDINGS.md)

## Matrix

- All 59 registry entries plus 30 implementation alternatives per Fambo identity: 119 entries.
- 459 measured exact lengths through 1 MiB, including every coordinate of the previous 153-length confirmation and both families' loop/dispatch boundaries. No timings are interpolated.
- Nine Short mixtures and nine Web mixtures are unchanged. The benchmark source converts owned strings to views inside each timed loop.
- Four Apple-target configurations: Apple M1/M5 at -O2/-O3 on the physical M5 Pro. Sixteen x86 configurations: v1/v2/v3/v4 at -O2/-O3 with cached GCC 15.2 and Clang 23.1.7 on Zen5.
- Eleven randomized interleaved repetitions. The broad matrix uses 1 ms minimum per sample; independent Apple M5 and x86-64-v4 finalist confirmations use 5 ms, including independent -O2 repeat controls. The longer runs reuse the exact sweep executables to preserve code layout.
- The viewer retains average best 3/5/7/9 and all eleven. CPU means use the lowest CPU samples; throughput independently uses the highest byte rates. Complete CSV parts retain medians and CVs.

## Identities and correctness

- Next6 and Next7 keep their distinct existing hash values. Templates parameterize lane count, loop control, unrolling, deferred product folds and bounded operand preparation.
- Every implementation matches its own reference over 787,008 inputs on all twenty configurations. The campaign includes three byte patterns, lengths 0–4096, sixteen alignments, four seeds and large buffers through 1 MiB. Standalone C++ tests use twenty-four representative tuples per implementation.
- Existing quality belongs to the fixed identity. No new-value algorithm inherits a PASS result. Production defaults and public hash values are unchanged.
- Captures retain all observations, source snapshots, compiler/library/executable hashes, commands and logs. Assembly comes from the actual timed executables. Builds, tests, probes and report generation run outside timing windows on each host.

## Results

Overall gives Exact (the fixed 72 core lengths), Short and Web equal weight. The interactive display weights every displayed coordinate equally and identifies that statistic separately. Negative percentages below use less CPU than forced-inline rapid in the same capture.

| Profile                               | Next6 overall vs rapid | Next7 overall vs rapid |
| ------------------------------------- | ---------------------: | ---------------------: |
| confirmation-linux-clang-x86-64-v4-o2 |                 -2.95% |                 +2.30% |
| confirmation-linux-clang-x86-64-v4-o3 |                 -2.11% |                 +2.84% |
| confirmation-linux-gcc-x86-64-v4-o2   |                -11.78% |                 -6.66% |
| confirmation-linux-gcc-x86-64-v4-o3   |                 -8.73% |                -11.78% |
| confirmation-macos-apple-m5-o2        |                 -1.09% |                 -1.70% |
| confirmation-macos-apple-m5-o3        |                 -0.87% |                 -1.26% |
| dense-linux-clang-x86-64-v1-o2        |                 -3.85% |                 -0.39% |
| dense-linux-clang-x86-64-v1-o3        |                 -5.44% |                 -1.04% |
| dense-linux-clang-x86-64-v2-o2        |                 -6.42% |                 -1.90% |
| dense-linux-clang-x86-64-v2-o3        |                 -5.41% |                 -0.94% |
| dense-linux-clang-x86-64-v3-o2        |                 -6.86% |                 -5.84% |
| dense-linux-clang-x86-64-v3-o3        |                 -7.32% |                 -6.18% |
| dense-linux-clang-x86-64-v4-o2        |                 -3.04% |                 +2.14% |
| dense-linux-clang-x86-64-v4-o3        |                 -2.20% |                 +2.75% |
| dense-linux-gcc-x86-64-v1-o2          |                 -5.98% |                 -4.22% |
| dense-linux-gcc-x86-64-v1-o3          |                 -5.39% |                 -5.29% |
| dense-linux-gcc-x86-64-v2-o2          |                 -6.10% |                 -4.23% |
| dense-linux-gcc-x86-64-v2-o3          |                 -5.39% |                 -5.39% |
| dense-linux-gcc-x86-64-v3-o2          |                 -8.76% |                 -7.45% |
| dense-linux-gcc-x86-64-v3-o3          |                 -7.23% |                 -7.35% |
| dense-linux-gcc-x86-64-v4-o2          |                -12.09% |                 -6.74% |
| dense-linux-gcc-x86-64-v4-o3          |                 -8.18% |                -11.84% |
| dense-macos-apple-m1-o2               |                 -1.37% |                 -1.95% |
| dense-macos-apple-m1-o3               |                 -1.24% |                 -1.76% |
| dense-macos-apple-m5-o2               |                 -1.30% |                 -1.68% |
| dense-macos-apple-m5-o3               |                 -1.19% |                 -1.21% |
| repeat-linux-clang-x86-64-v4-o2       |                 -3.01% |                 +2.25% |
| repeat-linux-gcc-x86-64-v4-o2         |                -11.88% |                 -6.69% |
| repeat-macos-apple-m5-o2              |                 -1.18% |                 -1.35% |

- [Zen5 / Clang 23.1.7: every implementation and range](comparisons-linux-clang.md)
- [Zen5 / GCC 15.2: every implementation and range](comparisons-linux-gcc.md)
- [M5 Pro / Clang 23.1.5: every implementation and range](comparisons-macos.md)

## Viewer and retained data

- Machine/compiler, CPU target, optimization, averaging and measurement set are separate controls.
- Chevron buttons independently collapse the left controls and right comparison panel into narrow rails, giving the middle chart the released width. Bookmarks preserve both panel states. Collapsing the comparison panel in table-only mode reveals the focused chart; reopening restores the table layout.
- Configuration comparison mode selects any subset of the twenty broad configurations. The right-side table uses the existing algorithm/group and capability filters across every selected configuration; separate measurement sets are never pooled. The focused single-configuration chart is optional.
- Tables report improvement, individual point-win percentages and configuration geometric-mean wins for Exact, Web and Short. Exact follows the byte range; mixed workloads keep every recorded bound. Overall equally weights the three workloads and each configuration, not physical machines. Algorithm names open per-configuration breakdowns; table CSV exports include those rows. Bookmarks retain configurations, filters, averaging and table ordering.
- This study's browser payload retains all nine recorded decimal places so strict win counts agree with the high-precision summaries. Earlier captures retain their original display precision.
- Keep `visualizer.html`, `viewer-files.json` and the adjacent `measurements-*.data.js` files together for offline use. Data files use gzip and native browser decompression; no database or WebAssembly runtime is required.
- CSV links point to complete XZ-compressed parts. Each part has a header and full rows; `csv-index.json` records row counts and both compressed and uncompressed checksums.
- `summaries/index.json` binds high-precision analysis summaries to capture provenance. Raw captures remain available for full statistical regeneration.

- `runners/*-logs.json` records complete log checksums and ordered XZ stream parts. Concatenate a log's parts before decompression; each part stays below the artifact limit.

## Charts and complete CSVs

Each chart includes four controls and each identity's lowest overall/bulk CPU implementation in that capture. The tables, CSVs and viewer retain every measured implementation.

### Zen5 / Clang 23.1.7 / x86-64-v4 / -O2 / confirmation

[Relative CPU](visualizer.html#profile=confirmation-linux-clang-x86-64-v4-o2&workload=exact)

[512 B–4 KiB](visualizer.html#profile=confirmation-linux-clang-x86-64-v4-o2&workload=exact&minimum=512&maximum=4096) · [17–64-byte CPU](visualizer.html#profile=confirmation-linux-clang-x86-64-v4-o2&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=confirmation-linux-clang-x86-64-v4-o2&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=confirmation-linux-clang-x86-64-v4-o2&workload=web)

[confirmation-linux-clang-x86-64-v4-o2-data-00.csv.xz](visualizer.html#profile=confirmation-linux-clang-x86-64-v4-o2&workload=exact) · [confirmation-linux-clang-x86-64-v4-o2-data-01.csv.xz](visualizer.html#profile=confirmation-linux-clang-x86-64-v4-o2&workload=exact) · [confirmation-linux-clang-x86-64-v4-o2-data-02.csv.xz](visualizer.html#profile=confirmation-linux-clang-x86-64-v4-o2&workload=exact)

### Zen5 / Clang 23.1.7 / x86-64-v4 / -O3 / confirmation

[Relative CPU](visualizer.html#profile=confirmation-linux-clang-x86-64-v4-o3&workload=exact)

[512 B–4 KiB](visualizer.html#profile=confirmation-linux-clang-x86-64-v4-o3&workload=exact&minimum=512&maximum=4096) · [17–64-byte CPU](visualizer.html#profile=confirmation-linux-clang-x86-64-v4-o3&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=confirmation-linux-clang-x86-64-v4-o3&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=confirmation-linux-clang-x86-64-v4-o3&workload=web)

[confirmation-linux-clang-x86-64-v4-o3-data-00.csv.xz](visualizer.html#profile=confirmation-linux-clang-x86-64-v4-o3&workload=exact) · [confirmation-linux-clang-x86-64-v4-o3-data-01.csv.xz](visualizer.html#profile=confirmation-linux-clang-x86-64-v4-o3&workload=exact) · [confirmation-linux-clang-x86-64-v4-o3-data-02.csv.xz](visualizer.html#profile=confirmation-linux-clang-x86-64-v4-o3&workload=exact)

### Zen5 / GCC 15.2 / x86-64-v4 / -O2 / confirmation

[Relative CPU](visualizer.html#profile=confirmation-linux-gcc-x86-64-v4-o2&workload=exact)

[512 B–4 KiB](visualizer.html#profile=confirmation-linux-gcc-x86-64-v4-o2&workload=exact&minimum=512&maximum=4096) · [17–64-byte CPU](visualizer.html#profile=confirmation-linux-gcc-x86-64-v4-o2&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=confirmation-linux-gcc-x86-64-v4-o2&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=confirmation-linux-gcc-x86-64-v4-o2&workload=web)

[confirmation-linux-gcc-x86-64-v4-o2-data-00.csv.xz](visualizer.html#profile=confirmation-linux-gcc-x86-64-v4-o2&workload=exact) · [confirmation-linux-gcc-x86-64-v4-o2-data-01.csv.xz](visualizer.html#profile=confirmation-linux-gcc-x86-64-v4-o2&workload=exact) · [confirmation-linux-gcc-x86-64-v4-o2-data-02.csv.xz](visualizer.html#profile=confirmation-linux-gcc-x86-64-v4-o2&workload=exact)

### Zen5 / GCC 15.2 / x86-64-v4 / -O3 / confirmation

[Relative CPU](visualizer.html#profile=confirmation-linux-gcc-x86-64-v4-o3&workload=exact)

[512 B–4 KiB](visualizer.html#profile=confirmation-linux-gcc-x86-64-v4-o3&workload=exact&minimum=512&maximum=4096) · [17–64-byte CPU](visualizer.html#profile=confirmation-linux-gcc-x86-64-v4-o3&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=confirmation-linux-gcc-x86-64-v4-o3&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=confirmation-linux-gcc-x86-64-v4-o3&workload=web)

[confirmation-linux-gcc-x86-64-v4-o3-data-00.csv.xz](visualizer.html#profile=confirmation-linux-gcc-x86-64-v4-o3&workload=exact) · [confirmation-linux-gcc-x86-64-v4-o3-data-01.csv.xz](visualizer.html#profile=confirmation-linux-gcc-x86-64-v4-o3&workload=exact) · [confirmation-linux-gcc-x86-64-v4-o3-data-02.csv.xz](visualizer.html#profile=confirmation-linux-gcc-x86-64-v4-o3&workload=exact)

### M5 Pro / Clang 23.1.5 / apple-m5 / -O2 / confirmation

[Relative CPU](visualizer.html#profile=confirmation-macos-apple-m5-o2&workload=exact)

[512 B–4 KiB](visualizer.html#profile=confirmation-macos-apple-m5-o2&workload=exact&minimum=512&maximum=4096) · [17–64-byte CPU](visualizer.html#profile=confirmation-macos-apple-m5-o2&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=confirmation-macos-apple-m5-o2&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=confirmation-macos-apple-m5-o2&workload=web)

[confirmation-macos-apple-m5-o2-data-00.csv.xz](visualizer.html#profile=confirmation-macos-apple-m5-o2&workload=exact) · [confirmation-macos-apple-m5-o2-data-01.csv.xz](visualizer.html#profile=confirmation-macos-apple-m5-o2&workload=exact) · [confirmation-macos-apple-m5-o2-data-02.csv.xz](visualizer.html#profile=confirmation-macos-apple-m5-o2&workload=exact)

### M5 Pro / Clang 23.1.5 / apple-m5 / -O3 / confirmation

[Relative CPU](visualizer.html#profile=confirmation-macos-apple-m5-o3&workload=exact)

[512 B–4 KiB](visualizer.html#profile=confirmation-macos-apple-m5-o3&workload=exact&minimum=512&maximum=4096) · [17–64-byte CPU](visualizer.html#profile=confirmation-macos-apple-m5-o3&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=confirmation-macos-apple-m5-o3&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=confirmation-macos-apple-m5-o3&workload=web)

[confirmation-macos-apple-m5-o3-data-00.csv.xz](visualizer.html#profile=confirmation-macos-apple-m5-o3&workload=exact) · [confirmation-macos-apple-m5-o3-data-01.csv.xz](visualizer.html#profile=confirmation-macos-apple-m5-o3&workload=exact) · [confirmation-macos-apple-m5-o3-data-02.csv.xz](visualizer.html#profile=confirmation-macos-apple-m5-o3&workload=exact)

### Zen5 / Clang 23.1.7 / x86-64-v1 / -O2 / dense

[Relative CPU](visualizer.html#profile=dense-linux-clang-x86-64-v1-o2&workload=exact)

[512 B–4 KiB](visualizer.html#profile=dense-linux-clang-x86-64-v1-o2&workload=exact&minimum=512&maximum=4096) · [17–64-byte CPU](visualizer.html#profile=dense-linux-clang-x86-64-v1-o2&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=dense-linux-clang-x86-64-v1-o2&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=dense-linux-clang-x86-64-v1-o2&workload=web)

[dense-linux-clang-x86-64-v1-o2-data-00.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v1-o2&workload=exact) · [dense-linux-clang-x86-64-v1-o2-data-01.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v1-o2&workload=exact) · [dense-linux-clang-x86-64-v1-o2-data-02.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v1-o2&workload=exact) · [dense-linux-clang-x86-64-v1-o2-data-03.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v1-o2&workload=exact) · [dense-linux-clang-x86-64-v1-o2-data-04.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v1-o2&workload=exact) · [dense-linux-clang-x86-64-v1-o2-data-05.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v1-o2&workload=exact) · [dense-linux-clang-x86-64-v1-o2-data-06.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v1-o2&workload=exact) · [dense-linux-clang-x86-64-v1-o2-data-07.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v1-o2&workload=exact) · [dense-linux-clang-x86-64-v1-o2-data-08.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v1-o2&workload=exact) · [dense-linux-clang-x86-64-v1-o2-data-09.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v1-o2&workload=exact) · [dense-linux-clang-x86-64-v1-o2-data-10.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v1-o2&workload=exact) · [dense-linux-clang-x86-64-v1-o2-data-11.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v1-o2&workload=exact) · [dense-linux-clang-x86-64-v1-o2-data-12.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v1-o2&workload=exact) · [dense-linux-clang-x86-64-v1-o2-data-13.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v1-o2&workload=exact)

### Zen5 / Clang 23.1.7 / x86-64-v1 / -O3 / dense

[Relative CPU](visualizer.html#profile=dense-linux-clang-x86-64-v1-o3&workload=exact)

[512 B–4 KiB](visualizer.html#profile=dense-linux-clang-x86-64-v1-o3&workload=exact&minimum=512&maximum=4096) · [17–64-byte CPU](visualizer.html#profile=dense-linux-clang-x86-64-v1-o3&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=dense-linux-clang-x86-64-v1-o3&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=dense-linux-clang-x86-64-v1-o3&workload=web)

[dense-linux-clang-x86-64-v1-o3-data-00.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v1-o3&workload=exact) · [dense-linux-clang-x86-64-v1-o3-data-01.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v1-o3&workload=exact) · [dense-linux-clang-x86-64-v1-o3-data-02.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v1-o3&workload=exact) · [dense-linux-clang-x86-64-v1-o3-data-03.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v1-o3&workload=exact) · [dense-linux-clang-x86-64-v1-o3-data-04.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v1-o3&workload=exact) · [dense-linux-clang-x86-64-v1-o3-data-05.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v1-o3&workload=exact) · [dense-linux-clang-x86-64-v1-o3-data-06.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v1-o3&workload=exact) · [dense-linux-clang-x86-64-v1-o3-data-07.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v1-o3&workload=exact) · [dense-linux-clang-x86-64-v1-o3-data-08.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v1-o3&workload=exact) · [dense-linux-clang-x86-64-v1-o3-data-09.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v1-o3&workload=exact) · [dense-linux-clang-x86-64-v1-o3-data-10.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v1-o3&workload=exact) · [dense-linux-clang-x86-64-v1-o3-data-11.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v1-o3&workload=exact) · [dense-linux-clang-x86-64-v1-o3-data-12.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v1-o3&workload=exact) · [dense-linux-clang-x86-64-v1-o3-data-13.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v1-o3&workload=exact)

### Zen5 / Clang 23.1.7 / x86-64-v2 / -O2 / dense

[Relative CPU](visualizer.html#profile=dense-linux-clang-x86-64-v2-o2&workload=exact)

[512 B–4 KiB](visualizer.html#profile=dense-linux-clang-x86-64-v2-o2&workload=exact&minimum=512&maximum=4096) · [17–64-byte CPU](visualizer.html#profile=dense-linux-clang-x86-64-v2-o2&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=dense-linux-clang-x86-64-v2-o2&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=dense-linux-clang-x86-64-v2-o2&workload=web)

[dense-linux-clang-x86-64-v2-o2-data-00.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v2-o2&workload=exact) · [dense-linux-clang-x86-64-v2-o2-data-01.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v2-o2&workload=exact) · [dense-linux-clang-x86-64-v2-o2-data-02.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v2-o2&workload=exact) · [dense-linux-clang-x86-64-v2-o2-data-03.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v2-o2&workload=exact) · [dense-linux-clang-x86-64-v2-o2-data-04.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v2-o2&workload=exact) · [dense-linux-clang-x86-64-v2-o2-data-05.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v2-o2&workload=exact) · [dense-linux-clang-x86-64-v2-o2-data-06.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v2-o2&workload=exact) · [dense-linux-clang-x86-64-v2-o2-data-07.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v2-o2&workload=exact) · [dense-linux-clang-x86-64-v2-o2-data-08.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v2-o2&workload=exact) · [dense-linux-clang-x86-64-v2-o2-data-09.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v2-o2&workload=exact) · [dense-linux-clang-x86-64-v2-o2-data-10.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v2-o2&workload=exact) · [dense-linux-clang-x86-64-v2-o2-data-11.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v2-o2&workload=exact) · [dense-linux-clang-x86-64-v2-o2-data-12.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v2-o2&workload=exact) · [dense-linux-clang-x86-64-v2-o2-data-13.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v2-o2&workload=exact)

### Zen5 / Clang 23.1.7 / x86-64-v2 / -O3 / dense

[Relative CPU](visualizer.html#profile=dense-linux-clang-x86-64-v2-o3&workload=exact)

[512 B–4 KiB](visualizer.html#profile=dense-linux-clang-x86-64-v2-o3&workload=exact&minimum=512&maximum=4096) · [17–64-byte CPU](visualizer.html#profile=dense-linux-clang-x86-64-v2-o3&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=dense-linux-clang-x86-64-v2-o3&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=dense-linux-clang-x86-64-v2-o3&workload=web)

[dense-linux-clang-x86-64-v2-o3-data-00.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v2-o3&workload=exact) · [dense-linux-clang-x86-64-v2-o3-data-01.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v2-o3&workload=exact) · [dense-linux-clang-x86-64-v2-o3-data-02.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v2-o3&workload=exact) · [dense-linux-clang-x86-64-v2-o3-data-03.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v2-o3&workload=exact) · [dense-linux-clang-x86-64-v2-o3-data-04.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v2-o3&workload=exact) · [dense-linux-clang-x86-64-v2-o3-data-05.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v2-o3&workload=exact) · [dense-linux-clang-x86-64-v2-o3-data-06.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v2-o3&workload=exact) · [dense-linux-clang-x86-64-v2-o3-data-07.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v2-o3&workload=exact) · [dense-linux-clang-x86-64-v2-o3-data-08.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v2-o3&workload=exact) · [dense-linux-clang-x86-64-v2-o3-data-09.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v2-o3&workload=exact) · [dense-linux-clang-x86-64-v2-o3-data-10.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v2-o3&workload=exact) · [dense-linux-clang-x86-64-v2-o3-data-11.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v2-o3&workload=exact) · [dense-linux-clang-x86-64-v2-o3-data-12.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v2-o3&workload=exact) · [dense-linux-clang-x86-64-v2-o3-data-13.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v2-o3&workload=exact)

### Zen5 / Clang 23.1.7 / x86-64-v3 / -O2 / dense

[Relative CPU](visualizer.html#profile=dense-linux-clang-x86-64-v3-o2&workload=exact)

[512 B–4 KiB](visualizer.html#profile=dense-linux-clang-x86-64-v3-o2&workload=exact&minimum=512&maximum=4096) · [17–64-byte CPU](visualizer.html#profile=dense-linux-clang-x86-64-v3-o2&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=dense-linux-clang-x86-64-v3-o2&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=dense-linux-clang-x86-64-v3-o2&workload=web)

[dense-linux-clang-x86-64-v3-o2-data-00.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v3-o2&workload=exact) · [dense-linux-clang-x86-64-v3-o2-data-01.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v3-o2&workload=exact) · [dense-linux-clang-x86-64-v3-o2-data-02.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v3-o2&workload=exact) · [dense-linux-clang-x86-64-v3-o2-data-03.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v3-o2&workload=exact) · [dense-linux-clang-x86-64-v3-o2-data-04.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v3-o2&workload=exact) · [dense-linux-clang-x86-64-v3-o2-data-05.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v3-o2&workload=exact) · [dense-linux-clang-x86-64-v3-o2-data-06.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v3-o2&workload=exact) · [dense-linux-clang-x86-64-v3-o2-data-07.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v3-o2&workload=exact) · [dense-linux-clang-x86-64-v3-o2-data-08.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v3-o2&workload=exact) · [dense-linux-clang-x86-64-v3-o2-data-09.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v3-o2&workload=exact) · [dense-linux-clang-x86-64-v3-o2-data-10.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v3-o2&workload=exact) · [dense-linux-clang-x86-64-v3-o2-data-11.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v3-o2&workload=exact) · [dense-linux-clang-x86-64-v3-o2-data-12.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v3-o2&workload=exact) · [dense-linux-clang-x86-64-v3-o2-data-13.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v3-o2&workload=exact)

### Zen5 / Clang 23.1.7 / x86-64-v3 / -O3 / dense

[Relative CPU](visualizer.html#profile=dense-linux-clang-x86-64-v3-o3&workload=exact)

[512 B–4 KiB](visualizer.html#profile=dense-linux-clang-x86-64-v3-o3&workload=exact&minimum=512&maximum=4096) · [17–64-byte CPU](visualizer.html#profile=dense-linux-clang-x86-64-v3-o3&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=dense-linux-clang-x86-64-v3-o3&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=dense-linux-clang-x86-64-v3-o3&workload=web)

[dense-linux-clang-x86-64-v3-o3-data-00.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v3-o3&workload=exact) · [dense-linux-clang-x86-64-v3-o3-data-01.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v3-o3&workload=exact) · [dense-linux-clang-x86-64-v3-o3-data-02.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v3-o3&workload=exact) · [dense-linux-clang-x86-64-v3-o3-data-03.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v3-o3&workload=exact) · [dense-linux-clang-x86-64-v3-o3-data-04.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v3-o3&workload=exact) · [dense-linux-clang-x86-64-v3-o3-data-05.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v3-o3&workload=exact) · [dense-linux-clang-x86-64-v3-o3-data-06.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v3-o3&workload=exact) · [dense-linux-clang-x86-64-v3-o3-data-07.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v3-o3&workload=exact) · [dense-linux-clang-x86-64-v3-o3-data-08.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v3-o3&workload=exact) · [dense-linux-clang-x86-64-v3-o3-data-09.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v3-o3&workload=exact) · [dense-linux-clang-x86-64-v3-o3-data-10.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v3-o3&workload=exact) · [dense-linux-clang-x86-64-v3-o3-data-11.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v3-o3&workload=exact) · [dense-linux-clang-x86-64-v3-o3-data-12.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v3-o3&workload=exact) · [dense-linux-clang-x86-64-v3-o3-data-13.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v3-o3&workload=exact)

### Zen5 / Clang 23.1.7 / x86-64-v4 / -O2 / dense

[Relative CPU](visualizer.html#profile=dense-linux-clang-x86-64-v4-o2&workload=exact)

[512 B–4 KiB](visualizer.html#profile=dense-linux-clang-x86-64-v4-o2&workload=exact&minimum=512&maximum=4096) · [17–64-byte CPU](visualizer.html#profile=dense-linux-clang-x86-64-v4-o2&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=dense-linux-clang-x86-64-v4-o2&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=dense-linux-clang-x86-64-v4-o2&workload=web)

[dense-linux-clang-x86-64-v4-o2-data-00.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v4-o2&workload=exact) · [dense-linux-clang-x86-64-v4-o2-data-01.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v4-o2&workload=exact) · [dense-linux-clang-x86-64-v4-o2-data-02.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v4-o2&workload=exact) · [dense-linux-clang-x86-64-v4-o2-data-03.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v4-o2&workload=exact) · [dense-linux-clang-x86-64-v4-o2-data-04.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v4-o2&workload=exact) · [dense-linux-clang-x86-64-v4-o2-data-05.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v4-o2&workload=exact) · [dense-linux-clang-x86-64-v4-o2-data-06.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v4-o2&workload=exact) · [dense-linux-clang-x86-64-v4-o2-data-07.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v4-o2&workload=exact) · [dense-linux-clang-x86-64-v4-o2-data-08.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v4-o2&workload=exact) · [dense-linux-clang-x86-64-v4-o2-data-09.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v4-o2&workload=exact) · [dense-linux-clang-x86-64-v4-o2-data-10.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v4-o2&workload=exact) · [dense-linux-clang-x86-64-v4-o2-data-11.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v4-o2&workload=exact) · [dense-linux-clang-x86-64-v4-o2-data-12.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v4-o2&workload=exact) · [dense-linux-clang-x86-64-v4-o2-data-13.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v4-o2&workload=exact)

### Zen5 / Clang 23.1.7 / x86-64-v4 / -O3 / dense

[Relative CPU](visualizer.html#profile=dense-linux-clang-x86-64-v4-o3&workload=exact)

[512 B–4 KiB](visualizer.html#profile=dense-linux-clang-x86-64-v4-o3&workload=exact&minimum=512&maximum=4096) · [17–64-byte CPU](visualizer.html#profile=dense-linux-clang-x86-64-v4-o3&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=dense-linux-clang-x86-64-v4-o3&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=dense-linux-clang-x86-64-v4-o3&workload=web)

[dense-linux-clang-x86-64-v4-o3-data-00.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v4-o3&workload=exact) · [dense-linux-clang-x86-64-v4-o3-data-01.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v4-o3&workload=exact) · [dense-linux-clang-x86-64-v4-o3-data-02.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v4-o3&workload=exact) · [dense-linux-clang-x86-64-v4-o3-data-03.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v4-o3&workload=exact) · [dense-linux-clang-x86-64-v4-o3-data-04.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v4-o3&workload=exact) · [dense-linux-clang-x86-64-v4-o3-data-05.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v4-o3&workload=exact) · [dense-linux-clang-x86-64-v4-o3-data-06.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v4-o3&workload=exact) · [dense-linux-clang-x86-64-v4-o3-data-07.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v4-o3&workload=exact) · [dense-linux-clang-x86-64-v4-o3-data-08.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v4-o3&workload=exact) · [dense-linux-clang-x86-64-v4-o3-data-09.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v4-o3&workload=exact) · [dense-linux-clang-x86-64-v4-o3-data-10.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v4-o3&workload=exact) · [dense-linux-clang-x86-64-v4-o3-data-11.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v4-o3&workload=exact) · [dense-linux-clang-x86-64-v4-o3-data-12.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v4-o3&workload=exact) · [dense-linux-clang-x86-64-v4-o3-data-13.csv.xz](visualizer.html#profile=dense-linux-clang-x86-64-v4-o3&workload=exact)

### Zen5 / GCC 15.2 / x86-64-v1 / -O2 / dense

[Relative CPU](visualizer.html#profile=dense-linux-gcc-x86-64-v1-o2&workload=exact)

[512 B–4 KiB](visualizer.html#profile=dense-linux-gcc-x86-64-v1-o2&workload=exact&minimum=512&maximum=4096) · [17–64-byte CPU](visualizer.html#profile=dense-linux-gcc-x86-64-v1-o2&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=dense-linux-gcc-x86-64-v1-o2&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=dense-linux-gcc-x86-64-v1-o2&workload=web)

[dense-linux-gcc-x86-64-v1-o2-data-00.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v1-o2&workload=exact) · [dense-linux-gcc-x86-64-v1-o2-data-01.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v1-o2&workload=exact) · [dense-linux-gcc-x86-64-v1-o2-data-02.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v1-o2&workload=exact) · [dense-linux-gcc-x86-64-v1-o2-data-03.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v1-o2&workload=exact) · [dense-linux-gcc-x86-64-v1-o2-data-04.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v1-o2&workload=exact) · [dense-linux-gcc-x86-64-v1-o2-data-05.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v1-o2&workload=exact) · [dense-linux-gcc-x86-64-v1-o2-data-06.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v1-o2&workload=exact) · [dense-linux-gcc-x86-64-v1-o2-data-07.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v1-o2&workload=exact) · [dense-linux-gcc-x86-64-v1-o2-data-08.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v1-o2&workload=exact) · [dense-linux-gcc-x86-64-v1-o2-data-09.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v1-o2&workload=exact) · [dense-linux-gcc-x86-64-v1-o2-data-10.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v1-o2&workload=exact) · [dense-linux-gcc-x86-64-v1-o2-data-11.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v1-o2&workload=exact) · [dense-linux-gcc-x86-64-v1-o2-data-12.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v1-o2&workload=exact) · [dense-linux-gcc-x86-64-v1-o2-data-13.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v1-o2&workload=exact)

### Zen5 / GCC 15.2 / x86-64-v1 / -O3 / dense

[Relative CPU](visualizer.html#profile=dense-linux-gcc-x86-64-v1-o3&workload=exact)

[512 B–4 KiB](visualizer.html#profile=dense-linux-gcc-x86-64-v1-o3&workload=exact&minimum=512&maximum=4096) · [17–64-byte CPU](visualizer.html#profile=dense-linux-gcc-x86-64-v1-o3&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=dense-linux-gcc-x86-64-v1-o3&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=dense-linux-gcc-x86-64-v1-o3&workload=web)

[dense-linux-gcc-x86-64-v1-o3-data-00.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v1-o3&workload=exact) · [dense-linux-gcc-x86-64-v1-o3-data-01.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v1-o3&workload=exact) · [dense-linux-gcc-x86-64-v1-o3-data-02.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v1-o3&workload=exact) · [dense-linux-gcc-x86-64-v1-o3-data-03.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v1-o3&workload=exact) · [dense-linux-gcc-x86-64-v1-o3-data-04.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v1-o3&workload=exact) · [dense-linux-gcc-x86-64-v1-o3-data-05.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v1-o3&workload=exact) · [dense-linux-gcc-x86-64-v1-o3-data-06.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v1-o3&workload=exact) · [dense-linux-gcc-x86-64-v1-o3-data-07.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v1-o3&workload=exact) · [dense-linux-gcc-x86-64-v1-o3-data-08.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v1-o3&workload=exact) · [dense-linux-gcc-x86-64-v1-o3-data-09.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v1-o3&workload=exact) · [dense-linux-gcc-x86-64-v1-o3-data-10.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v1-o3&workload=exact) · [dense-linux-gcc-x86-64-v1-o3-data-11.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v1-o3&workload=exact) · [dense-linux-gcc-x86-64-v1-o3-data-12.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v1-o3&workload=exact) · [dense-linux-gcc-x86-64-v1-o3-data-13.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v1-o3&workload=exact)

### Zen5 / GCC 15.2 / x86-64-v2 / -O2 / dense

[Relative CPU](visualizer.html#profile=dense-linux-gcc-x86-64-v2-o2&workload=exact)

[512 B–4 KiB](visualizer.html#profile=dense-linux-gcc-x86-64-v2-o2&workload=exact&minimum=512&maximum=4096) · [17–64-byte CPU](visualizer.html#profile=dense-linux-gcc-x86-64-v2-o2&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=dense-linux-gcc-x86-64-v2-o2&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=dense-linux-gcc-x86-64-v2-o2&workload=web)

[dense-linux-gcc-x86-64-v2-o2-data-00.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v2-o2&workload=exact) · [dense-linux-gcc-x86-64-v2-o2-data-01.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v2-o2&workload=exact) · [dense-linux-gcc-x86-64-v2-o2-data-02.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v2-o2&workload=exact) · [dense-linux-gcc-x86-64-v2-o2-data-03.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v2-o2&workload=exact) · [dense-linux-gcc-x86-64-v2-o2-data-04.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v2-o2&workload=exact) · [dense-linux-gcc-x86-64-v2-o2-data-05.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v2-o2&workload=exact) · [dense-linux-gcc-x86-64-v2-o2-data-06.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v2-o2&workload=exact) · [dense-linux-gcc-x86-64-v2-o2-data-07.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v2-o2&workload=exact) · [dense-linux-gcc-x86-64-v2-o2-data-08.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v2-o2&workload=exact) · [dense-linux-gcc-x86-64-v2-o2-data-09.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v2-o2&workload=exact) · [dense-linux-gcc-x86-64-v2-o2-data-10.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v2-o2&workload=exact) · [dense-linux-gcc-x86-64-v2-o2-data-11.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v2-o2&workload=exact) · [dense-linux-gcc-x86-64-v2-o2-data-12.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v2-o2&workload=exact) · [dense-linux-gcc-x86-64-v2-o2-data-13.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v2-o2&workload=exact)

### Zen5 / GCC 15.2 / x86-64-v2 / -O3 / dense

[Relative CPU](visualizer.html#profile=dense-linux-gcc-x86-64-v2-o3&workload=exact)

[512 B–4 KiB](visualizer.html#profile=dense-linux-gcc-x86-64-v2-o3&workload=exact&minimum=512&maximum=4096) · [17–64-byte CPU](visualizer.html#profile=dense-linux-gcc-x86-64-v2-o3&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=dense-linux-gcc-x86-64-v2-o3&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=dense-linux-gcc-x86-64-v2-o3&workload=web)

[dense-linux-gcc-x86-64-v2-o3-data-00.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v2-o3&workload=exact) · [dense-linux-gcc-x86-64-v2-o3-data-01.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v2-o3&workload=exact) · [dense-linux-gcc-x86-64-v2-o3-data-02.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v2-o3&workload=exact) · [dense-linux-gcc-x86-64-v2-o3-data-03.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v2-o3&workload=exact) · [dense-linux-gcc-x86-64-v2-o3-data-04.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v2-o3&workload=exact) · [dense-linux-gcc-x86-64-v2-o3-data-05.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v2-o3&workload=exact) · [dense-linux-gcc-x86-64-v2-o3-data-06.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v2-o3&workload=exact) · [dense-linux-gcc-x86-64-v2-o3-data-07.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v2-o3&workload=exact) · [dense-linux-gcc-x86-64-v2-o3-data-08.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v2-o3&workload=exact) · [dense-linux-gcc-x86-64-v2-o3-data-09.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v2-o3&workload=exact) · [dense-linux-gcc-x86-64-v2-o3-data-10.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v2-o3&workload=exact) · [dense-linux-gcc-x86-64-v2-o3-data-11.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v2-o3&workload=exact) · [dense-linux-gcc-x86-64-v2-o3-data-12.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v2-o3&workload=exact) · [dense-linux-gcc-x86-64-v2-o3-data-13.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v2-o3&workload=exact)

### Zen5 / GCC 15.2 / x86-64-v3 / -O2 / dense

[Relative CPU](visualizer.html#profile=dense-linux-gcc-x86-64-v3-o2&workload=exact)

[512 B–4 KiB](visualizer.html#profile=dense-linux-gcc-x86-64-v3-o2&workload=exact&minimum=512&maximum=4096) · [17–64-byte CPU](visualizer.html#profile=dense-linux-gcc-x86-64-v3-o2&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=dense-linux-gcc-x86-64-v3-o2&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=dense-linux-gcc-x86-64-v3-o2&workload=web)

[dense-linux-gcc-x86-64-v3-o2-data-00.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v3-o2&workload=exact) · [dense-linux-gcc-x86-64-v3-o2-data-01.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v3-o2&workload=exact) · [dense-linux-gcc-x86-64-v3-o2-data-02.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v3-o2&workload=exact) · [dense-linux-gcc-x86-64-v3-o2-data-03.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v3-o2&workload=exact) · [dense-linux-gcc-x86-64-v3-o2-data-04.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v3-o2&workload=exact) · [dense-linux-gcc-x86-64-v3-o2-data-05.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v3-o2&workload=exact) · [dense-linux-gcc-x86-64-v3-o2-data-06.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v3-o2&workload=exact) · [dense-linux-gcc-x86-64-v3-o2-data-07.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v3-o2&workload=exact) · [dense-linux-gcc-x86-64-v3-o2-data-08.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v3-o2&workload=exact) · [dense-linux-gcc-x86-64-v3-o2-data-09.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v3-o2&workload=exact) · [dense-linux-gcc-x86-64-v3-o2-data-10.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v3-o2&workload=exact) · [dense-linux-gcc-x86-64-v3-o2-data-11.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v3-o2&workload=exact) · [dense-linux-gcc-x86-64-v3-o2-data-12.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v3-o2&workload=exact) · [dense-linux-gcc-x86-64-v3-o2-data-13.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v3-o2&workload=exact)

### Zen5 / GCC 15.2 / x86-64-v3 / -O3 / dense

[Relative CPU](visualizer.html#profile=dense-linux-gcc-x86-64-v3-o3&workload=exact)

[512 B–4 KiB](visualizer.html#profile=dense-linux-gcc-x86-64-v3-o3&workload=exact&minimum=512&maximum=4096) · [17–64-byte CPU](visualizer.html#profile=dense-linux-gcc-x86-64-v3-o3&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=dense-linux-gcc-x86-64-v3-o3&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=dense-linux-gcc-x86-64-v3-o3&workload=web)

[dense-linux-gcc-x86-64-v3-o3-data-00.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v3-o3&workload=exact) · [dense-linux-gcc-x86-64-v3-o3-data-01.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v3-o3&workload=exact) · [dense-linux-gcc-x86-64-v3-o3-data-02.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v3-o3&workload=exact) · [dense-linux-gcc-x86-64-v3-o3-data-03.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v3-o3&workload=exact) · [dense-linux-gcc-x86-64-v3-o3-data-04.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v3-o3&workload=exact) · [dense-linux-gcc-x86-64-v3-o3-data-05.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v3-o3&workload=exact) · [dense-linux-gcc-x86-64-v3-o3-data-06.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v3-o3&workload=exact) · [dense-linux-gcc-x86-64-v3-o3-data-07.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v3-o3&workload=exact) · [dense-linux-gcc-x86-64-v3-o3-data-08.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v3-o3&workload=exact) · [dense-linux-gcc-x86-64-v3-o3-data-09.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v3-o3&workload=exact) · [dense-linux-gcc-x86-64-v3-o3-data-10.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v3-o3&workload=exact) · [dense-linux-gcc-x86-64-v3-o3-data-11.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v3-o3&workload=exact) · [dense-linux-gcc-x86-64-v3-o3-data-12.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v3-o3&workload=exact) · [dense-linux-gcc-x86-64-v3-o3-data-13.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v3-o3&workload=exact)

### Zen5 / GCC 15.2 / x86-64-v4 / -O2 / dense

[Relative CPU](visualizer.html#profile=dense-linux-gcc-x86-64-v4-o2&workload=exact)

[512 B–4 KiB](visualizer.html#profile=dense-linux-gcc-x86-64-v4-o2&workload=exact&minimum=512&maximum=4096) · [17–64-byte CPU](visualizer.html#profile=dense-linux-gcc-x86-64-v4-o2&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=dense-linux-gcc-x86-64-v4-o2&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=dense-linux-gcc-x86-64-v4-o2&workload=web)

[dense-linux-gcc-x86-64-v4-o2-data-00.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v4-o2&workload=exact) · [dense-linux-gcc-x86-64-v4-o2-data-01.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v4-o2&workload=exact) · [dense-linux-gcc-x86-64-v4-o2-data-02.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v4-o2&workload=exact) · [dense-linux-gcc-x86-64-v4-o2-data-03.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v4-o2&workload=exact) · [dense-linux-gcc-x86-64-v4-o2-data-04.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v4-o2&workload=exact) · [dense-linux-gcc-x86-64-v4-o2-data-05.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v4-o2&workload=exact) · [dense-linux-gcc-x86-64-v4-o2-data-06.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v4-o2&workload=exact) · [dense-linux-gcc-x86-64-v4-o2-data-07.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v4-o2&workload=exact) · [dense-linux-gcc-x86-64-v4-o2-data-08.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v4-o2&workload=exact) · [dense-linux-gcc-x86-64-v4-o2-data-09.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v4-o2&workload=exact) · [dense-linux-gcc-x86-64-v4-o2-data-10.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v4-o2&workload=exact) · [dense-linux-gcc-x86-64-v4-o2-data-11.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v4-o2&workload=exact) · [dense-linux-gcc-x86-64-v4-o2-data-12.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v4-o2&workload=exact) · [dense-linux-gcc-x86-64-v4-o2-data-13.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v4-o2&workload=exact)

### Zen5 / GCC 15.2 / x86-64-v4 / -O3 / dense

[Relative CPU](visualizer.html#profile=dense-linux-gcc-x86-64-v4-o3&workload=exact)

[512 B–4 KiB](visualizer.html#profile=dense-linux-gcc-x86-64-v4-o3&workload=exact&minimum=512&maximum=4096) · [17–64-byte CPU](visualizer.html#profile=dense-linux-gcc-x86-64-v4-o3&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=dense-linux-gcc-x86-64-v4-o3&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=dense-linux-gcc-x86-64-v4-o3&workload=web)

[dense-linux-gcc-x86-64-v4-o3-data-00.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v4-o3&workload=exact) · [dense-linux-gcc-x86-64-v4-o3-data-01.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v4-o3&workload=exact) · [dense-linux-gcc-x86-64-v4-o3-data-02.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v4-o3&workload=exact) · [dense-linux-gcc-x86-64-v4-o3-data-03.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v4-o3&workload=exact) · [dense-linux-gcc-x86-64-v4-o3-data-04.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v4-o3&workload=exact) · [dense-linux-gcc-x86-64-v4-o3-data-05.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v4-o3&workload=exact) · [dense-linux-gcc-x86-64-v4-o3-data-06.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v4-o3&workload=exact) · [dense-linux-gcc-x86-64-v4-o3-data-07.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v4-o3&workload=exact) · [dense-linux-gcc-x86-64-v4-o3-data-08.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v4-o3&workload=exact) · [dense-linux-gcc-x86-64-v4-o3-data-09.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v4-o3&workload=exact) · [dense-linux-gcc-x86-64-v4-o3-data-10.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v4-o3&workload=exact) · [dense-linux-gcc-x86-64-v4-o3-data-11.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v4-o3&workload=exact) · [dense-linux-gcc-x86-64-v4-o3-data-12.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v4-o3&workload=exact) · [dense-linux-gcc-x86-64-v4-o3-data-13.csv.xz](visualizer.html#profile=dense-linux-gcc-x86-64-v4-o3&workload=exact)

### M5 Pro / Clang 23.1.5 / apple-m1 / -O2 / dense

[Relative CPU](visualizer.html#profile=dense-macos-apple-m1-o2&workload=exact)

[512 B–4 KiB](visualizer.html#profile=dense-macos-apple-m1-o2&workload=exact&minimum=512&maximum=4096) · [17–64-byte CPU](visualizer.html#profile=dense-macos-apple-m1-o2&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=dense-macos-apple-m1-o2&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=dense-macos-apple-m1-o2&workload=web)

[dense-macos-apple-m1-o2-data-00.csv.xz](visualizer.html#profile=dense-macos-apple-m1-o2&workload=exact) · [dense-macos-apple-m1-o2-data-01.csv.xz](visualizer.html#profile=dense-macos-apple-m1-o2&workload=exact) · [dense-macos-apple-m1-o2-data-02.csv.xz](visualizer.html#profile=dense-macos-apple-m1-o2&workload=exact) · [dense-macos-apple-m1-o2-data-03.csv.xz](visualizer.html#profile=dense-macos-apple-m1-o2&workload=exact) · [dense-macos-apple-m1-o2-data-04.csv.xz](visualizer.html#profile=dense-macos-apple-m1-o2&workload=exact) · [dense-macos-apple-m1-o2-data-05.csv.xz](visualizer.html#profile=dense-macos-apple-m1-o2&workload=exact) · [dense-macos-apple-m1-o2-data-06.csv.xz](visualizer.html#profile=dense-macos-apple-m1-o2&workload=exact) · [dense-macos-apple-m1-o2-data-07.csv.xz](visualizer.html#profile=dense-macos-apple-m1-o2&workload=exact) · [dense-macos-apple-m1-o2-data-08.csv.xz](visualizer.html#profile=dense-macos-apple-m1-o2&workload=exact) · [dense-macos-apple-m1-o2-data-09.csv.xz](visualizer.html#profile=dense-macos-apple-m1-o2&workload=exact) · [dense-macos-apple-m1-o2-data-10.csv.xz](visualizer.html#profile=dense-macos-apple-m1-o2&workload=exact) · [dense-macos-apple-m1-o2-data-11.csv.xz](visualizer.html#profile=dense-macos-apple-m1-o2&workload=exact) · [dense-macos-apple-m1-o2-data-12.csv.xz](visualizer.html#profile=dense-macos-apple-m1-o2&workload=exact) · [dense-macos-apple-m1-o2-data-13.csv.xz](visualizer.html#profile=dense-macos-apple-m1-o2&workload=exact)

### M5 Pro / Clang 23.1.5 / apple-m1 / -O3 / dense

[Relative CPU](visualizer.html#profile=dense-macos-apple-m1-o3&workload=exact)

[512 B–4 KiB](visualizer.html#profile=dense-macos-apple-m1-o3&workload=exact&minimum=512&maximum=4096) · [17–64-byte CPU](visualizer.html#profile=dense-macos-apple-m1-o3&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=dense-macos-apple-m1-o3&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=dense-macos-apple-m1-o3&workload=web)

[dense-macos-apple-m1-o3-data-00.csv.xz](visualizer.html#profile=dense-macos-apple-m1-o3&workload=exact) · [dense-macos-apple-m1-o3-data-01.csv.xz](visualizer.html#profile=dense-macos-apple-m1-o3&workload=exact) · [dense-macos-apple-m1-o3-data-02.csv.xz](visualizer.html#profile=dense-macos-apple-m1-o3&workload=exact) · [dense-macos-apple-m1-o3-data-03.csv.xz](visualizer.html#profile=dense-macos-apple-m1-o3&workload=exact) · [dense-macos-apple-m1-o3-data-04.csv.xz](visualizer.html#profile=dense-macos-apple-m1-o3&workload=exact) · [dense-macos-apple-m1-o3-data-05.csv.xz](visualizer.html#profile=dense-macos-apple-m1-o3&workload=exact) · [dense-macos-apple-m1-o3-data-06.csv.xz](visualizer.html#profile=dense-macos-apple-m1-o3&workload=exact) · [dense-macos-apple-m1-o3-data-07.csv.xz](visualizer.html#profile=dense-macos-apple-m1-o3&workload=exact) · [dense-macos-apple-m1-o3-data-08.csv.xz](visualizer.html#profile=dense-macos-apple-m1-o3&workload=exact) · [dense-macos-apple-m1-o3-data-09.csv.xz](visualizer.html#profile=dense-macos-apple-m1-o3&workload=exact) · [dense-macos-apple-m1-o3-data-10.csv.xz](visualizer.html#profile=dense-macos-apple-m1-o3&workload=exact) · [dense-macos-apple-m1-o3-data-11.csv.xz](visualizer.html#profile=dense-macos-apple-m1-o3&workload=exact) · [dense-macos-apple-m1-o3-data-12.csv.xz](visualizer.html#profile=dense-macos-apple-m1-o3&workload=exact) · [dense-macos-apple-m1-o3-data-13.csv.xz](visualizer.html#profile=dense-macos-apple-m1-o3&workload=exact)

### M5 Pro / Clang 23.1.5 / apple-m5 / -O2 / dense

[Relative CPU](visualizer.html#profile=dense-macos-apple-m5-o2&workload=exact)

[512 B–4 KiB](visualizer.html#profile=dense-macos-apple-m5-o2&workload=exact&minimum=512&maximum=4096) · [17–64-byte CPU](visualizer.html#profile=dense-macos-apple-m5-o2&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=dense-macos-apple-m5-o2&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=dense-macos-apple-m5-o2&workload=web)

[dense-macos-apple-m5-o2-data-00.csv.xz](visualizer.html#profile=dense-macos-apple-m5-o2&workload=exact) · [dense-macos-apple-m5-o2-data-01.csv.xz](visualizer.html#profile=dense-macos-apple-m5-o2&workload=exact) · [dense-macos-apple-m5-o2-data-02.csv.xz](visualizer.html#profile=dense-macos-apple-m5-o2&workload=exact) · [dense-macos-apple-m5-o2-data-03.csv.xz](visualizer.html#profile=dense-macos-apple-m5-o2&workload=exact) · [dense-macos-apple-m5-o2-data-04.csv.xz](visualizer.html#profile=dense-macos-apple-m5-o2&workload=exact) · [dense-macos-apple-m5-o2-data-05.csv.xz](visualizer.html#profile=dense-macos-apple-m5-o2&workload=exact) · [dense-macos-apple-m5-o2-data-06.csv.xz](visualizer.html#profile=dense-macos-apple-m5-o2&workload=exact) · [dense-macos-apple-m5-o2-data-07.csv.xz](visualizer.html#profile=dense-macos-apple-m5-o2&workload=exact) · [dense-macos-apple-m5-o2-data-08.csv.xz](visualizer.html#profile=dense-macos-apple-m5-o2&workload=exact) · [dense-macos-apple-m5-o2-data-09.csv.xz](visualizer.html#profile=dense-macos-apple-m5-o2&workload=exact) · [dense-macos-apple-m5-o2-data-10.csv.xz](visualizer.html#profile=dense-macos-apple-m5-o2&workload=exact) · [dense-macos-apple-m5-o2-data-11.csv.xz](visualizer.html#profile=dense-macos-apple-m5-o2&workload=exact) · [dense-macos-apple-m5-o2-data-12.csv.xz](visualizer.html#profile=dense-macos-apple-m5-o2&workload=exact) · [dense-macos-apple-m5-o2-data-13.csv.xz](visualizer.html#profile=dense-macos-apple-m5-o2&workload=exact)

### M5 Pro / Clang 23.1.5 / apple-m5 / -O3 / dense

[Relative CPU](visualizer.html#profile=dense-macos-apple-m5-o3&workload=exact)

[512 B–4 KiB](visualizer.html#profile=dense-macos-apple-m5-o3&workload=exact&minimum=512&maximum=4096) · [17–64-byte CPU](visualizer.html#profile=dense-macos-apple-m5-o3&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=dense-macos-apple-m5-o3&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=dense-macos-apple-m5-o3&workload=web)

[dense-macos-apple-m5-o3-data-00.csv.xz](visualizer.html#profile=dense-macos-apple-m5-o3&workload=exact) · [dense-macos-apple-m5-o3-data-01.csv.xz](visualizer.html#profile=dense-macos-apple-m5-o3&workload=exact) · [dense-macos-apple-m5-o3-data-02.csv.xz](visualizer.html#profile=dense-macos-apple-m5-o3&workload=exact) · [dense-macos-apple-m5-o3-data-03.csv.xz](visualizer.html#profile=dense-macos-apple-m5-o3&workload=exact) · [dense-macos-apple-m5-o3-data-04.csv.xz](visualizer.html#profile=dense-macos-apple-m5-o3&workload=exact) · [dense-macos-apple-m5-o3-data-05.csv.xz](visualizer.html#profile=dense-macos-apple-m5-o3&workload=exact) · [dense-macos-apple-m5-o3-data-06.csv.xz](visualizer.html#profile=dense-macos-apple-m5-o3&workload=exact) · [dense-macos-apple-m5-o3-data-07.csv.xz](visualizer.html#profile=dense-macos-apple-m5-o3&workload=exact) · [dense-macos-apple-m5-o3-data-08.csv.xz](visualizer.html#profile=dense-macos-apple-m5-o3&workload=exact) · [dense-macos-apple-m5-o3-data-09.csv.xz](visualizer.html#profile=dense-macos-apple-m5-o3&workload=exact) · [dense-macos-apple-m5-o3-data-10.csv.xz](visualizer.html#profile=dense-macos-apple-m5-o3&workload=exact) · [dense-macos-apple-m5-o3-data-11.csv.xz](visualizer.html#profile=dense-macos-apple-m5-o3&workload=exact) · [dense-macos-apple-m5-o3-data-12.csv.xz](visualizer.html#profile=dense-macos-apple-m5-o3&workload=exact) · [dense-macos-apple-m5-o3-data-13.csv.xz](visualizer.html#profile=dense-macos-apple-m5-o3&workload=exact)

### Zen5 / Clang 23.1.7 / x86-64-v4 / -O2 / repeat

[Relative CPU](visualizer.html#profile=repeat-linux-clang-x86-64-v4-o2&workload=exact)

[512 B–4 KiB](visualizer.html#profile=repeat-linux-clang-x86-64-v4-o2&workload=exact&minimum=512&maximum=4096) · [17–64-byte CPU](visualizer.html#profile=repeat-linux-clang-x86-64-v4-o2&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=repeat-linux-clang-x86-64-v4-o2&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=repeat-linux-clang-x86-64-v4-o2&workload=web)

[repeat-linux-clang-x86-64-v4-o2-data-00.csv.xz](visualizer.html#profile=repeat-linux-clang-x86-64-v4-o2&workload=exact) · [repeat-linux-clang-x86-64-v4-o2-data-01.csv.xz](visualizer.html#profile=repeat-linux-clang-x86-64-v4-o2&workload=exact) · [repeat-linux-clang-x86-64-v4-o2-data-02.csv.xz](visualizer.html#profile=repeat-linux-clang-x86-64-v4-o2&workload=exact)

### Zen5 / GCC 15.2 / x86-64-v4 / -O2 / repeat

[Relative CPU](visualizer.html#profile=repeat-linux-gcc-x86-64-v4-o2&workload=exact)

[512 B–4 KiB](visualizer.html#profile=repeat-linux-gcc-x86-64-v4-o2&workload=exact&minimum=512&maximum=4096) · [17–64-byte CPU](visualizer.html#profile=repeat-linux-gcc-x86-64-v4-o2&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=repeat-linux-gcc-x86-64-v4-o2&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=repeat-linux-gcc-x86-64-v4-o2&workload=web)

[repeat-linux-gcc-x86-64-v4-o2-data-00.csv.xz](visualizer.html#profile=repeat-linux-gcc-x86-64-v4-o2&workload=exact) · [repeat-linux-gcc-x86-64-v4-o2-data-01.csv.xz](visualizer.html#profile=repeat-linux-gcc-x86-64-v4-o2&workload=exact) · [repeat-linux-gcc-x86-64-v4-o2-data-02.csv.xz](visualizer.html#profile=repeat-linux-gcc-x86-64-v4-o2&workload=exact)

### M5 Pro / Clang 23.1.5 / apple-m5 / -O2 / repeat

[Relative CPU](visualizer.html#profile=repeat-macos-apple-m5-o2&workload=exact)

[512 B–4 KiB](visualizer.html#profile=repeat-macos-apple-m5-o2&workload=exact&minimum=512&maximum=4096) · [17–64-byte CPU](visualizer.html#profile=repeat-macos-apple-m5-o2&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=repeat-macos-apple-m5-o2&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=repeat-macos-apple-m5-o2&workload=web)

[repeat-macos-apple-m5-o2-data-00.csv.xz](visualizer.html#profile=repeat-macos-apple-m5-o2&workload=exact) · [repeat-macos-apple-m5-o2-data-01.csv.xz](visualizer.html#profile=repeat-macos-apple-m5-o2&workload=exact) · [repeat-macos-apple-m5-o2-data-02.csv.xz](visualizer.html#profile=repeat-macos-apple-m5-o2&workload=exact)
