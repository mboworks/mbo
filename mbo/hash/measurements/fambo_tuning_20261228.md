<!-- SPDX-License-Identifier: Apache-2.0 -->

# Fambo tuning on macOS and Linux

Baseline: [`9eb7ebfbe872df7132fbbb6e8b1dda9e812367f0`](https://github.com/mboworks/mbo/commit/9eb7ebfbe872df7132fbbb6e8b1dda9e812367f0).

## Result

Fambo retains four independent lanes and a 64-byte bulk window. Exactly 64 bytes
use the existing tail path: three 16-byte mixing steps followed by the two-multiply
finalizer. The previous bulk path used four lane updates, one lane reduction, and
the same two-multiply finalizer. Avoiding that transition saves two widening
multiplies. Inputs longer than 64 bytes still consume every complete bulk window.

The public interface, default seeds, byte order, and constexpr/runtime agreement
are unchanged. Hash values change only for exactly 64-byte inputs. Known-answer
vectors and SMHasher3 verification values are regenerated. Frozen containers
constructed with Fambo continue to use the same implementation for construction
and lookup; rebuild consumers when updating the library.

## Tembo learnings

- Lane count affects short-key transitions, dependency depth, and register pressure.
  A larger lane count does not establish either better performance or better quality.
- The published clean Tembo configurations are `tembo_3_4` and `tembo_4_4`, both
  with secret loop initialization disabled. Other parameter choices need their
  own quality validation.
- Three lanes reduce work at some medium lengths but enter the bulk tier earlier.
  They lose long-input throughput on both measured CPUs.
- Eight lanes expose more parallelism on Apple M5 but increase register pressure
  on x86-64. An experimental eight-lane Fambo variant with four bulk constants and
  distinct initial states reduced 4 KiB time by 25.9% on M5, increased it by 44.3%
  with Linux Clang, and reduced it by 5.0% with Linux GCC. It was rejected before
  full quality testing.
- Moving the final pointer, preloading tail words, grouping multiplication results,
  and explicitly unrolling the loop did not produce a consistent cross-platform
  improvement. Some improved bulk measurements while slowing medium inputs.
- Independent medium-key mixes did not improve the repeated-call throughput
  benchmark sufficiently to justify changing their hash values.
- Bulk entry and bulk iteration bounds serve different purposes. Delaying entry
  until the input exceeds one window helps exactly 64 bytes. Also delaying the
  final iteration changes larger inputs and introduces regressions.

## Measurement method

Native systems: Apple M5 Pro/macOS arm64 and AMD Ryzen 9 9950X/Linux x86-64.
Prototype sweeps use provisioned LLVM 23.1.5 on macOS, provisioned LLVM 23.1.7
on Linux, and GCC 15.2.0 on Linux. Explicit architecture flags are `-mcpu=apple-m5`
and `-march=znver5`, respectively, with C++23 and `-O3`.

Each prototype sweep interleaves candidates in randomized order for nine
repetitions per length. The summary is the mean of the fastest three repetitions.
An optimizer barrier prevents folding away the input or result. These independent
calls measure throughput expressed as ns/hash, rather than dependency-chain
latency. Linux sweeps pin to CPU 0. Both hosts are shared and use frequency scaling.

Output-preserving candidates are checked against the baseline across every length
from 0 through 8,192, eight input alignments, and independently generated seeds:
65,544 cases per candidate. The selected change additionally tests every input
byte at the boundaries around 64, 128, and 256 bytes, all eight alignments, and
three seeds, plus compile-time/runtime agreement at those boundaries.

Final comparisons use `//mbo/hash:hash_benchmark`, retaining its exact-size cases
and its bounded Short and Web key distributions. The complete non-cryptographic
quality battery uses the existing pinned SMHasher3 build and the actual Fambo
header. The benchmark output and quality log provide separate performance and
distribution evidence.
