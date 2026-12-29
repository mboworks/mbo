# Tembo lane reduction

The fifth template argument selects multiply or XOR bulk-lane reduction. Multiply remains the default.
The bulk loop, length mode, lane initialization, tail processing, and finalizer are identical within each pair.
`_X` identifies XOR reduction; unsuffixed names use multiply reduction.

## Quality

| XOR configuration |                                                              SMHasher3 result | LE verification | BE verification |
| ----------------- | ----------------------------------------------------------------------------: | --------------: | --------------: |
| `tembo_3_4_X`     |           [188/188](tembo_reduction_20261229/quality/full-3_4-default.log.xz) |      `7BA31E3E` |      `DE876FBC` |
| `tembo_4_4_X`     |           [188/188](tembo_reduction_20261229/quality/full-4_4-default.log.xz) |      `FCE63BE9` |      `9880E096` |
| `tembo_5_4_X`     | [FAIL (focused)](tembo_reduction_20261229/quality/focused-5_4-default.log.xz) |      `E53CEC72` |      `32B423E5` |
| `tembo_6_4_X`     |           [188/188](tembo_reduction_20261229/quality/full-6_4-default.log.xz) |      `05E89C3B` |      `91E5D245` |
| `tembo_7_4_X`     |           [188/188](tembo_reduction_20261229/quality/full-7_4-default.log.xz) |      `0DA205B2` |      `4DE624A5` |
| `tembo_8_4_X`     |           [188/188](tembo_reduction_20261229/quality/full-8_4-default.log.xz) |      `F4C42245` |      `B2E7E734` |
| `tembo_8_8_X`     |           [188/188](tembo_reduction_20261229/quality/full-8_8-default.log.xz) |      `B9BD9F2C` |      `A74D9D96` |
| `tembo_12_4_X`    |          [188/188](tembo_reduction_20261229/quality/full-12_4-default.log.xz) |      `70BD8CB4` |      `65C5D13F` |
| `tembo_12_8_X`    |          [188/188](tembo_reduction_20261229/quality/full-12_8-default.log.xz) |      `276A8C53` |      `24266D71` |
| `tembo_16_4_X`    |          [188/188](tembo_reduction_20261229/quality/full-16_4-default.log.xz) |      `6E7C3929` |      `9D5C91F6` |
| `tembo_16_8_X`    |          [188/188](tembo_reduction_20261229/quality/full-16_8-default.log.xz) |      `0D47ED5C` |      `75FC54C4` |

The existing [default configurations](tembo_quality_20261229.md) retain their 188/188 results and outputs.
The new runs verify their existing LE and BE fingerprints before testing XOR configurations.
Every XOR configuration is screened with Sanity, Permutation, and SeedZeroes; configurations passing
that screen receive the complete battery. A focused failure is not a complete 188-test result.

The five-lane XOR configuration fails SeedZeroes at the 1280-byte bound with its existing length mode
disabled. Its performance measurements describe that exact failing configuration.

## Interactive comparison

[Open the reduction visualizer](tembo_reduction_20261229/visualizer.html) in the release documentation,
or download the standalone HTML and open it locally. Select either reduction and the references,
switch between CPU time and throughput, choose an absolute or relative scale, and highlight a line.

Unsuffixed Tembo names are grouped under Multiply reduction; `_X` names are grouped under XOR reduction.
The initial selection omits the failing five-lane XOR configuration; it remains available for explicit comparison.

## Measurements

Each machine/compiler profile measures 24 algorithms: eleven matched Tembo pairs, Fambo, and rapidhash.
Each algorithm has 64 exact lengths from 1 through 4096 bytes, plus nine Short and nine Web bounds.
There are **1968 cases per round, nine randomized rounds per profile**. All three profiles measure the
same implementation revision. Builds and quality tests run separately from timing on each machine.

CPU time is the mean fastest three samples; throughput is the mean highest three. Table percentages
are geometric means of paired XOR/multiply CPU ratios at equally weighted measured sizes.
Bulk exact includes lengths at least `16 * lanes`; >1 KiB includes lengths above 1024 bytes.
Negative percentages mean XOR uses less CPU. Small differences can vary with compiler and code layout.

### M5 Pro / Clang 23.1.5

| Configuration | All exact | Bulk exact | >1 KiB exact | Short mix | Web mix |
| ------------- | --------: | ---------: | -----------: | --------: | ------: |
| `tembo_3_4`   |    -2.22% |     -3.67% |       +0.10% |    +3.07% |  +1.26% |
| `tembo_4_4`   |    -1.64% |     -2.96% |       -0.22% |    +3.41% |  +6.03% |
| `tembo_5_4`   |    -1.50% |     -4.24% |       -0.53% |    +1.85% |  +2.85% |
| `tembo_6_4`   |    -1.33% |     -4.62% |       -1.10% |    -0.49% |  +1.84% |
| `tembo_7_4`   |    +0.61% |     -6.57% |       -3.30% |    +3.84% |  +6.84% |
| `tembo_8_4`   |    -0.10% |     -7.45% |       -3.52% |    +7.87% |  +2.19% |
| `tembo_8_8`   |    -2.62% |     -6.80% |       -2.98% |    +0.74% |  -2.97% |
| `tembo_12_4`  |    -2.22% |     -7.02% |       -3.54% |    +2.67% |  +6.88% |
| `tembo_12_8`  |    -2.80% |     -6.92% |       -3.37% |    -0.25% |  -4.96% |
| `tembo_16_4`  |    -0.57% |     -8.10% |       -5.36% |    +4.09% |  +4.96% |
| `tembo_16_8`  |    -2.17% |     -7.92% |       -5.12% |    +0.17% |  -4.64% |

![Paired CPU ratios](tembo_reduction_20261229/macos-relative.svg)

![Absolute CPU time](tembo_reduction_20261229/macos-cpu.svg)

![Short throughput](tembo_reduction_20261229/macos-short.svg)

![Web throughput](tembo_reduction_20261229/macos-web.svg)

[All cases as CSV](tembo_reduction_20261229/macos.csv) · [Profile JSON](tembo_reduction_20261229/macos-data.json)

### Zen 5 / GCC 15.2.0

| Configuration | All exact | Bulk exact | >1 KiB exact | Short mix | Web mix |
| ------------- | --------: | ---------: | -----------: | --------: | ------: |
| `tembo_3_4`   |    -2.70% |     -3.23% |       -0.47% |    -0.18% |  -2.59% |
| `tembo_4_4`   |    -1.51% |     -2.84% |       -1.09% |    +3.31% |  -0.04% |
| `tembo_5_4`   |    -9.52% |     -6.25% |       -2.33% |   -12.06% |  -5.00% |
| `tembo_6_4`   |    -1.00% |     -6.20% |       -2.53% |    +2.32% |  -0.26% |
| `tembo_7_4`   |    -2.99% |     -7.44% |       -3.11% |    +0.24% |  -1.58% |
| `tembo_8_4`   |    -5.21% |     -7.83% |       -4.15% |    -3.51% |  -1.47% |
| `tembo_8_8`   |    -2.07% |     -7.34% |       -2.99% |    +0.93% |  -0.01% |
| `tembo_12_4`  |    -1.04% |     -7.07% |       -2.35% |    +6.44% |  +0.34% |
| `tembo_12_8`  |    -6.68% |     -7.05% |       -1.99% |    -6.64% |  -3.72% |
| `tembo_16_4`  |    -0.68% |     -4.87% |       -1.94% |    +0.80% |  -0.92% |
| `tembo_16_8`  |    -1.22% |     -5.47% |       -2.28% |    +2.68% |  -0.31% |

![Paired CPU ratios](tembo_reduction_20261229/linux-gcc-relative.svg)

![Absolute CPU time](tembo_reduction_20261229/linux-gcc-cpu.svg)

![Short throughput](tembo_reduction_20261229/linux-gcc-short.svg)

![Web throughput](tembo_reduction_20261229/linux-gcc-web.svg)

[All cases as CSV](tembo_reduction_20261229/linux-gcc.csv) · [Profile JSON](tembo_reduction_20261229/linux-gcc-data.json)

### Zen 5 / Clang 23.1.7

| Configuration | All exact | Bulk exact | >1 KiB exact | Short mix | Web mix |
| ------------- | --------: | ---------: | -----------: | --------: | ------: |
| `tembo_3_4`   |    -2.48% |     -3.73% |       -0.58% |    +5.03% |  -0.49% |
| `tembo_4_4`   |    -3.79% |     -3.35% |       -1.05% |    -0.40% |  -1.56% |
| `tembo_5_4`   |    -1.99% |     -6.37% |       -2.58% |    -6.94% |  -3.44% |
| `tembo_6_4`   |    -4.18% |     -7.00% |       -3.35% |    -0.51% |  -2.22% |
| `tembo_7_4`   |    -5.56% |     -8.03% |       -4.15% |    +0.50% |  -0.88% |
| `tembo_8_4`   |    +1.68% |     -8.00% |       -4.15% |   +11.84% |  +3.97% |
| `tembo_8_8`   |    -5.17% |     -9.53% |       -4.83% |    +0.94% |  -1.99% |
| `tembo_12_4`  |    +6.61% |     -7.53% |       -4.04% |   +10.57% |  +4.38% |
| `tembo_12_8`  |    -9.66% |     -8.67% |       -4.83% |    -5.43% |  -2.11% |
| `tembo_16_4`  |    +1.11% |     -7.48% |       -3.88% |    +6.89% |  +1.89% |
| `tembo_16_8`  |    -4.08% |     -7.95% |       -5.00% |    +4.32% |  +0.52% |

![Paired CPU ratios](tembo_reduction_20261229/linux-clang-relative.svg)

![Absolute CPU time](tembo_reduction_20261229/linux-clang-cpu.svg)

![Short throughput](tembo_reduction_20261229/linux-clang-short.svg)

![Web throughput](tembo_reduction_20261229/linux-clang-web.svg)

[All cases as CSV](tembo_reduction_20261229/linux-clang.csv) · [Profile JSON](tembo_reduction_20261229/linux-clang-data.json)

Open an SVG directly in a browser to focus another line through its legend.
The ratio charts compare each XOR configuration with its own multiply control. The absolute charts
include both reductions, Fambo, and rapidhash from the same executable and timing campaign.

## Reproduction and provenance

- [Capture program](tembo_reduction_20261229/capture.py).
- [Report generator](tembo_reduction_20261229/generate.py).
- [Quality runner](tembo_reduction_20261229/quality.py).
- [Quality provenance](tembo_reduction_20261229/quality/provenance.json).

Raw rounds are retained in `{platform}-0..2.json.xz`, with command lines, toolchain context,
executable hashes, and source hashes. `{platform}-sources.json.xz` retains the measured sources.
The quality runner reuses built SMHasher3 libraries at the recorded revision, compiles the actual
mbo plugin against the measured headers, pins LE/BE verification, and retains every test log.

- M5 Pro / Clang 23.1.5: `82c41fbc1000790046c05b8e8f0e076439091c23`, measured `2026-12-29T23:06:48.959558+00:00`.
- Zen 5 / GCC 15.2.0: `82c41fbc1000790046c05b8e8f0e076439091c23`, measured `2026-12-29T23:32:15.131039+00:00`.
- Zen 5 / Clang 23.1.7: `82c41fbc1000790046c05b8e8f0e076439091c23`, measured `2026-12-29T23:38:26.616296+00:00`.

```sh
python3 mbo/hash/measurements/tembo_reduction_20261229/capture.py \
  --binary BINARY --output PREFIX --source CHECKOUT
python3 mbo/hash/measurements/tembo_reduction_20261229/generate.py
```
