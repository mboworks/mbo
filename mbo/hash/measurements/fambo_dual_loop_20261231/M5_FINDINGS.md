# Apple M5 confirmation results

[Interactive study](visualizer.html) · [Complete measurements](README.md) · [Protocol](EXPERIMENT.md)

- Physical M5 Pro, Clang 23.1.5, `-mcpu=apple-m5`; independent `-O2` and `-O3` confirmations plus an independent `-O2` repeat.
- Each capture reuses its exact dense executable and selects the same eighteen entries. Samples use a 5 ms minimum and eleven interleaved repetitions. The tables use mean best 7/11.
- Overall gives the fixed 72 core Exact coordinates, Short and Web equal weight. Range columns include every measured coordinate in that range. Negative percentages use less CPU.
- These are M5 results. The complete study also includes the separate Linux target matrix and longer Zen5 confirmations.

## Fixed identity controls

Original Next7 uses less overall and bulk CPU than forced-inline rapid in these three captures. This does not establish a win at every individual length. Original Next6 retains a bulk CPU deficit of approximately 8.2% against the same reference.

| Capture                        |  Implementation | Overall vs rapid | 512 B–4 KiB vs rapid | 8 KiB–1 MiB vs rapid |
| ------------------------------ | --------------: | ---------------: | -------------------: | -------------------: |
| confirmation-macos-apple-m5-o2 |  `fambo_inline` |           +5.22% |              +26.18% |              +50.60% |
| confirmation-macos-apple-m5-o2 |   `fambo_next6` |           -1.09% |               +1.48% |               +8.19% |
| confirmation-macos-apple-m5-o2 |   `fambo_next7` |           -1.70% |               -1.82% |               -1.47% |
| confirmation-macos-apple-m5-o2 | `tembo5_inline` |           +3.89% |              +12.71% |              +25.52% |
| confirmation-macos-apple-m5-o3 |  `fambo_inline` |           +5.35% |              +26.39% |              +50.71% |
| confirmation-macos-apple-m5-o3 |   `fambo_next6` |           -0.87% |               +1.23% |               +8.20% |
| confirmation-macos-apple-m5-o3 |   `fambo_next7` |           -1.26% |               -0.88% |               -1.40% |
| confirmation-macos-apple-m5-o3 | `tembo5_inline` |           +3.85% |              +12.98% |              +25.53% |
| repeat-macos-apple-m5-o2       |  `fambo_inline` |           +5.25% |              +26.54% |              +50.61% |
| repeat-macos-apple-m5-o2       |   `fambo_next6` |           -1.18% |               +1.18% |               +8.16% |
| repeat-macos-apple-m5-o2       |   `fambo_next7` |           -1.35% |               -1.26% |               -1.45% |
| repeat-macos-apple-m5-o2       | `tembo5_inline` |           +4.04% |              +14.49% |              +25.64% |

## Implementation changes

None of the selected alternatives lowers the three-capture geometric mean overall CPU against its own original identity. Deferred folding improves large buffers for both identities. A lower bulk CPU value does not establish a general replacement.

The table includes every selected implementation alternative. Its mean columns give the three captures equal weight through the geometric mean of matched ratios. The last column is the observed capture range, not a confidence interval.

| Implementation       |     Reference | Overall vs reference | 512 B–4 KiB vs reference | 8 KiB–1 MiB vs reference | Overall capture range |
| -------------------- | ------------: | -------------------: | -----------------------: | -----------------------: | --------------------: |
| `f6_bias_u4`         | `fambo_next6` |               +0.46% |                   -0.39% |                   -0.01% |      +0.24% .. +0.57% |
| `f6_loop_u3`         | `fambo_next6` |               +0.02% |                   +0.18% |                   +0.20% |      -0.10% .. +0.16% |
| `f6_split_c6`        | `fambo_next6` |               +0.54% |                   -0.32% |                   -2.39% |      +0.15% .. +0.82% |
| `f6_split_e3`        | `fambo_next6` |               +0.39% |                   +0.18% |                   -1.14% |      +0.18% .. +0.76% |
| `f6_split_e6`        | `fambo_next6` |               +0.29% |                   -0.17% |                   -2.98% |      -0.00% .. +0.49% |
| `f6_split_e6_borrow` | `fambo_next6` |               +2.70% |                   +2.53% |                   -3.02% |      +2.61% .. +2.85% |
| `f7_bias_u3`         | `fambo_next7` |               +0.24% |                   +0.76% |                   +0.56% |      +0.00% .. +0.38% |
| `f7_borrow_u4`       | `fambo_next7` |               +3.06% |                   +6.21% |                   +0.10% |      +2.79% .. +3.26% |
| `f7_loop_u3`         | `fambo_next7` |               +0.07% |                   +0.77% |                   +0.48% |      -0.01% .. +0.17% |
| `f7_split_c7`        | `fambo_next7` |               +0.37% |                   +0.38% |                   -1.57% |      +0.24% .. +0.53% |
| `f7_split_e7`        | `fambo_next7` |               +3.13% |                   -0.58% |                   -2.00% |      +2.65% .. +3.67% |
| `f7_split_e7_borrow` | `fambo_next7` |               +4.65% |                   +2.10% |                   -2.17% |      +4.42% .. +4.96% |

Every implementation retains its fixed identity's output values. The complete CSVs and viewer retain all five selectable mean policies, all 459 exact coordinates and the unchanged Short/Web distributions.
