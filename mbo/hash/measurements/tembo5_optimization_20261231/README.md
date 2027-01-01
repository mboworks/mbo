# Tembo5 implementation optimizations

Chart and CSV links open the corresponding viewer selection. Use its SVG/CSV export controls. Raw repetitions, assembly and runner logs remain local research evidence.

[Open the combined local/offline comparison viewer](visualizer.html) or the [Tembo5-only viewer](tembo5.html). The combined viewer includes the complete hash registry and qualified FamboFuse variants in separate matched profiles. Hover a curve or legend to temporarily show its color and bold styling; moving away restores the saved highlight.

## Result

The simpler short-input loader is the useful measured change. Pointer-bound loops, preloaded final words and bulk outlining do not produce a balanced improvement. All five candidates preserve Tembo5 values, constant selection, length mixing, five-lane recurrence, reduction and finalization. Public algorithms and defaults are unchanged.

| Candidate              | M5 primary | GCC primary | Clang primary | M5 reversed | GCC reversed | Clang reversed |
| ---------------------- | ---------: | ----------: | ------------: | ----------: | -----------: | -------------: |
| `tembo5_end_bulk`      |     +0.44% |      +5.08% |        +1.85% |      +0.43% |       +5.09% |         +1.35% |
| `tembo5_end_large`     |     +2.98% |      +5.67% |        +1.61% |      +1.57% |       +5.48% |         +1.15% |
| `tembo5_lean_short`    |     -1.58% |      -1.42% |        -0.87% |      -1.56% |       -1.56% |         -2.15% |
| `tembo5_outline_bulk`  |     +1.64% |      +4.59% |        +1.85% |      +7.62% |       +4.53% |         +0.87% |
| `tembo5_preload_final` |     -0.25% |      +6.43% |        +3.42% |      +0.14% |       +6.30% |         +1.34% |

Values are aggregate CPU relative to `tembo5_inline`; negative uses less CPU. Exact, Short and Web receive equal weight; Exact uses the 72 core lengths. Every comparison uses algorithms timed together in the same executable. Reversed registration is an independent capture with the same build flags and hash identities.

## Implementations

- `tembo5_lean_short`: an `>= 8` / `>= 4` loader for 0–16 bytes; the remaining kernel uses the established flat one-window backend.
- `tembo5_end_bulk`: pointer-bound bulk loop; computes the remaining length once, removing the source-level per-window length decrement.
- `tembo5_end_large`: the pointer-bound loop starts only at 1280 bytes; smaller inputs keep the established loop.
- `tembo5_preload_final`: reads the final two words before the bulk loop and tail chain.
- `tembo5_outline_bulk`: keeps the short/medium paths inline and calls a separate bulk function from 80 bytes.
- `tembo5_flat_u1`: the previously qualified flat backend, retained as an implementation control.

Tembo5’s established 5/4 configuration has initial seed/length addition disabled. All variants retain that selection, the bulk entry at 80 bytes, lane-zero length XOR, repeated-lane salt, tail constant order and final remaining-length injection. A static assertion and differential preflight protect that configuration.

## Evidence and limits

- M5 Pro / Clang 23.1.5; Zen5 / GCC 15.2 and Clang 23.1.7. Cached toolchains, generic `-O2`, Google Benchmark 1.10.0, exceptions disabled, constant seed 5381.
- Each executable measures ten algorithms at 137 exact sizes from 1 byte through 1 MiB and 18 Short/Web mixtures: 1550 cases, nine randomized repetitions, 0.005 s minimum per repetition. All observations and commands remain in `captures/`.
- Primary and reversed-registration executables are built before timing. Builds, correctness probes and other quality jobs finish before timings on the same host.
- `proofs/` retains 787,008 inputs per implementation on each compiler: three patterns, four seeds, all lengths 0–4096 and alignments 0–15, plus large buffers through 1 MiB. All seven Tembo5 implementations share checksum `4c8340e14306fecc`.
- `codegen/` binds exact/mixed benchmark assembly to the measured executable. The out-of-line control deliberately retains a hash-helper call; the other candidates request inlining.
- These are implementation experiments, not new hash identities. Existing Tembo5 quality is inherited through output equivalence. No new statistical qualification or algorithm alias is asserted.
- MBO hashes use Apache-2.0. The existing rapid reference remains MIT with its required notice. The complete-registry viewer retains each algorithm’s recorded license, notices, output width, streaming and Starlark metadata.

## Complete charts and CSVs

### M5 Pro / Clang 23.1.5 / screen

[Relative CPU](tembo5.html#profile=screen-macos&workload=exact)

[Medium latency](tembo5.html#profile=screen-macos&workload=exact&minimum=17&maximum=64) · [Bulk throughput](tembo5.html#profile=screen-macos&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](tembo5.html#profile=screen-macos&workload=web) · [Full CSV](tembo5.html#profile=screen-macos&workload=exact)

### Zen5 / GCC 15.2 / screen

[Relative CPU](tembo5.html#profile=screen-linux-gcc&workload=exact)

[Medium latency](tembo5.html#profile=screen-linux-gcc&workload=exact&minimum=17&maximum=64) · [Bulk throughput](tembo5.html#profile=screen-linux-gcc&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](tembo5.html#profile=screen-linux-gcc&workload=web) · [Full CSV](tembo5.html#profile=screen-linux-gcc&workload=exact)

### Zen5 / Clang 23.1.7 / screen

[Relative CPU](tembo5.html#profile=screen-linux-clang&workload=exact)

[Medium latency](tembo5.html#profile=screen-linux-clang&workload=exact&minimum=17&maximum=64) · [Bulk throughput](tembo5.html#profile=screen-linux-clang&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](tembo5.html#profile=screen-linux-clang&workload=web) · [Full CSV](tembo5.html#profile=screen-linux-clang&workload=exact)

### M5 Pro / Clang 23.1.5 / reverse

[Relative CPU](tembo5.html#profile=reverse-macos&workload=exact)

[Medium latency](tembo5.html#profile=reverse-macos&workload=exact&minimum=17&maximum=64) · [Bulk throughput](tembo5.html#profile=reverse-macos&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](tembo5.html#profile=reverse-macos&workload=web) · [Full CSV](tembo5.html#profile=reverse-macos&workload=exact)

### Zen5 / GCC 15.2 / reverse

[Relative CPU](tembo5.html#profile=reverse-linux-gcc&workload=exact)

[Medium latency](tembo5.html#profile=reverse-linux-gcc&workload=exact&minimum=17&maximum=64) · [Bulk throughput](tembo5.html#profile=reverse-linux-gcc&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](tembo5.html#profile=reverse-linux-gcc&workload=web) · [Full CSV](tembo5.html#profile=reverse-linux-gcc&workload=exact)

### Zen5 / Clang 23.1.7 / reverse

[Relative CPU](tembo5.html#profile=reverse-linux-clang&workload=exact)

[Medium latency](tembo5.html#profile=reverse-linux-clang&workload=exact&minimum=17&maximum=64) · [Bulk throughput](tembo5.html#profile=reverse-linux-clang&workload=exact&minimum=8192&maximum=1048576) · [Web throughput](tembo5.html#profile=reverse-linux-clang&workload=web) · [Full CSV](tembo5.html#profile=reverse-linux-clang&workload=exact)
