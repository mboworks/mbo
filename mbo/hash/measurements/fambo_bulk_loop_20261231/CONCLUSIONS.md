# FamboNext6 bulk-loop findings

[Complete measurements and charts](README.md) · [Interactive comparison](visualizer.html) · [Measured loop regions](CODEGEN.md)

## General implementation

- Retain original Next6 as the general Fambo contender.
- The [twenty-configuration registry](../hash_targets_20261231/README.md) records lower aggregate
  CPU than forced-inline rapid for Next6 in every measured compiler/target/optimization profile.
- The M5 bulk-loop study finds no generally faster output-preserving replacement. Deferred folding
  is a useful large-buffer tradeoff; it does not remove the measured 512 B–4 KiB gap.
- Next7 remains a distinct seven-lane value identity. Its M5 bulk advantage cannot be selected
  behind Next6's identity without changing outputs.

## The loop backedge

The measured `apple-m5 -O2` exact-input entries use direct conditional branches. Original Next6
and forced-inline rapid both end their bulk loop with a pointer update, length subtraction,
comparison and `b.hi`.

| Implementation          | Bytes per iteration | Instructions | Full products | Instructions per 16 bytes |
| ----------------------- | ------------------: | -----------: | ------------: | ------------------------: |
| Next6                   |                 384 |          148 |            24 |                     6.167 |
| Next6 borrow counter    |                 384 |          147 |            24 |                     6.125 |
| Next6 deferred EOR fold |                 384 |          148 |            24 |                     6.167 |
| Next7                   |                 448 |          172 |            28 |                     6.143 |
| Rapid inline            |                 224 |           88 |            14 |                     6.286 |

Next6 already has fewer instructions per byte than rapid in these scalar regions. The borrow
counter removes a separate comparison but does not improve bulk timing consistently. Its
confirmation aggregate is approximately 2.8–3.5% slower than original Next6. Smaller unroll
factors and pointer-bound controls also fail to produce a general improvement.

## Deferred product folds

The existing lane update is `state = lower ^ upper`. The next right operand is
`word ^ state`. Carrying the halves separately permits the equivalent association
`(word ^ lower) ^ upper`; the fold can overlap other work. All constants, multiplication operands,
lane histories, reduction and finalization retain their original values.

The ordered-EOR control retains 148 instructions per four-window iteration, with the same
24 input load pairs and 48 multiply instructions. It improves large buffers without reducing
the instruction total. This supports dependency scheduling as an optimization target; these
measurements do not identify an exact hardware-port or cycle-level bottleneck.

| Apple M5 target / capture | Pure C++ bulk CPU vs Next6 | Ordered EOR bulk CPU vs Next6 | Ordered EOR overall CPU vs Next6 |
| ------------------------- | -------------------------: | ----------------------------: | -------------------------------: |
| -O2 / primary             |                     -2.28% |                        -2.86% |                           +0.54% |
| -O2 / reversed            |                     -2.28% |                        -2.83% |                           +0.34% |
| -O3 / primary             |                     -2.29% |                        -3.02% |                           +0.76% |
| -O3 / reversed            |                     -2.40% |                        -2.96% |                           +0.74% |

Bulk uses 8 KiB–1 MiB. Overall gives the 72 core exact lengths, Short and Web equal weight.
All entries use mean best 7/11 observations. The dense 512 B–4 KiB results remain approximately
flat relative to original Next6; the viewer and complete table retain every measured point.

The pure C++ association captures most of the bulk gain. The EOR control measures the additional
effect of preserving the requested association. Both retain constexpr evaluation and the same
64-bit outputs. The ordered control uses ordinary C++ on other architectures.

## Prepared next-window operands

- The lookahead forms prepare the next multiplication's inputs while the current product runs.
  Every loaded lookahead window is complete and is consumed before the tail.
- All nine forms regress in the measured M5 profiles. Their complete observations remain in
  the report and viewer.
- The four-window ordered-EOR form grows to 197 instructions, 30 memory operations and six
  stack accesses in its measured main loop, compared with original Next6's 148 instructions,
  24 input load pairs and zero stack accesses.
- The six stack accesses are stores and reloads at offsets `0x28`, `0x30` and `0x38` from `sp`
  in `prepared-macos-apple-m5-o2`, within `0x1000148b8`–`0x100014bc8`.

## Preserved evidence

- Fourteen separate captures: loop screens on both Apple targets at -O2/-O3; deferred-fold and
  prepared-operand screens at Apple M5 -O2/-O3; dense confirmations on both targets; independent
  reversed-registration confirmations on Apple M5.
- Thirty experimental implementations preserve Next6 outputs. Canonical probes compare all
  thirty with original Next6 over 787,008 inputs in all twenty requested compiler/target/
  optimization configurations, including GCC and Clang at x86-64-v1/v2/v3/v4.
- Routine C++ tests use twenty representative length/seed/alignment tuples per implementation.
  Full differential campaigns and statistical qualification remain offline.
- Every timed executable retains its original sources, commands, raw observations, fingerprints,
  complete logs and disassembly. The canonical loop annotation reproduces all four screen
  executables byte-for-byte.
- The viewer retains average best 3/5/7/9 or all eleven observations, CPU and throughput,
  relative and absolute values, clean axes, hover emphasis, bookmarks and exports.
