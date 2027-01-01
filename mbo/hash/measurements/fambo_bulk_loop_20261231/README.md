# FamboNext6 bulk-loop experiments

Chart and CSV links open the corresponding viewer selection. Use its SVG/CSV export controls. Raw repetitions, assembly and runner logs remain local research evidence.

[Interactive comparison](visualizer.html) · [Findings](CONCLUSIONS.md) · [Full CPU-target registry](../hash_targets_20261231/README.md) · [Measured loop instructions](CODEGEN.md)

## Implementations

- Length, pointer and biased/borrow-counter controls use two, three or four windows per iteration. The original four-window Next6, one-window Next6, Next7 and both rapid entry points remain matched controls.
- Deferred folds carry the low and high product halves separately in selected lanes. The next right operand is `(word ^ lower) ^ upper`. The remaining lanes retain immediate folding. The final state is folded before the original cleanup and tail.
- Ordered-EOR controls use one AArch64 EOR instruction to preserve the requested association. Constant evaluation and other architectures use the equivalent C++ expression.
- Prepared-operand controls carry the two inputs of the next multiplication, using bounded lookahead loads. Every prepared window is consumed before the original cleanup and tail. They retain six lanes and the existing constants, initialization, reduction and finalization.

Sources: [bulk_loop.h](../../experimental/fambo_bulk_loop_20261231/bulk_loop.h), [split_fold.h](../../experimental/fambo_bulk_loop_20261231/split_fold.h), [prepared_loop.h](../../experimental/fambo_bulk_loop_20261231/prepared_loop.h). All experimental entries preserve Next6 outputs; they are implementation alternatives under one value identity.

## Viewer controls

- Machine and compiler selects the physical M5 Pro and Clang 23.1.5. CPU target independently selects Apple M1 or Apple M5 where measured; both run on the M5 Pro.
- Measurement set selects loop controls, deferred folds, prepared operands, dense confirmation or reversed registration. Entries and controls always come from the same capture. Unavailable CPU targets are omitted for that set.
- The default is dense confirmation with relative CPU against Next6 (100%). Both pure C++ `f6_split_c6` and ordered-XOR `f6_split_e6` are selected. Other experiment sets retain slower rejected alternatives for inspection.
- All hash algorithms opens the full twenty-configuration registry with the matching target, optimization and averaging choice. The local link uses the adjacent offline registry; the published link uses the live registry. Experimental timings are not pooled into registry captures.

## CPU comparisons

Negative uses less CPU than the named reference. Overall gives Exact (the 72 core lengths), Short and Web equal weight. The two exact-length columns include every measured point in 512 B–4 KiB and 8 KiB–1 MiB. Every ratio compares entries measured together in the same executable. Tables use mean best 7/11; the viewer retains every averaging choice and every measured size.

| Profile                        |       Implementation | Overall vs Next6 | 512 B–4 KiB vs Next6 | 8 KiB–1 MiB vs Next6 | 512 B–4 KiB vs rapid | 8 KiB–1 MiB vs rapid |
| ------------------------------ | -------------------: | ---------------: | -------------------: | -------------------: | -------------------: | -------------------: |
| screen-macos-apple-m1-o2       |         `f6_bias_u2` |           +3.18% |               +1.79% |               +0.99% |               +2.66% |               +9.40% |
| screen-macos-apple-m1-o2       |         `f6_bias_u3` |           +0.46% |               +0.97% |               +0.41% |               +1.83% |               +8.77% |
| screen-macos-apple-m1-o2       |         `f6_bias_u4` |           +0.23% |               +0.46% |               -0.00% |               +1.32% |               +8.33% |
| screen-macos-apple-m1-o2       |       `f6_borrow_u2` |           +3.19% |               +3.65% |               +0.93% |               +4.54% |               +9.34% |
| screen-macos-apple-m1-o2       |       `f6_borrow_u3` |           +3.12% |               +3.07% |               +0.24% |               +3.95% |               +8.58% |
| screen-macos-apple-m1-o2       |       `f6_borrow_u4` |           +3.05% |               +4.98% |               +0.12% |               +5.88% |               +8.46% |
| screen-macos-apple-m1-o2       |         `f6_loop_u2` |           +2.33% |               +1.36% |               +0.81% |               +2.22% |               +9.20% |
| screen-macos-apple-m1-o2       |         `f6_loop_u3` |           +0.09% |               +0.89% |               +0.35% |               +1.76% |               +8.71% |
| screen-macos-apple-m1-o2       |         `f6_loop_u4` |           +0.71% |               +0.37% |               +0.03% |               +1.23% |               +8.35% |
| screen-macos-apple-m1-o2       |          `f6_ptr_u2` |           +0.56% |               +1.89% |               +0.99% |               +2.76% |               +9.40% |
| screen-macos-apple-m1-o2       |          `f6_ptr_u3` |           +0.16% |               +1.55% |               +0.41% |               +2.42% |               +8.77% |
| screen-macos-apple-m1-o2       |          `f6_ptr_u4` |           +0.75% |               +1.13% |               +0.12% |               +1.99% |               +8.46% |
| screen-macos-apple-m1-o2       |          `fambo6_u1` |           +2.26% |               +3.37% |               +2.70% |               +4.26% |              +11.26% |
| screen-macos-apple-m1-o2       |        `fambo_next6` |           +0.00% |               +0.00% |               +0.00% |               +0.86% |               +8.33% |
| screen-macos-apple-m1-o2       |        `fambo_next7` |           -0.08% |               -2.36% |               -8.95% |               -1.53% |               -1.37% |
| screen-macos-apple-m1-o2       |       `rapid_inline` |           +1.45% |               -0.85% |               -7.69% |               +0.00% |               +0.00% |
| screen-macos-apple-m1-o2       |          `rapidhash` |          +41.44% |               +3.70% |               -7.51% |               +4.59% |               +0.19% |
| screen-macos-apple-m1-o3       |         `f6_bias_u2` |           +2.64% |               +1.61% |               +1.08% |               +2.67% |               +9.37% |
| screen-macos-apple-m1-o3       |         `f6_bias_u3` |           +0.39% |               +0.21% |               +0.43% |               +1.26% |               +8.67% |
| screen-macos-apple-m1-o3       |         `f6_bias_u4` |           +0.38% |               +0.16% |               +0.06% |               +1.21% |               +8.28% |
| screen-macos-apple-m1-o3       |       `f6_borrow_u2` |           +3.28% |               +3.55% |               +1.03% |               +4.63% |               +9.32% |
| screen-macos-apple-m1-o3       |       `f6_borrow_u3` |           +3.56% |               +3.92% |               +0.44% |               +5.01% |               +8.69% |
| screen-macos-apple-m1-o3       |       `f6_borrow_u4` |           +2.75% |               +4.40% |               +0.10% |               +5.49% |               +8.32% |
| screen-macos-apple-m1-o3       |         `f6_loop_u2` |           +1.92% |               +1.42% |               +0.80% |               +2.48% |               +9.07% |
| screen-macos-apple-m1-o3       |         `f6_loop_u3` |           +0.52% |               +0.35% |               +0.35% |               +1.40% |               +8.59% |
| screen-macos-apple-m1-o3       |         `f6_loop_u4` |           -0.00% |               -0.12% |               +0.04% |               +0.93% |               +8.25% |
| screen-macos-apple-m1-o3       |          `f6_ptr_u2` |           +0.34% |               +1.66% |               +1.08% |               +2.73% |               +9.38% |
| screen-macos-apple-m1-o3       |          `f6_ptr_u3` |           +0.36% |               +0.82% |               +0.38% |               +1.87% |               +8.61% |
| screen-macos-apple-m1-o3       |          `f6_ptr_u4` |           +1.06% |               +0.37% |               +0.09% |               +1.42% |               +8.30% |
| screen-macos-apple-m1-o3       |          `fambo6_u1` |           +2.58% |               +3.49% |               +2.62% |               +4.57% |              +11.04% |
| screen-macos-apple-m1-o3       |        `fambo_next6` |           +0.00% |               +0.00% |               +0.00% |               +1.04% |               +8.21% |
| screen-macos-apple-m1-o3       |        `fambo_next7` |           +0.46% |               -2.81% |               -9.05% |               -1.80% |               -1.59% |
| screen-macos-apple-m1-o3       |       `rapid_inline` |           +1.26% |               -1.03% |               -7.59% |               +0.00% |               +0.00% |
| screen-macos-apple-m1-o3       |          `rapidhash` |          +37.79% |               +3.37% |               -7.50% |               +4.45% |               +0.09% |
| screen-macos-apple-m5-o2       |         `f6_bias_u2` |           +6.01% |               +1.32% |               +1.14% |               +2.91% |               +9.54% |
| screen-macos-apple-m5-o2       |         `f6_bias_u3` |           +0.57% |               +0.55% |               +0.51% |               +2.12% |               +8.85% |
| screen-macos-apple-m5-o2       |         `f6_bias_u4` |           +0.21% |               +0.74% |               +0.16% |               +2.32% |               +8.47% |
| screen-macos-apple-m5-o2       |       `f6_borrow_u2` |           +3.06% |               +3.61% |               +1.10% |               +5.23% |               +9.49% |
| screen-macos-apple-m5-o2       |       `f6_borrow_u3` |           +3.04% |               +3.13% |               +0.37% |               +4.75% |               +8.69% |
| screen-macos-apple-m5-o2       |       `f6_borrow_u4` |           +3.11% |               +4.86% |               +0.13% |               +6.50% |               +8.44% |
| screen-macos-apple-m5-o2       |         `f6_loop_u2` |           +2.39% |               +1.12% |               +0.95% |               +2.71% |               +9.33% |
| screen-macos-apple-m5-o2       |         `f6_loop_u3` |           +0.12% |               +1.00% |               +0.54% |               +2.59% |               +8.88% |
| screen-macos-apple-m5-o2       |         `f6_loop_u4` |           +0.10% |               +0.01% |               +0.06% |               +1.58% |               +8.36% |
| screen-macos-apple-m5-o2       |          `f6_ptr_u2` |           +0.29% |               +1.42% |               +0.96% |               +3.01% |               +9.34% |
| screen-macos-apple-m5-o2       |          `f6_ptr_u3` |           +0.64% |               +0.44% |               +0.49% |               +2.02% |               +8.83% |
| screen-macos-apple-m5-o2       |          `f6_ptr_u4` |           +0.77% |               +0.44% |               -0.02% |               +2.01% |               +8.27% |
| screen-macos-apple-m5-o2       |          `fambo6_u1` |           +2.26% |               +3.25% |               +3.08% |               +4.87% |              +11.63% |
| screen-macos-apple-m5-o2       |        `fambo_next6` |           +0.00% |               +0.00% |               +0.00% |               +1.57% |               +8.30% |
| screen-macos-apple-m5-o2       |        `fambo_next7` |           -0.24% |               -3.13% |               -8.94% |               -1.61% |               -1.38% |
| screen-macos-apple-m5-o2       |       `rapid_inline` |           +1.33% |               -1.54% |               -7.66% |               +0.00% |               +0.00% |
| screen-macos-apple-m5-o2       |          `rapidhash` |          +35.57% |               +3.48% |               -7.44% |               +5.10% |               +0.24% |
| screen-macos-apple-m5-o3       |         `f6_bias_u2` |           +2.77% |               +1.59% |               +1.23% |               +2.60% |               +9.53% |
| screen-macos-apple-m5-o3       |         `f6_bias_u3` |           +0.32% |               +0.37% |               +0.45% |               +1.37% |               +8.68% |
| screen-macos-apple-m5-o3       |         `f6_bias_u4` |           +0.22% |               -0.32% |               +0.04% |               +0.68% |               +8.24% |
| screen-macos-apple-m5-o3       |       `f6_borrow_u2` |           +3.19% |               +3.26% |               +1.08% |               +4.29% |               +9.36% |
| screen-macos-apple-m5-o3       |       `f6_borrow_u3` |           +3.23% |               +3.10% |               +0.39% |               +4.13% |               +8.62% |
| screen-macos-apple-m5-o3       |       `f6_borrow_u4` |           +2.68% |               +3.98% |               +0.20% |               +5.01% |               +8.41% |
| screen-macos-apple-m5-o3       |         `f6_loop_u2` |           +2.01% |               +1.45% |               +1.00% |               +2.46% |               +9.28% |
| screen-macos-apple-m5-o3       |         `f6_loop_u3` |           +0.60% |               +0.27% |               +0.40% |               +1.27% |               +8.63% |
| screen-macos-apple-m5-o3       |         `f6_loop_u4` |           -0.06% |               -0.29% |               +0.08% |               +0.70% |               +8.29% |
| screen-macos-apple-m5-o3       |          `f6_ptr_u2` |           +0.12% |               +1.50% |               +1.19% |               +2.51% |               +9.48% |
| screen-macos-apple-m5-o3       |          `f6_ptr_u3` |           +0.25% |               +0.23% |               +0.35% |               +1.24% |               +8.57% |
| screen-macos-apple-m5-o3       |          `f6_ptr_u4` |           +1.37% |               +0.00% |               -0.02% |               +1.00% |               +8.18% |
| screen-macos-apple-m5-o3       |          `fambo6_u1` |           +2.26% |               +3.07% |               +2.49% |               +4.10% |              +10.89% |
| screen-macos-apple-m5-o3       |        `fambo_next6` |           +0.00% |               +0.00% |               +0.00% |               +1.00% |               +8.20% |
| screen-macos-apple-m5-o3       |        `fambo_next7` |           +0.11% |               -3.07% |               -8.88% |               -2.10% |               -1.41% |
| screen-macos-apple-m5-o3       |       `rapid_inline` |           +1.26% |               -0.99% |               -7.58% |               +0.00% |               +0.00% |
| screen-macos-apple-m5-o3       |          `rapidhash` |          +39.45% |               +3.14% |               -7.44% |               +4.17% |               +0.15% |
| split-macos-apple-m5-o2        |        `f6_split_c1` |           +0.29% |               -0.07% |               -0.15% |               +1.42% |               +7.98% |
| split-macos-apple-m5-o2        |        `f6_split_c2` |           +0.09% |               +0.22% |               -0.21% |               +1.72% |               +7.90% |
| split-macos-apple-m5-o2        |        `f6_split_c3` |           +0.20% |               -0.27% |               -0.78% |               +1.21% |               +7.29% |
| split-macos-apple-m5-o2        |        `f6_split_c6` |           +0.17% |               -0.17% |               -2.24% |               +1.31% |               +5.71% |
| split-macos-apple-m5-o2        |        `f6_split_e1` |           -0.11% |               -0.45% |               -0.15% |               +1.03% |               +7.97% |
| split-macos-apple-m5-o2        |        `f6_split_e2` |           +0.18% |               -0.01% |               -0.42% |               +1.47% |               +7.68% |
| split-macos-apple-m5-o2        |        `f6_split_e3` |           -0.01% |               +0.18% |               -1.04% |               +1.67% |               +7.01% |
| split-macos-apple-m5-o2        |        `f6_split_e6` |           +0.21% |               +0.10% |               -2.72% |               +1.59% |               +5.19% |
| split-macos-apple-m5-o2        | `f6_split_e6_borrow` |           +2.93% |               +2.66% |               -2.83% |               +4.18% |               +5.07% |
| split-macos-apple-m5-o2        |        `fambo_next6` |           +0.00% |               +0.00% |               +0.00% |               +1.49% |               +8.13% |
| split-macos-apple-m5-o2        |        `fambo_next7` |           -0.51% |               -3.22% |               -8.93% |               -1.78% |               -1.52% |
| split-macos-apple-m5-o2        |       `rapid_inline` |           +0.66% |               -1.47% |               -7.52% |               +0.00% |               +0.00% |
| split-macos-apple-m5-o2        |          `rapidhash` |          +36.35% |               +3.15% |               -7.45% |               +4.69% |               +0.08% |
| split-macos-apple-m5-o3        |        `f6_split_c1` |           +0.01% |               -0.27% |               -0.12% |               +1.15% |               +8.02% |
| split-macos-apple-m5-o3        |        `f6_split_c2` |           +0.03% |               -0.14% |               -0.31% |               +1.28% |               +7.81% |
| split-macos-apple-m5-o3        |        `f6_split_c3` |           +0.13% |               +0.03% |               -0.74% |               +1.45% |               +7.35% |
| split-macos-apple-m5-o3        |        `f6_split_c6` |           +0.85% |               -0.28% |               -2.41% |               +1.14% |               +5.54% |
| split-macos-apple-m5-o3        |        `f6_split_e1` |           +0.07% |               -0.24% |               -0.16% |               +1.18% |               +7.98% |
| split-macos-apple-m5-o3        |        `f6_split_e2` |           +0.12% |               +0.18% |               -0.33% |               +1.61% |               +7.79% |
| split-macos-apple-m5-o3        |        `f6_split_e3` |           +0.34% |               +0.56% |               -1.08% |               +1.99% |               +6.97% |
| split-macos-apple-m5-o3        |        `f6_split_e6` |           +0.58% |               -0.01% |               -2.75% |               +1.41% |               +5.17% |
| split-macos-apple-m5-o3        | `f6_split_e6_borrow` |           +2.75% |               +2.70% |               -2.80% |               +4.16% |               +5.12% |
| split-macos-apple-m5-o3        |        `fambo_next6` |           +0.00% |               +0.00% |               +0.00% |               +1.42% |               +8.15% |
| split-macos-apple-m5-o3        |        `fambo_next7` |           -0.45% |               -3.20% |               -8.94% |               -1.82% |               -1.52% |
| split-macos-apple-m5-o3        |       `rapid_inline` |           +0.61% |               -1.40% |               -7.53% |               +0.00% |               +0.00% |
| split-macos-apple-m5-o3        |          `rapidhash` |          +36.47% |               +3.02% |               -7.31% |               +4.48% |               +0.24% |
| prepared-macos-apple-m5-o2     |        `f6_ready_c2` |           +5.36% |              +18.93% |               +4.81% |              +20.76% |              +13.30% |
| prepared-macos-apple-m5-o2     |        `f6_ready_c3` |           +6.15% |              +17.11% |               +3.13% |              +18.91% |              +11.49% |
| prepared-macos-apple-m5-o2     |        `f6_ready_c4` |           +7.40% |              +16.74% |              +13.24% |              +18.54% |              +22.42% |
| prepared-macos-apple-m5-o2     |        `f6_ready_c8` |           +4.02% |               +6.67% |               +3.15% |               +8.31% |              +11.51% |
| prepared-macos-apple-m5-o2     |        `f6_ready_e2` |           +7.64% |              +33.19% |              +47.24% |              +35.23% |              +59.17% |
| prepared-macos-apple-m5-o2     |        `f6_ready_e3` |           +9.20% |              +32.55% |              +57.98% |              +34.59% |              +70.78% |
| prepared-macos-apple-m5-o2     |        `f6_ready_e4` |           +7.58% |              +12.38% |               +2.13% |              +14.11% |              +10.41% |
| prepared-macos-apple-m5-o2     | `f6_ready_e4_borrow` |           +6.84% |              +13.28% |              +13.91% |              +15.02% |              +23.14% |
| prepared-macos-apple-m5-o2     |        `f6_ready_e8` |           +3.71% |               +3.86% |               +0.61% |               +5.46% |               +8.76% |
| prepared-macos-apple-m5-o2     |        `fambo_next6` |           +0.00% |               +0.00% |               +0.00% |               +1.54% |               +8.10% |
| prepared-macos-apple-m5-o2     |        `fambo_next7` |           -0.33% |               -3.12% |               -8.91% |               -1.63% |               -1.53% |
| prepared-macos-apple-m5-o2     |       `rapid_inline` |           +0.52% |               -1.51% |               -7.50% |               +0.00% |               +0.00% |
| prepared-macos-apple-m5-o2     |          `rapidhash` |          +36.69% |               +3.50% |               -7.47% |               +5.09% |               +0.03% |
| prepared-macos-apple-m5-o3     |        `f6_ready_c2` |           +4.77% |              +18.75% |               +4.76% |              +20.44% |              +13.23% |
| prepared-macos-apple-m5-o3     |        `f6_ready_c3` |           +5.58% |              +16.64% |               +3.05% |              +18.30% |              +11.39% |
| prepared-macos-apple-m5-o3     |        `f6_ready_c4` |           +7.00% |              +16.12% |              +13.54% |              +17.77% |              +22.72% |
| prepared-macos-apple-m5-o3     |        `f6_ready_c8` |           +3.87% |               +6.58% |               +3.00% |               +8.09% |              +11.33% |
| prepared-macos-apple-m5-o3     |        `f6_ready_e2` |           +7.14% |              +32.90% |              +47.30% |              +34.79% |              +59.22% |
| prepared-macos-apple-m5-o3     |        `f6_ready_e3` |           +8.71% |              +31.90% |              +57.99% |              +33.77% |              +70.76% |
| prepared-macos-apple-m5-o3     |        `f6_ready_e4` |           +6.74% |              +12.28% |               +2.17% |              +13.88% |              +10.43% |
| prepared-macos-apple-m5-o3     | `f6_ready_e4_borrow` |           +6.51% |              +13.99% |              +13.96% |              +15.61% |              +23.18% |
| prepared-macos-apple-m5-o3     |        `f6_ready_e8` |           +3.47% |               +3.56% |               +0.63% |               +5.03% |               +8.77% |
| prepared-macos-apple-m5-o3     |        `fambo_next6` |           +0.00% |               +0.00% |               +0.00% |               +1.42% |               +8.09% |
| prepared-macos-apple-m5-o3     |        `fambo_next7` |           -0.53% |               -3.15% |               -8.94% |               -1.77% |               -1.57% |
| prepared-macos-apple-m5-o3     |       `rapid_inline` |           +0.53% |               -1.40% |               -7.48% |               +0.00% |               +0.00% |
| prepared-macos-apple-m5-o3     |          `rapidhash` |          +37.21% |               +3.13% |               -7.37% |               +4.60% |               +0.12% |
| confirmation-macos-apple-m1-o2 |       `f6_borrow_u4` |           +3.19% |               +3.95% |               +0.09% |               +6.21% |               +8.46% |
| confirmation-macos-apple-m1-o2 |        `f6_split_c6` |           +0.18% |               -0.56% |               -2.37% |               +1.60% |               +5.80% |
| confirmation-macos-apple-m1-o2 |        `f6_split_e6` |           +0.47% |               -0.04% |               -3.02% |               +2.14% |               +5.10% |
| confirmation-macos-apple-m1-o2 |        `fambo_next6` |           +0.00% |               +0.00% |               +0.00% |               +2.18% |               +8.37% |
| confirmation-macos-apple-m1-o2 |        `fambo_next7` |           -0.37% |               -3.25% |               -9.03% |               -1.14% |               -1.42% |
| confirmation-macos-apple-m1-o2 |       `rapid_inline` |           +2.27% |               -2.13% |               -7.72% |               +0.00% |               +0.00% |
| confirmation-macos-apple-m1-o3 |       `f6_borrow_u4` |           +3.09% |               +3.89% |               +0.23% |               +5.78% |               +8.52% |
| confirmation-macos-apple-m1-o3 |        `f6_split_c6` |           +0.40% |               -0.22% |               -2.19% |               +1.60% |               +5.91% |
| confirmation-macos-apple-m1-o3 |        `f6_split_e6` |           +0.19% |               -0.06% |               -2.75% |               +1.76% |               +5.29% |
| confirmation-macos-apple-m1-o3 |        `fambo_next6` |           +0.00% |               +0.00% |               +0.00% |               +1.82% |               +8.28% |
| confirmation-macos-apple-m1-o3 |        `fambo_next7` |           -0.23% |               -3.18% |               -8.92% |               -1.41% |               -1.38% |
| confirmation-macos-apple-m1-o3 |       `rapid_inline` |           +1.27% |               -1.79% |               -7.64% |               +0.00% |               +0.00% |
| confirmation-macos-apple-m5-o2 |       `f6_borrow_u4` |           +2.83% |               +3.91% |               +0.12% |               +5.36% |               +8.39% |
| confirmation-macos-apple-m5-o2 |        `f6_split_c6` |           +0.15% |               -0.40% |               -2.28% |               +0.99% |               +5.79% |
| confirmation-macos-apple-m5-o2 |        `f6_split_e6` |           +0.54% |               +0.01% |               -2.86% |               +1.41% |               +5.16% |
| confirmation-macos-apple-m5-o2 |        `fambo_next6` |           +0.00% |               +0.00% |               +0.00% |               +1.40% |               +8.26% |
| confirmation-macos-apple-m5-o2 |        `fambo_next7` |           -0.68% |               -3.46% |               -9.03% |               -2.11% |               -1.52% |
| confirmation-macos-apple-m5-o2 |       `rapid_inline` |           +1.18% |               -1.38% |               -7.63% |               +0.00% |               +0.00% |
| confirmation-macos-apple-m5-o3 |       `f6_borrow_u4` |           +2.89% |               +3.82% |               +0.12% |               +5.20% |               +8.37% |
| confirmation-macos-apple-m5-o3 |        `f6_split_c6` |           +0.54% |               +0.02% |               -2.29% |               +1.34% |               +5.77% |
| confirmation-macos-apple-m5-o3 |        `f6_split_e6` |           +0.76% |               -0.09% |               -3.02% |               +1.24% |               +4.98% |
| confirmation-macos-apple-m5-o3 |        `fambo_next6` |           +0.00% |               +0.00% |               +0.00% |               +1.32% |               +8.24% |
| confirmation-macos-apple-m5-o3 |        `fambo_next7` |           -0.35% |               -3.22% |               -8.95% |               -1.93% |               -1.44% |
| confirmation-macos-apple-m5-o3 |       `rapid_inline` |           +1.47% |               -1.31% |               -7.62% |               +0.00% |               +0.00% |
| reverse-macos-apple-m5-o2      |       `f6_borrow_u4` |           +3.52% |               +3.66% |               +0.04% |               +5.51% |               +8.21% |
| reverse-macos-apple-m5-o2      |        `f6_split_c6` |           +0.64% |               +0.12% |               -2.28% |               +1.90% |               +5.69% |
| reverse-macos-apple-m5-o2      |        `f6_split_e6` |           +0.34% |               +0.01% |               -2.83% |               +1.80% |               +5.10% |
| reverse-macos-apple-m5-o2      |        `fambo_next6` |           +0.00% |               +0.00% |               +0.00% |               +1.78% |               +8.16% |
| reverse-macos-apple-m5-o2      |        `fambo_next7` |           -0.42% |               -3.34% |               -9.03% |               -1.61% |               -1.61% |
| reverse-macos-apple-m5-o2      |       `rapid_inline` |           +0.85% |               -1.75% |               -7.55% |               +0.00% |               +0.00% |
| reverse-macos-apple-m5-o3      |       `f6_borrow_u4` |           +3.18% |               +3.47% |               -0.12% |               +5.31% |               +8.21% |
| reverse-macos-apple-m5-o3      |        `f6_split_c6` |           +0.59% |               -0.14% |               -2.40% |               +1.64% |               +5.75% |
| reverse-macos-apple-m5-o3      |        `f6_split_e6` |           +0.74% |               -0.27% |               -2.96% |               +1.51% |               +5.14% |
| reverse-macos-apple-m5-o3      |        `fambo_next6` |           +0.00% |               +0.00% |               +0.00% |               +1.79% |               +8.34% |
| reverse-macos-apple-m5-o3      |        `fambo_next7` |           -0.36% |               -3.22% |               -9.06% |               -1.49% |               -1.47% |
| reverse-macos-apple-m5-o3      |       `rapid_inline` |           +0.82% |               -1.76% |               -7.70% |               +0.00% |               +0.00% |

## Correctness and protocol

- Offline probes compare each experimental implementation directly with Next6 over 787,008 inputs: three byte patterns, all lengths 0–4096, sixteen alignments and four seeds, plus large buffers through 1 MiB. Compile-time checks cover twenty representative tuples. The representative C++ tests run in the standalone workspace; the full campaign remains retained evidence.
- Hash values are unchanged, so quality metadata identifies the already qualified Next6 identity. No new-value experiment inherits a PASS result.
- Cached Clang 23.1.5, Google Benchmark 1.10.0, C++23, exceptions disabled, hash seed 5381. Every capture uses eleven randomized interleaved repetitions and 0.005 s minimum per repetition. CPU selects the lowest samples; throughput independently selects the highest. All raw samples remain archived.
- The physical host is M5 Pro, including builds targeted at Apple M1. Compiler targets do not represent measurements on physical M1 hardware. Builds, probes, assembly extraction and report generation finish outside timing intervals on that host.
- Source snapshots, commands, compiler/library/executable fingerprints, complete logs and assembly from the measured executables remain alongside the report. A single diagnostic annotation in the canonical loop header is covered by byte-identical executable rebuilds for all four measured screen configurations.
- Original arithmetic and memory accesses remain defined for every dispatch boundary. Lookahead requires a complete next window and consumes that window before the tail. The measurements do not change production hash defaults or values.
- Source instruction counts are static-region descriptions. Equal instruction totals can have different dependency chains; fewer instructions do not establish a faster implementation.

## Charts and complete CSVs

### M5 Pro / Clang 23.1.5 / apple-m1 / -O2 / Loop controls

[512 B–4 KiB relative CPU](visualizer.html#profile=screen-macos-apple-m1-o2&workload=exact&minimum=512&maximum=4096)

[Full-range relative CPU](visualizer.html#profile=screen-macos-apple-m1-o2&workload=exact) · [17–64-byte CPU](visualizer.html#profile=screen-macos-apple-m1-o2&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=screen-macos-apple-m1-o2&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=screen-macos-apple-m1-o2&workload=web)

[screen-macos-apple-m1-o2-exact-00](visualizer.html#profile=screen-macos-apple-m1-o2&workload=exact) · [screen-macos-apple-m1-o2-short-00](visualizer.html#profile=screen-macos-apple-m1-o2&workload=short) · [screen-macos-apple-m1-o2-web-00](visualizer.html#profile=screen-macos-apple-m1-o2&workload=web)

### M5 Pro / Clang 23.1.5 / apple-m1 / -O3 / Loop controls

[512 B–4 KiB relative CPU](visualizer.html#profile=screen-macos-apple-m1-o3&workload=exact&minimum=512&maximum=4096)

[Full-range relative CPU](visualizer.html#profile=screen-macos-apple-m1-o3&workload=exact) · [17–64-byte CPU](visualizer.html#profile=screen-macos-apple-m1-o3&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=screen-macos-apple-m1-o3&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=screen-macos-apple-m1-o3&workload=web)

[screen-macos-apple-m1-o3-exact-00](visualizer.html#profile=screen-macos-apple-m1-o3&workload=exact) · [screen-macos-apple-m1-o3-short-00](visualizer.html#profile=screen-macos-apple-m1-o3&workload=short) · [screen-macos-apple-m1-o3-web-00](visualizer.html#profile=screen-macos-apple-m1-o3&workload=web)

### M5 Pro / Clang 23.1.5 / apple-m5 / -O2 / Loop controls

[512 B–4 KiB relative CPU](visualizer.html#profile=screen-macos-apple-m5-o2&workload=exact&minimum=512&maximum=4096)

[Full-range relative CPU](visualizer.html#profile=screen-macos-apple-m5-o2&workload=exact) · [17–64-byte CPU](visualizer.html#profile=screen-macos-apple-m5-o2&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=screen-macos-apple-m5-o2&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=screen-macos-apple-m5-o2&workload=web)

[screen-macos-apple-m5-o2-exact-00](visualizer.html#profile=screen-macos-apple-m5-o2&workload=exact) · [screen-macos-apple-m5-o2-short-00](visualizer.html#profile=screen-macos-apple-m5-o2&workload=short) · [screen-macos-apple-m5-o2-web-00](visualizer.html#profile=screen-macos-apple-m5-o2&workload=web)

### M5 Pro / Clang 23.1.5 / apple-m5 / -O3 / Loop controls

[512 B–4 KiB relative CPU](visualizer.html#profile=screen-macos-apple-m5-o3&workload=exact&minimum=512&maximum=4096)

[Full-range relative CPU](visualizer.html#profile=screen-macos-apple-m5-o3&workload=exact) · [17–64-byte CPU](visualizer.html#profile=screen-macos-apple-m5-o3&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=screen-macos-apple-m5-o3&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=screen-macos-apple-m5-o3&workload=web)

[screen-macos-apple-m5-o3-exact-00](visualizer.html#profile=screen-macos-apple-m5-o3&workload=exact) · [screen-macos-apple-m5-o3-short-00](visualizer.html#profile=screen-macos-apple-m5-o3&workload=short) · [screen-macos-apple-m5-o3-web-00](visualizer.html#profile=screen-macos-apple-m5-o3&workload=web)

### M5 Pro / Clang 23.1.5 / apple-m5 / -O2 / Deferred folds

[512 B–4 KiB relative CPU](visualizer.html#profile=split-macos-apple-m5-o2&workload=exact&minimum=512&maximum=4096)

[Full-range relative CPU](visualizer.html#profile=split-macos-apple-m5-o2&workload=exact) · [17–64-byte CPU](visualizer.html#profile=split-macos-apple-m5-o2&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=split-macos-apple-m5-o2&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=split-macos-apple-m5-o2&workload=web)

[split-macos-apple-m5-o2-exact-00](visualizer.html#profile=split-macos-apple-m5-o2&workload=exact) · [split-macos-apple-m5-o2-short-00](visualizer.html#profile=split-macos-apple-m5-o2&workload=short) · [split-macos-apple-m5-o2-web-00](visualizer.html#profile=split-macos-apple-m5-o2&workload=web)

### M5 Pro / Clang 23.1.5 / apple-m5 / -O3 / Deferred folds

[512 B–4 KiB relative CPU](visualizer.html#profile=split-macos-apple-m5-o3&workload=exact&minimum=512&maximum=4096)

[Full-range relative CPU](visualizer.html#profile=split-macos-apple-m5-o3&workload=exact) · [17–64-byte CPU](visualizer.html#profile=split-macos-apple-m5-o3&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=split-macos-apple-m5-o3&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=split-macos-apple-m5-o3&workload=web)

[split-macos-apple-m5-o3-exact-00](visualizer.html#profile=split-macos-apple-m5-o3&workload=exact) · [split-macos-apple-m5-o3-short-00](visualizer.html#profile=split-macos-apple-m5-o3&workload=short) · [split-macos-apple-m5-o3-web-00](visualizer.html#profile=split-macos-apple-m5-o3&workload=web)

### M5 Pro / Clang 23.1.5 / apple-m5 / -O2 / Prepared operands

[512 B–4 KiB relative CPU](visualizer.html#profile=prepared-macos-apple-m5-o2&workload=exact&minimum=512&maximum=4096)

[Full-range relative CPU](visualizer.html#profile=prepared-macos-apple-m5-o2&workload=exact) · [17–64-byte CPU](visualizer.html#profile=prepared-macos-apple-m5-o2&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=prepared-macos-apple-m5-o2&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=prepared-macos-apple-m5-o2&workload=web)

[prepared-macos-apple-m5-o2-exact-00](visualizer.html#profile=prepared-macos-apple-m5-o2&workload=exact) · [prepared-macos-apple-m5-o2-short-00](visualizer.html#profile=prepared-macos-apple-m5-o2&workload=short) · [prepared-macos-apple-m5-o2-web-00](visualizer.html#profile=prepared-macos-apple-m5-o2&workload=web)

### M5 Pro / Clang 23.1.5 / apple-m5 / -O3 / Prepared operands

[512 B–4 KiB relative CPU](visualizer.html#profile=prepared-macos-apple-m5-o3&workload=exact&minimum=512&maximum=4096)

[Full-range relative CPU](visualizer.html#profile=prepared-macos-apple-m5-o3&workload=exact) · [17–64-byte CPU](visualizer.html#profile=prepared-macos-apple-m5-o3&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=prepared-macos-apple-m5-o3&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=prepared-macos-apple-m5-o3&workload=web)

[prepared-macos-apple-m5-o3-exact-00](visualizer.html#profile=prepared-macos-apple-m5-o3&workload=exact) · [prepared-macos-apple-m5-o3-short-00](visualizer.html#profile=prepared-macos-apple-m5-o3&workload=short) · [prepared-macos-apple-m5-o3-web-00](visualizer.html#profile=prepared-macos-apple-m5-o3&workload=web)

### M5 Pro / Clang 23.1.5 / apple-m1 / -O2 / Dense confirmation

[512 B–4 KiB relative CPU](visualizer.html#profile=confirmation-macos-apple-m1-o2&workload=exact&minimum=512&maximum=4096)

[Full-range relative CPU](visualizer.html#profile=confirmation-macos-apple-m1-o2&workload=exact) · [17–64-byte CPU](visualizer.html#profile=confirmation-macos-apple-m1-o2&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=confirmation-macos-apple-m1-o2&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=confirmation-macos-apple-m1-o2&workload=web)

[confirmation-macos-apple-m1-o2-exact-00](visualizer.html#profile=confirmation-macos-apple-m1-o2&workload=exact) · [confirmation-macos-apple-m1-o2-short-00](visualizer.html#profile=confirmation-macos-apple-m1-o2&workload=short) · [confirmation-macos-apple-m1-o2-web-00](visualizer.html#profile=confirmation-macos-apple-m1-o2&workload=web)

### M5 Pro / Clang 23.1.5 / apple-m1 / -O3 / Dense confirmation

[512 B–4 KiB relative CPU](visualizer.html#profile=confirmation-macos-apple-m1-o3&workload=exact&minimum=512&maximum=4096)

[Full-range relative CPU](visualizer.html#profile=confirmation-macos-apple-m1-o3&workload=exact) · [17–64-byte CPU](visualizer.html#profile=confirmation-macos-apple-m1-o3&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=confirmation-macos-apple-m1-o3&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=confirmation-macos-apple-m1-o3&workload=web)

[confirmation-macos-apple-m1-o3-exact-00](visualizer.html#profile=confirmation-macos-apple-m1-o3&workload=exact) · [confirmation-macos-apple-m1-o3-short-00](visualizer.html#profile=confirmation-macos-apple-m1-o3&workload=short) · [confirmation-macos-apple-m1-o3-web-00](visualizer.html#profile=confirmation-macos-apple-m1-o3&workload=web)

### M5 Pro / Clang 23.1.5 / apple-m5 / -O2 / Dense confirmation

[512 B–4 KiB relative CPU](visualizer.html#profile=confirmation-macos-apple-m5-o2&workload=exact&minimum=512&maximum=4096)

[Full-range relative CPU](visualizer.html#profile=confirmation-macos-apple-m5-o2&workload=exact) · [17–64-byte CPU](visualizer.html#profile=confirmation-macos-apple-m5-o2&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=confirmation-macos-apple-m5-o2&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=confirmation-macos-apple-m5-o2&workload=web)

[confirmation-macos-apple-m5-o2-exact-00](visualizer.html#profile=confirmation-macos-apple-m5-o2&workload=exact) · [confirmation-macos-apple-m5-o2-short-00](visualizer.html#profile=confirmation-macos-apple-m5-o2&workload=short) · [confirmation-macos-apple-m5-o2-web-00](visualizer.html#profile=confirmation-macos-apple-m5-o2&workload=web)

### M5 Pro / Clang 23.1.5 / apple-m5 / -O3 / Dense confirmation

[512 B–4 KiB relative CPU](visualizer.html#profile=confirmation-macos-apple-m5-o3&workload=exact&minimum=512&maximum=4096)

[Full-range relative CPU](visualizer.html#profile=confirmation-macos-apple-m5-o3&workload=exact) · [17–64-byte CPU](visualizer.html#profile=confirmation-macos-apple-m5-o3&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=confirmation-macos-apple-m5-o3&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=confirmation-macos-apple-m5-o3&workload=web)

[confirmation-macos-apple-m5-o3-exact-00](visualizer.html#profile=confirmation-macos-apple-m5-o3&workload=exact) · [confirmation-macos-apple-m5-o3-short-00](visualizer.html#profile=confirmation-macos-apple-m5-o3&workload=short) · [confirmation-macos-apple-m5-o3-web-00](visualizer.html#profile=confirmation-macos-apple-m5-o3&workload=web)

### M5 Pro / Clang 23.1.5 / apple-m5 / -O2 / Reversed registration

[512 B–4 KiB relative CPU](visualizer.html#profile=reverse-macos-apple-m5-o2&workload=exact&minimum=512&maximum=4096)

[Full-range relative CPU](visualizer.html#profile=reverse-macos-apple-m5-o2&workload=exact) · [17–64-byte CPU](visualizer.html#profile=reverse-macos-apple-m5-o2&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=reverse-macos-apple-m5-o2&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=reverse-macos-apple-m5-o2&workload=web)

[reverse-macos-apple-m5-o2-exact-00](visualizer.html#profile=reverse-macos-apple-m5-o2&workload=exact) · [reverse-macos-apple-m5-o2-short-00](visualizer.html#profile=reverse-macos-apple-m5-o2&workload=short) · [reverse-macos-apple-m5-o2-web-00](visualizer.html#profile=reverse-macos-apple-m5-o2&workload=web)

### M5 Pro / Clang 23.1.5 / apple-m5 / -O3 / Reversed registration

[512 B–4 KiB relative CPU](visualizer.html#profile=reverse-macos-apple-m5-o3&workload=exact&minimum=512&maximum=4096)

[Full-range relative CPU](visualizer.html#profile=reverse-macos-apple-m5-o3&workload=exact) · [17–64-byte CPU](visualizer.html#profile=reverse-macos-apple-m5-o3&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=reverse-macos-apple-m5-o3&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=reverse-macos-apple-m5-o3&workload=web)

[reverse-macos-apple-m5-o3-exact-00](visualizer.html#profile=reverse-macos-apple-m5-o3&workload=exact) · [reverse-macos-apple-m5-o3-short-00](visualizer.html#profile=reverse-macos-apple-m5-o3&workload=short) · [reverse-macos-apple-m5-o3-web-00](visualizer.html#profile=reverse-macos-apple-m5-o3&workload=web)
