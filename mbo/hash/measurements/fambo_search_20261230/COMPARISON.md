# Qualified candidate comparison breakdown

This breakdown follows [Fambo/Tembo candidate construction and qualification](DESIGN.md).
The [generated comparison report](../fambo_comparison_20261230.md) contains the measured
aggregates, losing size ranges, charts, and median sensitivity. The
[hash speed viewer](https://mboworks.github.io/mbo/hash/) includes all nine focused profiles and eleven algorithms.

## Comparison controls

| Control               | Behavior                                                                                                                            |
| --------------------- | ----------------------------------------------------------------------------------------------------------------------------------- |
| Algorithms            | Four qualified new Fambo candidates, released Fambo, three Tembo configurations, and the existing constexpr rapidhash V3 reference. |
| Call shape            | Convert the input `std::string` inside each timed call. Escape mutable input metadata once before timing for every exact-size case. |
| Compiler optimization | Generic and CPU-targeted `-O2` builds measured independently. Do not infer a target-flag improvement from another compiler or CPU.  |
| Inlining              | Include original API calls and direct wrappers forcing the unchanged reference kernels inline. Primary reference: `rapid_inline`.   |
| Input distribution    | Existing 64 exact sizes and nine bounds for each Short/Web workload; the same generated inputs within a profile.                    |
| Machine weighting     | M5 and Zen5 each have half the primary aggregate weight; Zen5 GCC and Clang each have half of Zen5's weight.                        |
| Metric weighting      | Exact, Short, and Web each have one-third weight, combined geometrically. Each sampled size has equal weight within its workload.   |
| Repetitions           | Nine randomized repetitions. CPU uses mean fastest three; throughput uses mean highest three. Medians and CPU variation retained.   |
| Seeds                 | Fixed 5381 and separately opaque runtime 5381. The latter prevents constant folding; it is not a sweep over different seed values.  |

The inline reference wrappers call the existing functions directly. They do not copy a body,
change constants, or alter hash outputs. Calling through an additional algorithm facade is
insufficient to guarantee that the nested kernel inlines. The retained measured-executable
[code-generation record](codegen-macos.json) verifies the actual call sites. The [Linux GCC](codegen-linux-gcc.json) and
[Linux Clang](codegen-linux-clang.json) records confirm the same one/zero core-call pattern;
input-generation helpers execute before timing and are excluded from those core-call counts.

For M5 generic Clang, the exact-size benchmark contains one hash-core call for the original
rapidhash API and one for the original Fambo API. Their explicit inline controls, the Tembo
controls, and all four new candidates have zero hash-core calls. All rows still include
Google Benchmark's loop machinery. Original API timings are useful integration measurements;
they are not the primary algorithm comparison when one implementation is outlined.

## Structural comparison

| Component             | Released Fambo                     | Selected Tembo controls                           | New Fambo candidates                                       | Existing rapidhash V3 reference                       |
| --------------------- | ---------------------------------- | ------------------------------------------------- | ---------------------------------------------------------- | ----------------------------------------------------- |
| Bulk lanes            | Four                               | Four, five, or seven                              | Six or seven                                               | Seven                                                 |
| Bulk reduction        | Folded multiply                    | Four/seven XOR; five multiply                     | XOR                                                        | XOR                                                   |
| Bulk scheduling       | One 64-byte window                 | One configured window                             | Four 96/112-byte windows; strict remaining-length bounds   | Two 112-byte windows; strict remaining-length bounds  |
| Constants             | Existing four Fambo constants      | Documented MBO table                              | Direct use of the documented MBO table                     | Existing reference constants                          |
| Medium dependency     | Serial remainder chain             | Configured remainder chain                        | Parallel prefix through 64 bytes; serial tail above that   | Serial remainder chain                                |
| Seed preparation      | Independent folded multiply        | Independent folded multiply                       | Retained Fambo preparation                                 | Existing reference preparation                        |
| Short packing         | Existing MBO loader                | Existing MBO loader                               | Equivalent loader preserving Fambo packing                 | Reference-specific tiny-byte packing                  |
| Short product secrets | Existing Fambo selection           | Configured MBO selection                          | Reuse two existing MBO table entries                       | Existing reference selection and encodable final mask |
| Total input length    | Bulk initialization and final path | Configuration-dependent initialization/final path | Original length before first final product, plus remainder | Existing reference length policy                      |

Both new candidates and the reference use roughly one widening multiplication per 16 bulk
bytes. At 4096 bytes, six/seven-lane new candidates perform 252 bulk updates, three serial tail
updates, two final products, and one seed-preparation product: 258 widening multiplications
before compile-time seed folding. The reference has the same count at that length. Therefore
any measured difference there is not explained by a lower asymptotic multiplication count.
Lane recurrence latency, scheduling, loads, reduction, loop control, and code layout also matter.

Removing Tembo's multiplication reduction changes a fixed cost once per hash. It leaves tiny
keys, the bulk recurrence count, and most remainder dependencies unchanged. That explains why
reduction alone has limited effect for large inputs; parallel medium work and loop scheduling
address different costs.

## Interpreting the result

- Select one fixed candidate across the workload; do not combine per-length minima into a fictitious algorithm.
- Prefer the generated primary aggregate for its stated weighting only. A specific application's length
  distribution, seed availability, compiler, and inlining context may favor a different choice.
- Read M5's small aggregate margins as near ties, especially where exact and Web measurements disagree
  with Short. Median sensitivity and per-case CPU variation are included to expose this limitation.
- Use the CPU-targeted and opaque-seed profiles independently. They are not additional independent CPUs
  and are not folded into the primary generic fixed-seed score.
- Treat 188/188 as qualification of the exact recorded implementation. All four candidates pass; an
  untested parameter combination or later algorithm change does not inherit that score.
- Preserve one algorithm's hash values across platforms. A CPU-specific lane count changes the algorithm.

No hardware-counter profile attributes an exact fraction of runtime to an instruction or cache.
Register saves at entry do not by themselves establish spills in the bulk loop, and a change near
1 KiB is not evidence of an L1/L2 boundary. The measurements and generated machine code support
narrower conclusions than those claims.
