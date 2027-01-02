# Next6/Next7 dense experiment protocol

[Measurements](README.md) · [Complete catalog](../hash_all_20261231/README.md) · [Fambo alias design](../fambo_tembo_layout_20261231/FAMBO_ALIASING.md)

## Fixed identities

- `fambo_next6` and `fambo_next7` are separate six-lane and seven-lane identities.
- Every variant keeps its identity's constants, multiplication operands, lane histories,
  reduction, finalization, default seed and output values.
- All 60 variants retain constexpr evaluation. Ordered AArch64 controls use ordinary C++
  during constant evaluation and on other architectures.
- Quality records belong to the fixed identity. These implementation changes do not propose
  new values or transfer a quality result to another algorithm.

## Implementation matrix

Each identity has 30 alternatives. The generated manifest records every concrete template
instantiation and output width.

| Family                 | Alternatives per identity | Controls                                                                                         |
| ---------------------- | ------------------------: | ------------------------------------------------------------------------------------------------ |
| Loop control           |                        12 | Length, pointer, biased and borrow counters; two, three and four windows per iteration           |
| Deferred product folds |                         9 | Defer the last one, two, three or all lanes; C++ and ordered EOR forms; full-lane borrow control |
| Prepared operands      |                         9 | Two, three, four or eight windows; C++ and ordered EOR forms; four-window borrow control         |

- Deferred folds carry the product halves separately and associate the next operand's XORs
  without changing their value.
- Operand preparation loads complete lookahead windows and consumes them before the tail.
- The full executable also includes every registry entry, both rapid entry points, current
  Fambo, both fixed Fambo contenders, Tembo5 and native 128-bit hashes: 119 entries in total.
- Reference wrappers call the existing reference implementation and retain its license and notice.

## Lengths and sampling

- Exact has 459 measured lengths through 1 MiB: every previous 153-length confirmation coordinate,
  all lengths 1–64, and the neighboring lengths at both identities' dispatch/unroll boundaries.
  Remaining coordinates bisect the largest logarithmic gaps. No timings are interpolated.
- Nine Short and nine Web mixtures retain the existing workload generator and distributions.
- Each profile contains 56,763 cases and eleven interleaved observations per case. Twenty broad
  configurations contain 12,487,860 observations.
- Broad samples use a 1 ms minimum; finalist confirmations use 5 ms. Calibration adds time beyond
  these minima. Benchmark processes run sequentially on each physical host.
- CPU means select the lowest 3/5/7/9 observations or all eleven. Throughput means independently
  select the highest byte rates. CSVs also retain medians and CPU coefficient of variation.
- Minimum-selected means can favor transient low observations. They are selectable statistics,
  not confidence intervals or proof of an uncontended execution cost.

## Host and build matrix

| Physical host | Compiler     | CPU targets                                     | Optimization |
| ------------- | ------------ | ----------------------------------------------- | ------------ |
| Apple M5 Pro  | Clang 23.1.5 | `apple-m1`, `apple-m5`                          | `-O2`, `-O3` |
| AMD Zen5      | Clang 23.1.7 | `x86-64`, `x86-64-v2`, `x86-64-v3`, `x86-64-v4` | `-O2`, `-O3` |
| AMD Zen5      | GCC 15.2     | `x86-64`, `x86-64-v2`, `x86-64-v3`, `x86-64-v4` | `-O2`, `-O3` |

- Apple targets use `-mcpu`; x86 targets use `-march`. No `-mtune` override is applied.
- `x86-64-v1` is the viewer label for the `-march=x86-64` baseline.
- Both Apple targets run on the M5 Pro. Changing the compiler target does not measure an M1 machine.
- Builds use C++23, disabled exceptions, the same seed and cached Google Benchmark 1.10.0 release
  library on each host. No LTO or fast-math option is enabled.
- Compilers and libraries come from existing caches. Build/probe/disassembly work finishes before
  that host's first timing. Analysis, compression and transfers happen outside its timing windows.

## Correctness and confirmation selection

- Each implementation matches its own reference over 787,008 inputs in every configuration.
  Inputs cover three byte patterns, lengths 0–4096, sixteen alignments, four seeds and large
  buffers through 1 MiB. Probe records bind source hashes, compiler commands and checksums.
- Standalone C++ checks use 24 representative tuples per implementation, including constexpr checks. Full probes,
  timing campaigns and statistical qualification run offline.
- Selection uses six native-target captures: Apple M5 and x86-64-v4 with both optimizations and
  both Linux compilers. Each identity contributes its lowest overall and bulk CPU implementation
  per physical platform. Overall gives the fixed 72 core Exact coordinates, Short and Web equal
  weight; bulk uses 8 KiB–1 MiB. Ties use the algorithm name.
- Four full-lane C++/ordered-fold controls are prespecified. Six controls include Next6, Next7,
  current Fambo, Tembo5 and both rapid entry points. The bounded set has at most twenty entries.
- Longer confirmations reuse the exact dense executable through `--benchmark_filter`; no new
  compilation or registration change is introduced. Native `-O2` has an independent repeat.
- All broad rows remain available, including rejected alternatives. Selection and confirmation
  are separate captures; an apparent screen minimum is not treated as a confirmed gain.

## Reproduction

1. Generate `dense_benchmark.cc` and its manifests using `generate_benchmark.py` with the cached
   formatter. Keep these files, the hash headers and all recorded build/capture inputs fixed.
2. Run `measure_campaign.py` once per host with `--repo`, `--output`, `--machine`, `--clang`,
   `--include` and `--library`; Linux also requires `--gcc`. Use an empty output directory and
   cached compiler/library paths. `--prepare-only` performs builds, differential probes and
   disassembly without timing; the subsequent invocation reuses those prepared executables.
3. After the native profiles finish, copy their completed captures outside timing windows and
   run `summarize.py --captures PATH --output summaries`. It checks all raw archive hashes,
   source snapshots, flags, cases and repetitions before producing bounded summaries.
4. Run `select_finalists.py --summaries summaries` with both hosts' six native profiles present.
   Freeze the generated selection/manifests and confirmation helpers. Copy these files to the
   other host without altering any compiled source or broad capture helper.
5. Run `confirm_campaign.py --repo PATH --output PATH --machine macos` or `linux`. It waits for
   that host's broad completion marker and acquires the campaign lock before timing.
6. After all timing finishes, copy the host output trees and use `retain_evidence.py --source PATH
--machine macos` or `linux`. It requires both completion markers, refuses changed evidence,
   and verifies complete logs after splitting a compressed XZ stream into bounded parts.
7. Run `summarize.py` for all completed captures, then `generate_report.py`. Final generation
   requires all 29 profiles. `--allow-partial` marks a local draft explicitly.
8. Run `generate_catalog.py` to include this study and every listed retained viewer. The source
   list is `catalog_sources.json`; numeric data from separate captures is never pooled.

Source archives retain the exact measured runner and generator versions. Any later reproduction
helper adjustment is separate from those archived inputs. Capture provenance records the base
revision and hashes of the actual modified source snapshot; the base revision alone is not the
measured implementation.
