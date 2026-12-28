<!-- SPDX-License-Identifier: Apache-2.0 -->

# Fambo tuning on macOS and Linux

Baseline: [`9eb7ebfbe872df7132fbbb6e8b1dda9e812367f0`](https://github.com/mboworks/mbo/commit/9eb7ebfbe872df7132fbbb6e8b1dda9e812367f0).

## Result

Exactly 64-byte inputs, CPU ns/hash; mean of the fastest three of nine paired rounds:

<!-- BEGIN FAMBO TUNING RESULTS -->

| Platform / compiler           | Before (ns) | After (ns) | Time reduction |
| ----------------------------- | ----------: | ---------: | -------------: |
| macOS / M5 Pro / Clang 23.1.5 |       3.645 |      2.932 |          19.5% |
| Linux / 9950X / Clang 23.1.7  |       2.477 |      1.999 |          19.3% |
| Linux / 9950X / GCC 15.2.0    |       3.086 |      2.269 |          26.5% |

<!-- END FAMBO TUNING RESULTS -->

Fambo retains four independent lanes and a 64-byte bulk window. Exactly 64 bytes
use the existing tail path: three 16-byte mixing steps followed by the two-multiply
finalizer. The previous bulk path used four lane updates, one lane reduction, and
the same two-multiply finalizer. Avoiding that transition saves two widening
multiplies. Inputs longer than 64 bytes still consume every complete bulk window.

The final 16-byte, 63-byte, 127-byte, 128-byte, 1 KiB, and 4 KiB cases and the
Short:128 and Web:4096 mixtures change by less than 1% on each platform. These
measurements establish a specific 64-byte improvement, not a general speedup.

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
  The Linux Clang disassembly keeps four extra lane states in SIMD registers,
  adding packing and scalar extraction around each iteration's scalar `mulx`
  instructions. The retained assembly shows this register-allocation cost.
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

Baseline and candidate executables alternate in randomized order over nine rounds.
Each round uses `--benchmark_repetitions=1 --benchmark_min_time=0.05s
--benchmark_min_warmup_time=0.01 --benchmark_enable_random_interleaving=true`.
Each case therefore has nine raw observations per executable. The published table
uses CPU time, with no aggregate rows taken from Google Benchmark. Baseline and
candidate use identical compiler, standard library, and architecture flags within
each comparison. The Clang Linux build uses the cached toolchains_llvm distribution
through the native compiler rule; it records libstdc++ 16. The GCC build records
libstdc++ 15. macOS records libc++ 22.1.6.

## Retained evidence and reproduction

- [macOS raw rounds and provenance](fambo_tuning_20261228/macos.json.xz).
- [Linux Clang raw rounds and provenance](fambo_tuning_20261228/linux-clang.json.xz).
- [Linux GCC raw rounds and provenance](fambo_tuning_20261228/linux-gcc.json.xz).
- [Complete per-case summary](fambo_tuning_20261228/summary.csv).
- [Prototype kernels, sweep harnesses, CSVs, and paired runner](fambo_tuning_20261228/screening.tar.xz).
- [Full SMHasher3 log: PASS 188/188](fambo_tuning_20261228/quality.log.xz).
- [Little-endian verification](fambo_tuning_20261228/verify-pinned-le.log.xz) and
  [big-endian verification](fambo_tuning_20261228/verify-pinned-be.log.xz).

The compressed JSON retains every original Google Benchmark result with its
outer round index, plus executable and Fambo-header SHA-256 checksums, source
commits, commands, timestamps, compiler, and host context. The candidate executable
is built from `042fcfe31922bc202c66ec558531f04be11cb483`; subsequent changes add
measurement artifacts, report tests, and release-site documentation. Regenerate the CSV and both
embedded headline tables directly from those raw rounds:

```sh
python3 mbo/hash/measurements/fambo_tuning_20261228/generate.py
python3 -m unittest discover -s mbo/hash/measurements/fambo_tuning_20261228 -p '*_test.py'
```

To repeat the final comparison, build and retain the baseline and candidate
`//mbo/hash:hash_benchmark` executables separately with `-c opt`. Use
`--config=clang --config=opt_apple_m5` for macOS, `--config=opt_zen5` for Linux GCC,
or that architecture config with `--repo_env=CC=/path/to/clang
--repo_env=CXX=/path/to/clang++` for native Linux Clang. The archived `compare.py`
accepts `--baseline`, `--candidate`, and `--output` paths and runs the paired rounds.
The archived `generate_variants.py` accepts a baseline checkout path and an output
directory to reproduce the prototype kernels; compile the retained sweep harness
against that checkout with the architecture flags above.

SMHasher3 source revision: `6ab4343396fbe0f7a1c7ac4f01d0eb9acffe4202`. The final
run compiles the committed plugin against the actual committed Fambo header with
GCC 15.2.0, reusing the existing GCC 13-built SMHasher3 test libraries. Both pinned
verification values pass: LE `0x21DDC79E`, BE `0xE761621E`. The complete battery
passes all 188 tests in 333 seconds. Use the repository's
`build_smhasher3.sh` and `hash_benchmark_report.py smhasher --algos fambo` for a
fresh build and run.

## Native test validation

Both full Bazel suites pass 210 tests and skip the configured
`//mbo/json:json_require_exceptions_test`. The retained
[macOS log](fambo_tuning_20261228/macos-tests.log.xz),
[Linux log](fambo_tuning_20261228/linux-tests.log.xz), and
[validation commands](fambo_tuning_20261228/validation.json) identify the tested
source and configurations. Linux uses GCC 15.2.0 and explicit local repository
overrides for the cached LLVM 23.1.7 and LLVM 22.1.8 distributions because the
host's disk quota blocked downloads. These distributions supply build-time tools;
CI verifies the checked-in toolchain configuration separately. The report test
also validates all retained rounds and both generated tables through Bazel.
