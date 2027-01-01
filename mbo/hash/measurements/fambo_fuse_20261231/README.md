# FamboFuse: one-product finalizer experiments

Chart and CSV links open the corresponding viewer selection. Use its SVG/CSV export controls. Raw repetitions, assembly and runner logs remain local research evidence.

[Open the standalone interactive viewer](visualizer.html). Select a profile, algorithms, highlight, size range, absolute/relative CPU, or throughput; export SVG or CSV.

FamboFuse names experimental replacements for FamboNext6’s two-product finalizer. The seed preparation, six-lane recurrence, medium prefix products, bulk unrolling, tail mapping, and documented MBO constant table remain shared. These are measurement-only implementations; the public Fambo hash and defaults are unchanged.

## Outcome

The corrected `fambo_fuse_d211s` finalizer passes the actual-source full SMHasher3 battery. It retains the established two-product path through 16 bytes and uses one final widening product above 16 bytes. The removed product is replaced by feed-forward, three add/rotate/XOR pairs, and separate length injection; seed preparation and the other per-block products remain.

| Candidate          | Full quality | M5 Pro / Clang 23.1.5 aggregate CPU vs Next6 | Zen5 / GCC 15.2 aggregate CPU vs Next6 | Zen5 / Clang 23.1.7 aggregate CPU vs Next6 |
| ------------------ | -----------: | -------------------------------------------: | -------------------------------------: | -----------------------------------------: |
| `fambo_fuse_d211s` | PASS 188/188 |                                      +20.24% |                                +23.03% |                                    +29.37% |
| `fambo_fuse_l102`  | PASS 188/188 |                                      +19.57% |                                +21.15% |                                    +28.79% |

This proves that the second final product is not required for the recorded quality result. It does not establish a faster replacement. These screens do not change the recommended qualified Fambo candidate or public hash defaults.

The Lean follow-up removes the extra left constant and tests omission of the right constant, a shorter mixing chain, and simpler length tags. `fambo_fuse_l102` retains three pairs and the rotated length tag, but needs only 17 M5 finalizer instructions. Its full result is **188/188**. The fewer-instruction two-pair variants fail focused quality; the cheaper unrotated length tags fail TwoBytes. Both qualified one-product variants remain slower than FamboNext6 in the recorded M5 runs.

The isolated M5 Lean repeat uses 0.01 s minimum per repetition. Archive processing briefly overlapped the first M5 Lean screen; conclusions use the isolated repeat. The first screen remains retained and labelled. Other captures use 0.005 s; each retains nine repetitions.

[Rejected finalizer screens](screens.html) remain available separately. Hover a curve or its legend to temporarily show its color and bold line/legend, independently of the saved highlight.

## Performance

Percent CPU relative to FamboNext6 within the same executable; negative uses less CPU. Exact, Short, and Web receive equal weight; Exact uses nonempty core sizes. These are exploratory screens, not repeated promotion confirmations.

### Lean

| Algorithm          | M5 Clang CPU | Zen5 GCC CPU | Zen5 Clang CPU |                Quality |
| ------------------ | -----------: | -----------: | -------------: | ---------------------: |
| `fambo_api`        |       +6.51% |       +0.83% |         +1.76% | PASS 188/188 · control |
| `fambo_next6`      |       +0.00% |       +0.00% |         +0.00% | PASS 188/188 · control |
| `tembo5_inline`    |       +5.22% |       -5.10% |         -0.41% | PASS 188/188 · control |
| `rapid_inline`     |       +0.99% |       +3.08% |         +6.82% | PASS 188/188 · control |
| `fambo_fuse_d211s` |      +20.24% |      +23.03% |        +29.37% |           PASS 188/188 |
| `fambo_fuse_l001`  |      +10.17% |      +10.80% |        +16.29% |         FAIL · focused |
| `fambo_fuse_l008`  |      +11.91% |      +10.32% |        +16.23% |         FAIL · focused |
| `fambo_fuse_l012`  |      +13.25% |      +12.15% |        +17.51% |         FAIL · focused |
| `fambo_fuse_l100`  |      +16.78% |      +21.41% |        +25.63% |         FAIL · focused |
| `fambo_fuse_l110`  |      +18.14% |      +19.27% |        +25.70% |         FAIL · focused |
| `fambo_fuse_l102`  |      +19.57% |      +21.15% |        +28.79% |           PASS 188/188 |
| `fambo_fuse_l133`  |      +18.06% |      +24.13% |        +28.41% |         FAIL · focused |
| `fambo_fuse_l128`  |      +19.88% |      +23.55% |        +26.85% |         FAIL · focused |

### Domain

| Algorithm                    | M5 Clang CPU | Zen5 GCC CPU | Zen5 Clang CPU |                Quality |
| ---------------------------- | -----------: | -----------: | -------------: | ---------------------: |
| `fambo_api`                  |       +5.89% |       +0.91% |         +3.12% | PASS 188/188 · control |
| `fambo_next6`                |       +0.00% |       +0.00% |         +0.00% | PASS 188/188 · control |
| `fambo6_u1`                  |       +3.12% |       -4.45% |         +0.25% | PASS 188/188 · control |
| `tembo5_inline`              |       +5.17% |       -4.89% |         -0.01% | PASS 188/188 · control |
| `rapid_inline`               |       +0.43% |       +3.10% |         +5.80% | PASS 188/188 · control |
| `fambo_fuse_original`        |       +0.17% |       -2.16% |         +0.00% | PASS 188/188 · control |
| `fambo_fuse_d158s`           |      +13.72% |      +13.75% |        +20.48% |         FAIL · focused |
| `fambo_fuse_d211s`           |      +20.26% |      +23.27% |        +31.28% |           PASS 188/188 |
| `fambo_fuse_d201s`           |      +19.60% |      +25.46% |        +28.25% |         FAIL · focused |
| `fambo_fuse_arx6_keep_short` |      +14.62% |      +17.44% |        +21.69% |         FAIL · focused |

### Screen

| Algorithm                   | M5 Clang CPU | Zen5 GCC CPU | Zen5 Clang CPU |                Quality |
| --------------------------- | -----------: | -----------: | -------------: | ---------------------: |
| `fambo_api`                 |       +5.97% |       +1.86% |         +2.99% | PASS 188/188 · control |
| `fambo_next6`               |       +0.00% |       +0.00% |         +0.00% | PASS 188/188 · control |
| `fambo6_u1`                 |       +2.76% |       -4.44% |         +0.17% | PASS 188/188 · control |
| `tembo5_inline`             |       +4.26% |       -4.98% |         -0.07% | PASS 188/188 · control |
| `rapid_inline`              |       +0.61% |       +3.22% |         +5.71% | PASS 188/188 · control |
| `fambo_fuse_original`       |       -0.22% |       -1.96% |         -0.20% | PASS 188/188 · control |
| `fambo_fuse`                |       +1.45% |       +4.01% |         +8.14% |           FAIL 113/188 |
| `fambo_fuse_bare`           |       -0.96% |      -11.63% |        -12.47% |            FAIL 96/188 |
| `fambo_fuse_arx`            |       +1.50% |       +1.82% |         +4.39% |           FAIL 114/188 |
| `fambo_fuse_r23`            |       +1.49% |       +4.13% |         +6.80% |            FAIL 96/188 |
| `fambo_fuse_shift`          |       +6.16% |      +13.16% |        +18.51% |           FAIL 120/188 |
| `fambo_fuse_keep_short`     |       +3.84% |       +1.58% |         +3.83% |           FAIL 157/188 |
| `fambo_fuse_arx_keep_short` |       +2.73% |       +0.02% |         +4.77% |           FAIL 160/188 |
| `fambo_fuse_u1`             |       +3.71% |       +1.46% |         +5.54% |           FAIL 113/188 |

### Rounds

| Algorithm                    | M5 Clang CPU | Zen5 GCC CPU | Zen5 Clang CPU |                Quality |
| ---------------------------- | -----------: | -----------: | -------------: | ---------------------: |
| `fambo_api`                  |       +5.94% |       +0.92% |         +1.73% | PASS 188/188 · control |
| `fambo_next6`                |       +0.00% |       +0.00% |         +0.00% | PASS 188/188 · control |
| `fambo6_u1`                  |       +3.02% |       -4.35% |         +0.29% | PASS 188/188 · control |
| `tembo5_inline`              |       +4.55% |       -4.84% |         +1.30% | PASS 188/188 · control |
| `rapid_inline`               |       +0.63% |       +3.12% |         +7.39% | PASS 188/188 · control |
| `fambo_fuse_original`        |       -0.24% |       -2.10% |         +1.82% | PASS 188/188 · control |
| `fambo_fuse`                 |       +1.36% |       +3.99% |         +7.96% |           FAIL 113/188 |
| `fambo_fuse_arx4`            |      +12.72% |      +19.25% |        +23.85% |           FAIL 142/188 |
| `fambo_fuse_arx6`            |      +26.01% |      +38.32% |        +43.47% |           FAIL 177/188 |
| `fambo_fuse_arx4_keep_short` |       +9.05% |       +8.57% |        +12.56% |           FAIL 169/188 |

### Post

| Algorithm              | M5 Clang CPU | Zen5 GCC CPU | Zen5 Clang CPU |                Quality |
| ---------------------- | -----------: | -----------: | -------------: | ---------------------: |
| `fambo_api`            |       +6.47% |       +0.81% |         +3.17% | PASS 188/188 · control |
| `fambo_next6`          |       +0.00% |       +0.00% |         +0.00% | PASS 188/188 · control |
| `fambo6_u1`            |       +2.49% |       -4.45% |         +0.23% | PASS 188/188 · control |
| `tembo5_inline`        |       +4.89% |       -4.40% |         +0.07% | PASS 188/188 · control |
| `rapid_inline`         |       +0.81% |       +4.00% |         +5.78% | PASS 188/188 · control |
| `fambo_fuse_original`  |       +0.39% |       -2.23% |         +0.06% | PASS 188/188 · control |
| `fambo_fuse`           |       +1.58% |       +3.90% |         +8.28% |           FAIL 113/188 |
| `fambo_fuse_post_xor`  |       +6.41% |       +7.23% |        +12.45% |           FAIL 114/188 |
| `fambo_fuse_post_arx2` |       +6.12% |       +7.27% |        +10.91% |           FAIL 129/188 |
| `fambo_fuse_post_arx4` |      +17.46% |      +24.86% |        +30.67% |           FAIL 145/188 |

### Mix

| Algorithm             | M5 Clang CPU | Zen5 GCC CPU | Zen5 Clang CPU |                Quality |
| --------------------- | -----------: | -----------: | -------------: | ---------------------: |
| `fambo_api`           |       +6.37% |       +1.72% |         +2.83% | PASS 188/188 · control |
| `fambo_next6`         |       +0.00% |       +0.00% |         +0.00% | PASS 188/188 · control |
| `fambo6_u1`           |       +3.15% |       -4.50% |         +0.25% | PASS 188/188 · control |
| `tembo5_inline`       |       +4.91% |       -5.01% |         -0.13% | PASS 188/188 · control |
| `rapid_inline`        |       +1.13% |       +3.20% |         +5.63% | PASS 188/188 · control |
| `fambo_fuse_original` |       -0.07% |       -2.23% |         -0.13% | PASS 188/188 · control |
| `fambo_fuse_m158s`    |      +11.43% |      +13.69% |        +18.50% |         FAIL · focused |
| `fambo_fuse_m211s`    |      +19.07% |      +22.76% |        +27.07% |         FAIL · focused |
| `fambo_fuse_m201s`    |      +19.93% |      +24.31% |        +26.81% |         FAIL · focused |

## Length-domain failures

- Initial fusion placed the length in the low input byte. `1000` and `10000` reached identical state; changing constants or the final mixing cannot recover information already lost.
- Moving the tag into the left word fixed that pair but created sparse overlapping-load collisions. With seed 1 and a 32-bit block `0x00020002` at byte offset 3, lengths 17 and 19 collided.
- Domain candidates add the rotated length to the right state. The established two-product short path is retained for lengths up to 16. The remaining finalizer uses exactly one widening product.
- Focused tests reject failed families before running the full battery. Only actual-source full 188/188 results qualify new output values.

## Mixing and constants

- Initial: bare MUM, XOR rotations, add/rotate/XOR, alternate rotations, a post shift, and unchanged-short controls.
- Rounds: two or three add/rotate/XOR pairs before the single widening product.
- Post: one widening product followed by XOR/add/rotation mixing of its two halves.
- Tune: eight mixing recipes × eight pairs from the MBO table × four rotation pairs; 256 heuristic candidates. Sixteen recipes proceeded to actual-source focused tests with the short path retained.
- Mix: eight recipes with feed-forward and revised length placement across the same 256-case grid. Ten proceeded to actual-source avalanche tests; three also retained the established short path.
- Lean: 192 recipes compare two/three post-mix pairs, four right-side constant choices, eight rotation pairs, and three length placements. Every input bit at lengths 20, 32, 64, and 128 is checked with 1024 samples per seed; eight recipes proceed to actual-source focused tests. Only the survivor receives the full battery.
- Domain: corrected length placement for those three recipes and a three-pair pre-mix control with the established short path.
- Heuristic results retain 256 samples per selected input bit, sparse permutations, numeric text, seed and source. They are not substitutes for SMHasher qualification.

## Measurement and evidence

- Hosts: M5 Pro with Clang 23.1.5; Zen5 with GCC 15.2 and Clang 23.1.7. Cached compilers and Google Benchmark 1.10.0; generic `-O2`, exceptions disabled, seed 5381.
- Each algorithm: 116 exact sizes from 1 byte through 1 MiB, including dispatch/unroll boundaries, and 18 Short/Web mixtures. Nine randomized repetitions; all observations, compiler/source/binary hashes, and commands are retained.
- Quality and builds finish before Linux timings start. Local timings run separately from local builds and correctness probes. Normal desktop/system services remain active on M5.
- Finalizer assembly: M5 has two multiply instructions for one widening product, versus four for the original two products (27 vs 17 total instructions). Zen5 GCC has one `mulq` versus two (31 vs 16 instructions); Clang has one versus two (29 vs 12 instructions). See `codegen/finalizer-*.json`; these probes exclude prefix, loop, seed preparation, and short-input products.
- [Quality results and logs](qualification.json), `captures/` (local evidence), [`proofs/`](../hash_all_20261231/README.md#data-and-offline-use), and `codegen/` (local evidence). SMHasher3 revision `6ab4343396fbe0f7a1c7ac4f01d0eb9acffe4202`; canonical LE/BE fingerprints are pinned.
- Cross-compiler proofs cover 787,008 inputs per hash, three patterns, four seeds, every length through 4096 and alignments 0–15, plus large buffers through 1 MiB. These prove implementation consistency, not statistical quality.
- Controls retain their existing licenses. MBO candidates are Apache-2.0; rapid is the existing MIT reference with its notice requirement. The experiment uses MBO’s table and generic arithmetic/bit mixing.

## Charts and complete tables

### M5 Pro / Clang 23.1.5 / screen

[Relative CPU](screens.html#profile=screen-macos&workload=exact)

[Medium latency](screens.html#profile=screen-macos&workload=exact&minimum=17&maximum=64) · [Bulk throughput](screens.html#profile=screen-macos&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](screens.html#profile=screen-macos&workload=web) · [Complete CSV](screens.html#profile=screen-macos&workload=exact)

### Zen5 / GCC 15.2 / screen

[Relative CPU](screens.html#profile=screen-linux-gcc&workload=exact)

[Medium latency](screens.html#profile=screen-linux-gcc&workload=exact&minimum=17&maximum=64) · [Bulk throughput](screens.html#profile=screen-linux-gcc&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](screens.html#profile=screen-linux-gcc&workload=web) · [Complete CSV](screens.html#profile=screen-linux-gcc&workload=exact)

### Zen5 / Clang 23.1.7 / screen

[Relative CPU](screens.html#profile=screen-linux-clang&workload=exact)

[Medium latency](screens.html#profile=screen-linux-clang&workload=exact&minimum=17&maximum=64) · [Bulk throughput](screens.html#profile=screen-linux-clang&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](screens.html#profile=screen-linux-clang&workload=web) · [Complete CSV](screens.html#profile=screen-linux-clang&workload=exact)

### M5 Pro / Clang 23.1.5 / rounds

[Relative CPU](screens.html#profile=rounds-macos&workload=exact)

[Medium latency](screens.html#profile=rounds-macos&workload=exact&minimum=17&maximum=64) · [Bulk throughput](screens.html#profile=rounds-macos&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](screens.html#profile=rounds-macos&workload=web) · [Complete CSV](screens.html#profile=rounds-macos&workload=exact)

### Zen5 / GCC 15.2 / rounds

[Relative CPU](screens.html#profile=rounds-linux-gcc&workload=exact)

[Medium latency](screens.html#profile=rounds-linux-gcc&workload=exact&minimum=17&maximum=64) · [Bulk throughput](screens.html#profile=rounds-linux-gcc&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](screens.html#profile=rounds-linux-gcc&workload=web) · [Complete CSV](screens.html#profile=rounds-linux-gcc&workload=exact)

### Zen5 / Clang 23.1.7 / rounds

[Relative CPU](screens.html#profile=rounds-linux-clang&workload=exact)

[Medium latency](screens.html#profile=rounds-linux-clang&workload=exact&minimum=17&maximum=64) · [Bulk throughput](screens.html#profile=rounds-linux-clang&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](screens.html#profile=rounds-linux-clang&workload=web) · [Complete CSV](screens.html#profile=rounds-linux-clang&workload=exact)

### M5 Pro / Clang 23.1.5 / post

[Relative CPU](screens.html#profile=post-macos&workload=exact)

[Medium latency](screens.html#profile=post-macos&workload=exact&minimum=17&maximum=64) · [Bulk throughput](screens.html#profile=post-macos&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](screens.html#profile=post-macos&workload=web) · [Complete CSV](screens.html#profile=post-macos&workload=exact)

### Zen5 / GCC 15.2 / post

[Relative CPU](screens.html#profile=post-linux-gcc&workload=exact)

[Medium latency](screens.html#profile=post-linux-gcc&workload=exact&minimum=17&maximum=64) · [Bulk throughput](screens.html#profile=post-linux-gcc&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](screens.html#profile=post-linux-gcc&workload=web) · [Complete CSV](screens.html#profile=post-linux-gcc&workload=exact)

### Zen5 / Clang 23.1.7 / post

[Relative CPU](screens.html#profile=post-linux-clang&workload=exact)

[Medium latency](screens.html#profile=post-linux-clang&workload=exact&minimum=17&maximum=64) · [Bulk throughput](screens.html#profile=post-linux-clang&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](screens.html#profile=post-linux-clang&workload=web) · [Complete CSV](screens.html#profile=post-linux-clang&workload=exact)

### M5 Pro / Clang 23.1.5 / mix

[Relative CPU](screens.html#profile=mix-macos&workload=exact)

[Medium latency](screens.html#profile=mix-macos&workload=exact&minimum=17&maximum=64) · [Bulk throughput](screens.html#profile=mix-macos&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](screens.html#profile=mix-macos&workload=web) · [Complete CSV](screens.html#profile=mix-macos&workload=exact)

### Zen5 / GCC 15.2 / mix

[Relative CPU](screens.html#profile=mix-linux-gcc&workload=exact)

[Medium latency](screens.html#profile=mix-linux-gcc&workload=exact&minimum=17&maximum=64) · [Bulk throughput](screens.html#profile=mix-linux-gcc&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](screens.html#profile=mix-linux-gcc&workload=web) · [Complete CSV](screens.html#profile=mix-linux-gcc&workload=exact)

### Zen5 / Clang 23.1.7 / mix

[Relative CPU](screens.html#profile=mix-linux-clang&workload=exact)

[Medium latency](screens.html#profile=mix-linux-clang&workload=exact&minimum=17&maximum=64) · [Bulk throughput](screens.html#profile=mix-linux-clang&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](screens.html#profile=mix-linux-clang&workload=web) · [Complete CSV](screens.html#profile=mix-linux-clang&workload=exact)

### M5 Pro / Clang 23.1.5 / domain

[Relative CPU](visualizer.html#profile=domain-macos&workload=exact)

[Medium latency](visualizer.html#profile=domain-macos&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=domain-macos&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=domain-macos&workload=web) · [Complete CSV](visualizer.html#profile=domain-macos&workload=exact)

### Zen5 / GCC 15.2 / domain

[Relative CPU](visualizer.html#profile=domain-linux-gcc&workload=exact)

[Medium latency](visualizer.html#profile=domain-linux-gcc&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=domain-linux-gcc&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=domain-linux-gcc&workload=web) · [Complete CSV](visualizer.html#profile=domain-linux-gcc&workload=exact)

### Zen5 / Clang 23.1.7 / domain

[Relative CPU](visualizer.html#profile=domain-linux-clang&workload=exact)

[Medium latency](visualizer.html#profile=domain-linux-clang&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=domain-linux-clang&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=domain-linux-clang&workload=web) · [Complete CSV](visualizer.html#profile=domain-linux-clang&workload=exact)

### M5 Pro / Clang 23.1.5 / lean / initial screen; see isolated repeat

[Relative CPU](screens.html#profile=lean-macos&workload=exact)

[Medium latency](screens.html#profile=lean-macos&workload=exact&minimum=17&maximum=64) · [Bulk throughput](screens.html#profile=lean-macos&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](screens.html#profile=lean-macos&workload=web) · [Complete CSV](screens.html#profile=lean-macos&workload=exact)

### Zen5 / GCC 15.2 / lean

[Relative CPU](visualizer.html#profile=lean-linux-gcc&workload=exact)

[Medium latency](visualizer.html#profile=lean-linux-gcc&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=lean-linux-gcc&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=lean-linux-gcc&workload=web) · [Complete CSV](visualizer.html#profile=lean-linux-gcc&workload=exact)

### Zen5 / Clang 23.1.7 / lean

[Relative CPU](visualizer.html#profile=lean-linux-clang&workload=exact)

[Medium latency](visualizer.html#profile=lean-linux-clang&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=lean-linux-clang&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=lean-linux-clang&workload=web) · [Complete CSV](visualizer.html#profile=lean-linux-clang&workload=exact)

### M5 Pro / Clang 23.1.5 / isolated Lean repeat

[Relative CPU](visualizer.html#profile=lean-macos-repeat&workload=exact)

[Medium latency](visualizer.html#profile=lean-macos-repeat&workload=exact&minimum=17&maximum=64) · [Bulk throughput](visualizer.html#profile=lean-macos-repeat&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](visualizer.html#profile=lean-macos-repeat&workload=web) · [Complete CSV](visualizer.html#profile=lean-macos-repeat&workload=exact)
