# mbo/hash - fast, constexpr-safe, non-cryptographic hashing

`mbo::hash` provides constexpr-compatible, non-cryptographic hashing for strings and byte sequences.
It includes interchangeable algorithms, functors for hash containers, incremental hashing for supported
algorithms, and build-dependent hash mangling.

## Algorithms

The in-house **mumbo/jumbo and dumbo** family is notice-free, pure Apache-2.0, and MUM-based
(widening multiply). All three algorithms cleanly pass the quality assessment of
[SMHasher3](https://gitlab.com/fwojcik/smhasher3) with a rating of 188/188.

The `mumbo` algorithm (64-bit) is the all-round default of this library. It is
among the fastest hashes offered in the library on every machine we measured.
It is SMHasher3-clean, notice-free Apache-2.0 licensed, and offers both a
streaming API and a [Starlark](https://github.com/bazelbuild/starlark) port so
you can natively use the algorithm in [Bazel](https://bazel.build/) projects.
Its native 128-bit sibling `jumbo` is the only clean native 128 we measured.
Last but not least `dumbo` is a compact single-lane companion with a very
different profile - fastest (here) on tiny keys, slower on bulk, but still
passing SMHasher2 and thus offering fully proven hash algorithm quality.

This sub-library also ships a **build-seed mangle** (`hash_mangle.h`) wrapper
which offers restricted/limited, `constexpr`-safe compile-time hash mangling
with release-time rotation enforcement. That is hash randomization for the
`constexpr` world, which compile-time hashing otherwise rules out.

The third-party algorithms (rapidhash, xxh3/xxh64, murmur3, siphash, fnv1a) are
exact transcriptions. They are provided for interoperability and comparison.

## Offerings

Three entry points, split by contract:

- **`hash.h` / `:hash_cc` - deterministic hashing.** `GetHash64` /
  `GetHash128` / `GetHash32<Algo>`, the `Hasher<Algo>` container functor, and
  `Streamer<Algo>` incremental hashing - all `constexpr`-safe and fully
  reproducible for a given library version. Designer for use in hash tables
  (heterogeneous string lookup), tokenization/interning, compile-time hashing
  (`static_assert`, switch-on-hash), and cross-process consistency within one
  build. Values are not appropriate as a persistence mechanism or wire format.
- **`hash_mangle.h` / `:hash_mangle_cc` - deliberately unstable hashing.**
  `GetHash` / `MangledHasher<Algo>`: `GetHash64` XORed with one build-selected
  constant, so values do not compare across independently configured builds.
  Use when hash values must not become a dependency (persisted tables, golden
  values, cross-build protocols) - the instability is the feature. While this is
  all still `constexpr` read up on semantics and design rationale in the below
  section on the build-seed mangling.
- **`hash_extra.h` / `:hash_extra_cc` - NOTICE-brequiring algorithms.** These
  canonical algorithms (rapidhash, xxh3, and xxh64) are completely verified and
  ested transcriptions, for interoperability with externally defined values and
  for comparison. Shipping a binary that links this target requires shipping the
  repository-root [NOTICE](../../NOTICE).

## Principles

- **Canonical or honest**: third-party algorithms (rapidhash, XXH64/XXH3,
  MurmurHash3, SipHash, FNV-1a) are transcriptions producing the exact
  published reference values on every platform, pinned by reference vectors
  and differential tests against the reference libraries. The in-house `mumbo` /
  `jumbo` and `dumbo` family of algorithms is documented with its measured
  quality and performance data (below) and its design iterations.
- **constexpr-safe single path**: compile-time and run-time evaluation always
  agree; streaming (where provided) equals the one-shot value by contract.
- **Apache-2.0 with clean attribution**: transcription notices live in the
  repository-root [NOTICE](../../NOTICE); [LICENSE](../../LICENSE) stays pure
  Apache-2.0 and are free of crypto-library dependencies. All hash algorithms
  (and similarly all digest algorithms) are spec-frozen pure functions that we
  verify against official vectors instead of trusting an unverifiable supply
  chain (also see [mbo/digest/README.md](../digest/README.md)).
- **Non-cryptographic hash-table hashes, with one keyed exception**: the
  defaults and comparison algorithms are fast hashes for hash tables and
  interning. Their values are neither stable across versions nor safe against
  adversaries. The one deliberate exceptions is `siphash`, a keyed PRF
  ([Pseudo Random Function](https://en.wikipedia.org/wiki/Pseudorandom_function_family))
  included as the hash-flooding-resistant choice when the seed is a secret. It
  is still a hash-table hash (`GetHash64` / `Hasher`), not a message digest.
- **message digests**: Non-cryptographic Digest and MACs (SHA-2/3, MD5 interop,
  BLAKE2/3, HMAC) are a different contract and live in [mbo/digest](../digest/README.md).

## Algorithm overview

This is the at-a-glance overview- map. The `SMHasher3` column is a PASS/FAIL summary only.
For the exact score and the failing families see [Quality: SMHasher3](#quality-smhasher3).

<!-- BEGIN algorithm overview (generated by `hash_benchmark_report.py quality`; DO NOT EDIT) -->

| Algorithm    | Bits | SMHasher3 | Seeded | Streaming | Starlark | NOTICE                  | Available via                     |
| ------------ | ---: | --------- | ------ | --------- | -------- | ----------------------- | --------------------------------- |
| `mumbo`      |   64 | **PASS**  | yes    | **yes**   | **yes**  | none (in-house)         | `hash.h` (default 64/32)          |
| `jumbo`      |  128 | **PASS**  | yes    | yes (64)  | no       | none (in-house)         | `hash.h` (default 128)            |
| `murmur3`    |  128 | FAIL      | yes    | no        | no       | none (public domain)    | `hash.h`                          |
| `siphash`    |   64 | **PASS**  | keyed  | **yes**   | no       | none (CC0)              | `hash.h`                          |
| `fnv1a`      |   64 | FAIL      | yes    | no        | **yes**  | none (public domain)    | `hash.h`                          |
| `dumbo`      |   64 | **PASS**  | yes    | no        | **yes**  | none (in-house)         | `hash.h`                          |
| `fambo`      |   64 | **PASS**  | yes    | no        | no       | none (in-house)         | `hash.h`                          |
| `rapidhash`  |   64 | **PASS**  | yes    | no        | no       | **MIT - ship NOTICE**   | `hash_extra.h` + `:hash_extra_cc` |
| `xxh64`      |   64 | FAIL      | yes    | **yes**   | no       | **BSD-2 - ship NOTICE** | `hash_extra.h` + `:hash_extra_cc` |
| `xxh3`       |   64 | FAIL      | yes    | no        | no       | **BSD-2 - ship NOTICE** | `hash_extra.h` + `:hash_extra_cc` |
| `xxh3`       |  128 | FAIL      | yes    | no        | no       | **BSD-2 - ship NOTICE** | `hash_extra.h` + `:hash_extra_cc` |
| `tembo_3_4`  |   64 | **PASS**  | yes    | no        | no       | none (in-house)         | `hash.h`                          |
| `tembo_4_4`  |   64 | **PASS**  | yes    | no        | no       | none (in-house)         | `hash.h`                          |
| `tembo_5_4`  |   64 | **PASS**  | yes    | no        | no       | none (in-house)         | `hash.h`                          |
| `tembo_6_4`  |   64 | **PASS**  | yes    | no        | no       | none (in-house)         | `hash.h`                          |
| `tembo_7_4`  |   64 | **PASS**  | yes    | no        | no       | none (in-house)         | `hash.h`                          |
| `tembo_8_4`  |   64 | **PASS**  | yes    | no        | no       | none (in-house)         | `hash.h`                          |
| `tembo_8_8`  |   64 | **PASS**  | yes    | no        | no       | none (in-house)         | `hash.h`                          |
| `tembo_12_4` |   64 | **PASS**  | yes    | no        | no       | none (in-house)         | `hash.h`                          |
| `tembo_12_8` |   64 | **PASS**  | yes    | no        | no       | none (in-house)         | `hash.h`                          |
| `tembo_16_4` |   64 | **PASS**  | yes    | no        | no       | none (in-house)         | `hash.h`                          |
| `tembo_16_8` |   64 | **PASS**  | yes    | no        | no       | none (in-house)         | `hash.h`                          |

<!-- END algorithm overview -->

Notes: the **Starlark** column marks the hashes that are also implemented in
Starlark for direct build-graph construction-time [`hash.bzl`](hash.bzl) usage.
Those algorithms are (`hash.mumbo`, `hash.dumbo`, `hash.fnv1a`). They are
byte-for-byte identical to the C++ prime and verified against it (`hash_tool`).
Only the one-shot 64-bit form is ported, so the native 128-bit `jumbo` and
streaming stay C++-only.

Note the following algorithm specifics:

- `fnv1a` represents the algorithm family many `std::hash` implementations use
  (e.g. MSVC) and is thus included as the familiar baseline.
- `siphash` is a keyed PRF. It is the DoS-resistant choice when the seed is a
  secret.
- `dumbo` is the compact single-lane member of the mbo MUM family. It is the
  fastest hash here for tiny keys and still SMHasher3-clean, but it is also a
  single-lane implementation and so it slows on large keys. It is a deliberate
  minimal companion to `mumbo` (not a replacement for it).

Linking `:hash_extra_cc` requires shipping the repository-root [NOTICE](../../NOTICE)
(see "Third-party components" in the [repository README](../../README.md)).

## Build-seed mangle (`hash_mangle.h` / `:hash_mangle_cc`)

`mbo::hash::GetHash` and `MangledHasher<Algo>` equal `GetHash64` XORed with
ONE build-selected constant, so values deliberately do not compare across
independently configured builds - precomputed tables or persisted values
cannot silently become load-bearing. Everything stays `constexpr`: the constant
is generated into a header by folding the module's own version (from
`MODULE.bazel` via `native.module_version()` - no duplicated version
declaration anywhere) with two custom Bazel flags (see the
Configuration section below). Folding the version in means every release
rotates the constant by construction - at zero marginal cost, since a release
recompiles all dependents anyway - so "values are not stable across library
versions" holds by construction even under default flags.

Neither the version nor the raw seed string ever reaches a C++ action key:
both fold to a bucket inside the header-generation rule, so build/remote
caches see at most `N + 1` header variants and converge no matter how often
the seed rotates (per user, per release, or never - a `.bazelrc` one-liner
either way). Only targets depending on `:hash_mangle_cc` rebuild on rotation;
`hash.h` / `:hash_cc` users are never touched. One constant applies per
program: linking objects compiled under different flag values is an ODR
violation (within a single Bazel build consistency is structural).

### Design: constexpr rules out ASLR, buckets bound the churn

The mangle wants ASLR-style entropy - values that shift outside anyone's
control, so nothing can quietly start depending on them. Three constraints
shape the implementation:

1. **constexpr is non-negotiable, which rules out runtime entropy.** Every
   entry point participates in constant evaluation, including `GetHash`. True
   ASLR (absl-style: mixing in the address of a global) or any startup-time
   random seed cannot appear in a constant expression - adopting one would
   split the API into a `constexpr` unmangled half and a runtime mangled half.
   The entropy must be a compile-time constant, so it can only be injected at
   build time.

2. **Build-time entropy must not defeat caching.** A naive build-time seed
   (hashing `__DATE__`/`__TIME__`, as an earlier iteration did) takes a new
   value on every compile: every rotation is a cold miss for build and remote
   caches, and per-TU evaluation can even hand two translation units of one
   binary different constants (an ODR violation). Both problems stem from
   unbounded seed values entering the compiler's inputs.

3. **Churn must be bounded and adjustable.** Hence the two-flag design: the
   library version and the seed string are folded to one of `N` buckets
   inside the header-generation rule, and only the resulting constant reaches
   C++ action keys - a raw value (version, user name, date) never does.
   Caches therefore hold at most `N + 1`
   variants of the mangle-dependent build graph (objects, links, cached test
   results), no matter what rotates through the seed flag.
   `--//mbo/hash:mangle_seed_buckets` is the dial between entropy and cache
   footprint: `0` is reproducible (no entropy, no churn), `1` is one pinned
   constant (distinct from `GetHash64`, zero churn), larger `N` buys more
   variation at proportional cache cost. The `:hash_cc` / `:hash_mangle_cc`
   target split completes the containment: plain hash users sit entirely
   outside the churn.

### The fold is the in-house `dumbo` hash, ported to Starlark

The version-and-seed fold uses the in-house `dumbo` hash (SMHasher3-proven -
`fnv1a` is not), implemented in Starlark in `hash.bzl` so the build-time fold
and the shipped library agree on the algorithm. C++ is the prime
implementation; the Starlark port is kept byte-for-byte identical to it,
verified by `//mbo/hash:hash_bzl_vs_cpp_dumbo_test` (the bzl output diffed
against the `hash_tool` C++ binary). `mumbo` (the default 64-bit hash) and
`dumbo` are both offered in Starlark alongside the standard `fnv1a`, each
likewise verified against C++; only the one-shot 64-bit form is ported (the
native 128-bit `jumbo` and streaming stay C++-only).

Call the ports from your own rules via `@mboworks_mbo//mbo/hash:hash.bzl` (at load
time; input is a printable-ASCII string or a list of byte values `0..255`). The
seed is an **optional** second argument: omit it and each hash uses its own
canonical default - the same one the matching C++ `GetHash64` uses, so the
values agree by default. `mumbo` defaults to the library-wide `kDefaultSeed`
(`5381`), `dumbo` to `0`, and `fnv1a` to the FNV-1a **offset basis**
(`0xCBF29CE484222325`, the standard FNV-1a starting constant). Pass a seed
explicitly to match a specific seeded C++ call. Each returns the 64-bit hash as
an `int`:

```starlark
load("@mboworks_mbo//mbo/hash:hash.bzl", "hash")

_a = hash.mumbo("my build-time key")        # default 64-bit hash; default seed kDefaultSeed (5381)
_b = hash.dumbo("my build-time key")        # dumbo; default seed 0
_c = hash.fnv1a([0x61, 0x62, 0x63])         # fnv1a over bytes; default seed = FNV offset basis
_d = hash.mumbo("my build-time key", 1234)  # explicit seed == mbo::hash::mumbo::GetHash64(key, 1234)
```

## Configuration

### Build-seed flags

Build flags configure the mangle. Set them on the command line
or in `.bazelrc`; prefix them with `@mboworks_mbo` when the library is
consumed as a dependency (e.g. `--@mboworks_mbo//mbo/hash:mangle_seed=...`).

- `--//mbo/hash:mangle_seed` (string, default `""`): any printable-ASCII
  string - user name, release tag, date - folded together with the library
  version to select the mangle constant.
- `--//mbo/hash:mangle_seed_buckets` (int, default `8`): the entropy/cache
  dial. `0` disables the mangle (`GetHash == GetHash64`, fully reproducible
  builds); `1` pins one stable constant across releases and seeds (`GetHash`
  stays distinct from `GetHash64`, zero churn); `N >= 2` bounds the variation
  to `N` constants at proportional cache footprint.

Example `.bazelrc` policies:

```sh
# Reproducible builds / golden tests: disable the mangle entirely.
build --//mbo/hash:mangle_seed_buckets=0

# Per-user variation on top of the per-release rotation.
build --//mbo/hash:mangle_seed=alice
```

Under default flags the constant still rotates once per release (the library
version is folded in). The header is generated per build and never committed,
so nothing can drift out of sync and a version bump needs no manual step. A
build that lacks the generated header is a hard error, not a silent fallback;
for clangd (which has no generated header) `hash_mangle.h` uses a stable
fallback constant under `-DIS_CLANGD` purely so the editor can parse it.

### Tembo templates

`tembo::Algorithm<kNumLanes, kNumConsts, kSecretLoopInit, kLengthMixing, kReduction>` selects
2–16 lanes of 16 bytes and 3–40 constants. `kSecretLoopInit` defaults to `false`;
`true` initializes the bulk lanes with additional constants.

`kLengthMixing` selects `tembo::SeedLengthMixing::kDisabled` or `kEnabled`.
It defaults to `kEnabled` above four lanes when `kSecretLoopInit` is `false`,
except for the measured five-lane/four-constant configuration. It defaults to
`kDisabled` otherwise. The selection is compile-time: `kEnabled` adds
the original input length to the initial state for inputs longer than 16 bytes.
`Algorithm::kSeedLengthMixing` exposes the selected value. The free
`tembo::GetHash64` template accepts the same fourth argument.

`kReduction` selects `tembo::LaneReduction::kMultiply` (the default) or `kXor`.
It combines the active bulk-lane states before the existing tail and finalizer.
`kMultiply` uses the established MUM reduction; `kXor` XORs the lane states.
`Algorithm::kLaneReduction` exposes the selected value. The free
`tembo::GetHash64` template accepts the same fifth argument. Reduction changes
apply only when a bulk window is processed. Quality results apply to each
complete configuration; an XOR configuration does not inherit the default's
SMHasher3 result.

```cpp
using WithInitialLength = mbo::hash::tembo::Algorithm<
    3, 4, false, mbo::hash::tembo::SeedLengthMixing::kEnabled>;
using WithoutInitialLength = mbo::hash::tembo::Algorithm<
    5, 4, false, mbo::hash::tembo::SeedLengthMixing::kDisabled>;
using XorReduction = mbo::hash::tembo::Algorithm<
    4, 4, false, mbo::hash::tembo::SeedLengthMixing::kDisabled,
    mbo::hash::tembo::LaneReduction::kXor>;
```

The [lane-reduction report](measurements/tembo_reduction_20261229.md) provides
separate XOR quality results and matched macOS/Linux performance charts, with an
[interactive comparison](measurements/tembo_reduction_20261229/visualizer.html).

The quality table measures the default configurations with `kSecretLoopInit=false`.
The [Tembo variant report](measurements/tembo_quality_20261229.md) compares all
11 working defaults by key-length range and Short/Web workload on macOS and Linux.
It includes full quality results and length-enabled/disabled comparisons for
the three defaults with initial length mixing disabled.

## Abseil interop

The two frameworks compose rather than compete - pick by contract:
`absl::Hash` is per-process randomized and tuned for tiny in-process keys;
`mbo::hash` is canonical, cross-platform, `constexpr`, and streamable.

- **Containers**: `DefaultHasher` (any `Hasher<Algo>` / `MangledHasher<Algo>`)
  drops into `absl`/`std` hash containers as the `Hash` parameter for string
  keys, with heterogeneous `string_view` lookup - this replaces absl's native
  hashing for byte keys outright.
- **Injecting mbo values into absl combining**: compute the mbo hash - via
  `Streamer` for chunked content - and combine the resulting integer like any
  other field. In-repo precedent: `Hash128` and `mbo::types::tstring` do
  exactly this.

  ```cpp
  template<typename H>
  friend H AbslHashValue(H state, const Document& doc) {
    mbo::hash::Streamer<mbo::hash::DefaultHashAlgorithm> stream;
    for (std::string_view chunk : doc.chunks) {
      stream.Update(chunk);
    }
    return H::combine(std::move(state), stream.Finalize(), doc.id);
  }
  ```

  The mbo value itself stays deterministic; the surrounding absl hash remains
  per-process seeded (which is what a container wants). Use the mangled
  `GetHash` instead of `GetHash64` where the injected value itself must not be
  comparable across builds.

- **The other direction needs care**: folding `absl::HashOf(x)` into mbo
  values (e.g. via `CombineHashes`) imports absl's per-process randomization -
  the result is no longer stable across runs, let alone builds. Only do this
  for values that never leave the process.
- **Replacing `absl::Hash` for arbitrary types**: possible by design but a
  deliberate project, not a flag. `AbslHashValue` is framework-agnostic: any
  hash state implementing `combine` / `combine_contiguous` (plus unordered
  support) can execute every existing `AbslHashValue` overload, so a
  mumbo-backed state could swap the algorithm underneath all absl-hashable
  types. Worth it only when structured types need canonical or `constexpr`
  hashing; for byte keys the container functor above already does the job.

## Performance

The [interactive Fambo comparison](measurements/hash_visualizer.html) includes
matched measurements of Fambo, all 11 working Tembo defaults, and reference
hashes on M5/Clang and Zen 5/GCC and Clang. Select algorithms, absolute or
relative CPU time and throughput, workload, size range, and highlighted line.
Download the self-contained HTML file for local use. The accompanying
[comparison report](measurements/fambo_comparison_20261229.md) provides SVGs,
range summaries, CSVs, and capture provenance.

Measured with the tooling in [`mbo/hash/measurements/`](measurements/README.md)
(`-c opt`). Each block below is one machine and compiler, generated from a
committed data bundle. Numbers are the mean of the 3 best of 9 runs (with
interleaving and warmup): on a shared machine the least-contended runs are the
truest, and averaging a few is steadier than a single extreme. Bold marks the
winner per row. Tables use a curated set of lengths (straddling the dispatch-tier
and SSO boundaries); the log-log charts a denser one.

Two views per hash width:

- **Latency** (ns/hash, lower is better): the cost of hashing one key of an
  _exact_ length in a hot loop - the per-length curve, for spotting the
  size-dispatch and SSO cliffs at specific lengths.
- **Throughput** (GiB/s, higher is better): how fast a realistic, upper-**bounded**
  mix of key lengths is processed. Keys are drawn from two fixed, reproducible
  length distributions - **Short** (log-normal: identifiers, DB keys, UUIDs) and
  **Web** (heavy-tailed: paths and URLs) - given as inverse-CDF (Cumulative
  Distribution Function, see
  [Wikipedia](https://en.wikipedia.org/wiki/Cumulative_distribution_function))
  tables, sampled once with a fixed seed and shared byte-for-byte across all
  algorithms (only the lengths matter; the bytes are filler). Each distribution's
  control-point lengths double as upper **bounds**: the mix is run truncated to
  each bound (the kept buckets renormalized to 100%), giving a
  `(max length -> GiB/s)` curve. The ceilings are `Lmax` = **128 B** for Short
  (two L1 cache lines - the AVX-512 / medium-key-to-bulk transition and a
  jemalloc/tcmalloc size-class ceiling) and **4096 B** for Web (one x86/ARM64
  virtual page). One key per bound is pinned to the bound length so the boundary
  is always represented; the unpredictable length order defeats the size-dispatch
  branch predictor, so the cost is measured, not modelled.

<!-- IMPORTANT: Everything between the markers is generated per machine by `publish` from the committed bundles - regenerate it, don't hand-edit! -->

<!-- BEGIN mbo/hash benchmark results (generated by `hash_benchmark_report.py publish`; DO NOT EDIT) -->
<!-- bundles: mbo/hash/measurements/data/linux-x86-64-amd-ryzen-9-9950x-16-core-processor_10c_clang-22_2b195ec9_20260719_012548.tgz mbo/hash/measurements/data/macos-arm64-apple-m5-pro_18c_clang-21_2b195ec9_20260719_030827.tgz -->

### AMD Ryzen 9 9950X 16-Core Processor · Linux · x86_64 · 10-core · clang-22 · 2b195ec9

<!-- AMD Ryzen 9 9950X 16-Core Processor · Linux · x86_64 · 10-core · clang-22 · 2b195ec9; mean of the 3 best of 9 reps -->

#### Extra build configuration

- **config**: `clang`
- **copt**: `-march=znver5`

![mbo/hash 64-bit latency, AMD Ryzen 9 9950X 16-Core Processor · Linux · x86_64 · 10-core · clang-22 · 2b195ec9](measurements/charts/linux-x86-64-amd-ryzen-9-9950x-16-core-processor_clang-22_latency64.svg)

#### 64-bit latency (ns/hash at exact length, mean of the 3 best of 9 reps; lower is better)

| Length |    mumbo |    fambo | rapidhash |  xxh3 | xxh64 | murmur3 | siphash24 |    fnv1a |    dumbo |
| -----: | -------: | -------: | --------: | ----: | ----: | ------: | --------: | -------: | -------: |
|    1 B |     1.30 |     1.51 |      1.49 |  1.70 |  1.80 |    3.03 |      8.17 | **0.36** |     1.48 |
|    3 B |     1.47 |     1.67 |      1.49 |  1.70 |  2.44 |    3.03 |      8.17 | **0.74** |     1.48 |
|    5 B |     1.28 |     1.65 |      1.41 |  1.64 |  2.13 |    2.12 |      5.00 | **1.16** |     1.19 |
|    7 B |     1.40 |     1.65 |      1.41 |  1.64 |  2.78 |    2.12 |      5.00 |     1.57 | **1.19** |
|    8 B |     1.28 |     1.46 |      1.41 |  1.64 |  2.09 |    2.13 |      6.04 |     1.27 | **1.19** |
|   11 B | **1.25** |     1.42 |      1.41 |  1.54 |  3.25 |   13.68 |     10.58 |     2.06 |     9.01 |
|   15 B | **1.25** |     1.43 |      1.41 |  1.54 |  3.71 |    2.58 |      6.18 |     3.25 |     1.76 |
|   16 B | **1.25** |     1.43 |      1.41 |  1.54 |  2.59 |    2.86 |      7.71 |     3.16 |     1.76 |
|   19 B |     1.75 |     1.70 |  **1.65** |  1.91 |  3.79 |   14.39 |     10.82 |     4.27 |     8.67 |
|   22 B |     1.75 |     1.70 |  **1.65** |  1.91 |  3.85 |    3.47 |      7.72 |     5.39 |     2.13 |
|   27 B |     1.75 |     1.70 |  **1.66** |  1.91 |  4.36 |    4.62 |     11.33 |     6.86 |     2.81 |
|   32 B |     1.75 |     1.70 |  **1.65** |  1.91 |  4.34 |    4.04 |     10.80 |     8.86 |     2.52 |
|   38 B |     2.11 |     2.08 |  **1.94** |  2.81 |  5.89 |    4.58 |     10.98 |    11.64 |     3.09 |
|   47 B |     2.11 |     2.08 |  **1.94** |  2.81 |  7.16 |    5.11 |     12.48 |    15.75 |     3.57 |
|   48 B |     2.11 |     2.08 |  **1.94** |  2.81 |  5.83 |    5.11 |     14.11 |    15.68 |     3.58 |
|   63 B |     2.47 |     2.47 |  **2.24** |  2.81 |  8.98 |    6.31 |     15.73 |    24.33 |     4.49 |
|   64 B |     2.47 |     2.62 |  **2.25** |  2.81 |  5.32 |    6.44 |     17.25 |    24.57 |     4.49 |
|  127 B |     4.54 |     3.82 |  **3.61** |  4.56 | 11.50 |   11.17 |     28.49 |    66.35 |     8.72 |
|  128 B |     5.39 | **3.56** |      3.60 |  4.56 |  7.12 |   11.48 |     30.04 |    66.26 |     8.71 |
|  256 B |     8.79 | **5.51** |      5.85 | 28.64 | 11.18 |   20.99 |     55.79 |    156.7 |    20.09 |
|  1 KiB |    35.83 |    18.78 | **17.08** | 40.57 | 34.94 |   79.95 |     209.8 |    701.9 |    104.8 |
|  4 KiB |    159.6 |    75.54 | **64.30** | 124.0 | 130.9 |   316.0 |     827.5 |     2881 |    470.2 |

![mbo/hash 64-bit throughput (Short), AMD Ryzen 9 9950X 16-Core Processor · Linux · x86_64 · 10-core · clang-22 · 2b195ec9](measurements/charts/linux-x86-64-amd-ryzen-9-9950x-16-core-processor_clang-22_throughput64_Short.svg)

#### 64-bit throughput, Short lengths (GiB/s over lengths <= max, mean of the 3 best of 9 reps; higher is better)

| max len |    mumbo | fambo | rapidhash | xxh3 | xxh64 | murmur3 | siphash24 |    fnv1a | dumbo |
| ------: | -------: | ----: | --------: | ---: | ----: | ------: | --------: | -------: | ----: |
|     8 B |     2.40 |  2.09 |      1.40 | 1.90 |  1.46 |    1.26 |      0.55 | **2.44** |  2.11 |
|    12 B | **4.35** |  3.80 |      3.88 | 3.48 |  2.23 |    2.02 |      0.83 |     2.89 |  3.02 |
|    16 B | **6.29** |  5.50 |      5.56 | 5.05 |  2.88 |    2.85 |      1.27 |     3.06 |  4.15 |
|    23 B | **7.37** |  6.82 |      6.88 | 6.30 |  3.48 |    3.34 |      1.54 |     2.99 |  4.98 |
|    31 B | **8.75** |  8.25 |      8.34 | 7.64 |  4.09 |    3.95 |      1.81 |     3.02 |  5.85 |
|    38 B | **8.64** |  8.15 |      8.25 | 7.47 |  4.01 |    3.88 |      1.78 |     2.88 |  5.81 |
|    53 B | **9.46** |  8.99 |      9.14 | 8.19 |  4.31 |    4.23 |      1.93 |     2.84 |  6.34 |
|    80 B | **9.47** |  9.00 |      9.13 | 8.18 |  4.34 |    4.23 |      1.92 |     2.80 |  6.31 |
|   128 B | **9.44** |  8.98 |      9.12 | 8.16 |  4.36 |    4.21 |      1.91 |     2.81 |  6.29 |

![mbo/hash 64-bit throughput (Web), AMD Ryzen 9 9950X 16-Core Processor · Linux · x86_64 · 10-core · clang-22 · 2b195ec9](measurements/charts/linux-x86-64-amd-ryzen-9-9950x-16-core-processor_clang-22_throughput64_Web.svg)

#### 64-bit throughput, Web lengths (GiB/s over lengths <= max, mean of the 3 best of 9 reps; higher is better)

| max len |    mumbo |    fambo | rapidhash |  xxh3 | xxh64 | murmur3 | siphash24 | fnv1a | dumbo |
| ------: | -------: | -------: | --------: | ----: | ----: | ------: | --------: | ----: | ----: |
|    15 B | **4.95** |     4.32 |      4.44 |  3.97 |  2.51 |    2.35 |      1.02 |  3.06 |  3.56 |
|    28 B | **7.88** |     7.54 |      7.68 |  6.98 |  3.89 |    3.63 |      1.63 |  2.87 |  5.51 |
|    45 B |     11.8 |     11.6 |  **12.0** | 10.00 |  5.08 |    5.13 |      2.32 |  2.71 |  7.87 |
|    75 B |     14.6 |     14.9 |  **15.3** |  12.7 |  6.13 |    6.23 |      2.76 |  2.42 |  9.39 |
|   120 B |     16.4 |     17.3 |  **17.5** |  14.7 |  7.17 |    6.90 |      3.03 |  2.14 |  9.90 |
|   220 B |     16.8 | **19.1** |      19.0 |  15.2 |  7.82 |    7.38 |      3.21 |  2.04 |  10.1 |
|   512 B |     17.2 | **20.8** |      20.6 |  14.2 |  8.60 |    7.73 |      3.30 |  1.89 |  9.74 |
|   2 KiB |     18.4 | **23.8** |      23.8 |  15.1 |  10.1 |    8.35 |      3.52 |  1.73 |  9.42 |
|   4 KiB |     18.2 | **23.3** |      23.2 |  14.7 |  9.96 |    8.25 |      3.47 |  1.74 |  9.38 |

![mbo/hash 128-bit latency, AMD Ryzen 9 9950X 16-Core Processor · Linux · x86_64 · 10-core · clang-22 · 2b195ec9](measurements/charts/linux-x86-64-amd-ryzen-9-9950x-16-core-processor_clang-22_latency128.svg)

#### 128-bit latency (ns/hash at exact length, mean of the 3 best of 9 reps; native-128 only; lower is better)

| Length |     jumbo |     xxh3 | murmur3 |
| -----: | --------: | -------: | ------: |
|    1 B |  **2.24** |     2.33 |    3.05 |
|    3 B |      2.36 | **2.33** |    3.05 |
|    5 B |      2.18 | **1.95** |    2.19 |
|    7 B |      2.17 | **1.95** |    2.19 |
|    8 B |      2.19 | **1.95** |    2.19 |
|   11 B |  **2.15** |     2.33 |   13.67 |
|   15 B |  **2.15** |     2.33 |    2.62 |
|   16 B |  **2.15** |     2.33 |    2.94 |
|   19 B |  **2.65** |     2.93 |   14.32 |
|   22 B |  **2.65** |     2.93 |    3.54 |
|   27 B |  **2.66** |     2.94 |    4.64 |
|   32 B |  **2.66** |     2.93 |    4.09 |
|   38 B |  **3.21** |     3.83 |    4.64 |
|   47 B |  **3.21** |     3.82 |    5.17 |
|   48 B |  **3.21** |     3.82 |    5.16 |
|   63 B |  **3.82** |     3.82 |    6.37 |
|   64 B |      4.36 | **3.82** |    6.51 |
|  127 B |      6.08 | **5.77** |   11.24 |
|  128 B |  **5.26** |     5.77 |   11.51 |
|  256 B |  **7.21** |    25.77 |   21.04 |
|  1 KiB | **20.75** |    37.85 |   80.04 |
|  4 KiB | **77.35** |    119.7 |   316.1 |

![mbo/hash 128-bit throughput (Short), AMD Ryzen 9 9950X 16-Core Processor · Linux · x86_64 · 10-core · clang-22 · 2b195ec9](measurements/charts/linux-x86-64-amd-ryzen-9-9950x-16-core-processor_clang-22_throughput128_Short.svg)

#### 128-bit throughput, Short lengths (GiB/s over lengths <= max, mean of the 3 best of 9 reps; higher is better)

| max len |    jumbo |     xxh3 | murmur3 |
| ------: | -------: | -------: | ------: |
|     8 B |     1.46 | **1.57** |    1.26 |
|    12 B | **2.61** |     2.59 |    2.02 |
|    16 B | **3.76** |     3.60 |    2.84 |
|    23 B | **4.60** |     4.33 |    3.33 |
|    31 B | **5.56** |     5.21 |    3.93 |
|    38 B | **5.49** |     5.12 |    3.86 |
|    53 B | **6.06** |     5.65 |    4.21 |
|    80 B | **6.06** |     5.65 |    4.21 |
|   128 B | **6.05** |     5.64 |    4.18 |

![mbo/hash 128-bit throughput (Web), AMD Ryzen 9 9950X 16-Core Processor · Linux · x86_64 · 10-core · clang-22 · 2b195ec9](measurements/charts/linux-x86-64-amd-ryzen-9-9950x-16-core-processor_clang-22_throughput128_Web.svg)

#### 128-bit throughput, Web lengths (GiB/s over lengths <= max, mean of the 3 best of 9 reps; higher is better)

| max len |    jumbo | xxh3 | murmur3 |
| ------: | -------: | ---: | ------: |
|    15 B | **2.98** | 2.96 |    2.35 |
|    28 B | **5.09** | 4.82 |    3.59 |
|    45 B | **7.83** | 7.08 |    5.12 |
|    75 B | **9.94** | 9.14 |    6.19 |
|   120 B | **11.5** | 10.8 |    6.85 |
|   220 B | **12.7** | 11.7 |    7.32 |
|   512 B | **14.0** | 11.6 |    7.68 |
|   2 KiB | **16.5** | 12.8 |    8.30 |
|   4 KiB | **16.2** | 12.5 |    8.19 |

### Apple M5 Pro · MacOS · arm64 · 18-core · clang-21 · 2b195ec9

<!-- Apple M5 Pro · MacOS · arm64 · 18-core · clang-21 · 2b195ec9; mean of the 3 best of 9 reps -->

![mbo/hash 64-bit latency, Apple M5 Pro · MacOS · arm64 · 18-core · clang-21 · 2b195ec9](measurements/charts/macos-arm64-apple-m5-pro_clang-21_latency64.svg)

#### 64-bit latency (ns/hash at exact length, mean of the 3 best of 9 reps; lower is better)

| Length | mumbo |    fambo | rapidhash |     xxh3 | xxh64 | murmur3 | siphash24 |    fnv1a |    dumbo |
| -----: | ----: | -------: | --------: | -------: | ----: | ------: | --------: | -------: | -------: |
|    1 B |  3.16 |     3.22 |      3.07 |     2.92 |  3.14 |    4.65 |     11.17 | **0.73** |     2.31 |
|    3 B |  3.63 |     3.66 |      3.16 |     3.02 |  4.41 |    5.13 |     10.23 | **1.39** |     2.60 |
|    5 B |  3.58 |     3.43 |      2.91 |     2.89 |  3.64 |    5.02 |     11.03 | **2.30** |     2.61 |
|    7 B |  3.52 |     3.30 |      2.92 |     2.71 |  4.71 |    5.09 |     11.14 |     3.32 | **2.67** |
|    8 B |  3.08 |     3.18 |      2.75 |     2.86 |  3.81 |    5.37 |     14.22 |     4.00 | **2.67** |
|   11 B |  3.06 |     3.07 |  **2.67** |     3.01 |  5.14 |    5.97 |     14.61 |     5.95 |     3.34 |
|   15 B |  3.19 |     3.22 |  **2.79** |     2.92 |  5.97 |    6.06 |     15.04 |     8.83 |     3.19 |
|   16 B |  3.08 |     3.19 |      2.89 | **2.86** |  4.31 |    6.37 |     19.64 |     9.53 |     3.15 |
|   19 B |  4.42 |     3.89 |  **3.36** |     3.95 |  6.73 |    7.67 |     20.11 |    11.36 |     4.14 |
|   22 B |  4.40 |     3.59 |  **3.14** |     4.13 |  6.27 |    7.76 |     18.61 |    13.71 |     4.02 |
|   27 B |  4.33 |     3.72 |  **3.34** |     4.21 |  7.68 |    8.36 |     25.33 |    17.73 |     4.72 |
|   32 B |  4.51 |     3.73 |  **3.30** |     4.08 |  8.00 |    8.62 |     29.45 |    22.84 |     4.96 |
|   38 B |  5.02 |     4.29 |  **4.09** |     6.61 | 11.78 |   10.09 |     27.02 |    27.88 |     5.92 |
|   47 B |  5.19 |     4.66 |  **3.87** |     6.43 | 12.81 |   10.66 |     34.25 |    43.32 |     6.64 |
|   48 B |  5.29 |     4.79 |  **4.04** |     6.14 | 10.83 |   10.94 |     38.81 |    44.93 |     6.96 |
|   63 B |  6.23 |     5.39 |  **4.72** |     6.78 | 16.51 |   13.33 |     41.45 |    61.64 |     9.17 |
|   64 B |  5.77 |     5.52 |  **4.49** |     6.11 | 10.65 |   14.45 |     48.67 |    60.42 |     9.27 |
|  127 B | 10.18 |     8.07 |  **7.38** |    10.65 | 21.99 |   24.33 |     80.25 |    159.3 |    20.03 |
|  128 B | 11.09 | **7.49** |      7.78 |    10.79 | 15.26 |   24.83 |     90.07 |    159.9 |    19.50 |
|  256 B | 14.32 |    12.93 | **12.41** |    50.17 | 24.57 |   49.78 |     169.5 |    366.3 |    46.72 |
|  1 KiB | 39.01 |    42.43 | **36.75** |    97.07 | 81.70 |   204.9 |     648.4 |     1596 |    253.7 |
|  4 KiB | 136.5 |    166.8 | **129.6** |    285.6 | 297.9 |   823.6 |      2572 |     6575 |     1095 |

![mbo/hash 64-bit throughput (Short), Apple M5 Pro · MacOS · arm64 · 18-core · clang-21 · 2b195ec9](measurements/charts/macos-arm64-apple-m5-pro_clang-21_throughput64_Short.svg)

#### 64-bit throughput, Short lengths (GiB/s over lengths <= max, mean of the 3 best of 9 reps; higher is better)

| max len | mumbo |    fambo | rapidhash | xxh3 | xxh64 | murmur3 | siphash24 |    fnv1a |    dumbo |
| ------: | ----: | -------: | --------: | ---: | ----: | ------: | --------: | -------: | -------: |
|     8 B |  0.68 |     0.71 |      0.52 | 0.62 |  0.68 |    0.41 |      0.29 | **1.14** |     1.06 |
|    12 B |  1.26 |     1.36 |      1.02 | 1.39 |  1.10 |    0.70 |      0.45 |     1.13 | **1.63** |
|    16 B |  1.90 |     1.95 |      1.73 | 1.91 |  1.46 |    1.33 |      0.64 |     1.04 | **2.37** |
|    23 B |  2.28 |     2.49 |      2.49 | 2.40 |  1.74 |    1.62 |      0.73 |     1.02 | **2.75** |
|    31 B |  2.72 |     3.11 |  **3.13** | 2.95 |  2.03 |    1.83 |      0.79 |     0.99 |     3.12 |
|    38 B |  2.65 | **3.13** |      3.10 | 2.87 |  2.02 |    1.82 |      0.81 |     0.95 |     2.93 |
|    53 B |  2.95 | **3.39** |      3.32 | 3.11 |  2.15 |    1.90 |      0.87 |     0.95 |     3.13 |
|    80 B |  2.93 | **3.41** |      3.36 | 3.18 |  2.18 |    1.91 |      0.93 |     0.94 |     3.24 |
|   128 B |  2.89 | **3.41** |      3.37 | 3.16 |  2.20 |    1.96 |      0.83 |     0.95 |     3.13 |

![mbo/hash 64-bit throughput (Web), Apple M5 Pro · MacOS · arm64 · 18-core · clang-21 · 2b195ec9](measurements/charts/macos-arm64-apple-m5-pro_clang-21_throughput64_Web.svg)

#### 64-bit throughput, Web lengths (GiB/s over lengths <= max, mean of the 3 best of 9 reps; higher is better)

| max len | mumbo |    fambo | rapidhash | xxh3 | xxh64 | murmur3 | siphash24 | fnv1a |    dumbo |
| ------: | ----: | -------: | --------: | ---: | ----: | ------: | --------: | ----: | -------: |
|    15 B |  1.43 |     1.57 |      1.08 | 1.55 |  1.17 |    0.93 |      0.57 |  1.23 | **1.84** |
|    28 B |  2.41 |     2.74 |  **2.80** | 2.57 |  1.93 |    1.69 |      0.75 |  0.94 |     2.74 |
|    45 B |  3.95 |     4.28 |  **4.29** | 3.78 |  2.56 |    2.54 |      0.98 |  0.87 |     3.91 |
|    75 B |  5.21 | **5.73** |      4.90 | 4.75 |  3.03 |    3.12 |      1.13 |  0.85 |     4.46 |
|   120 B |  6.02 | **6.47** |      6.20 | 5.34 |  3.37 |    3.30 |      1.17 |  0.78 |     4.68 |
|   220 B |  6.68 | **7.17** |      6.75 | 5.95 |  3.83 |    3.62 |      1.27 |  0.79 |     4.79 |
|   512 B |  6.96 | **7.88** |      7.33 | 5.75 |  3.82 |    3.63 |      1.28 |  0.73 |     4.04 |
|   2 KiB |  8.08 | **9.11** |      8.78 | 6.20 |  4.89 |    3.68 |      1.26 |  0.70 |     4.16 |
|   4 KiB |  8.01 |     8.69 |  **8.81** | 6.18 |  4.58 |    3.51 |      1.24 |  0.70 |     4.13 |

![mbo/hash 128-bit latency, Apple M5 Pro · MacOS · arm64 · 18-core · clang-21 · 2b195ec9](measurements/charts/macos-arm64-apple-m5-pro_clang-21_latency128.svg)

#### 128-bit latency (ns/hash at exact length, mean of the 3 best of 9 reps; native-128 only; lower is better)

| Length |     jumbo |      xxh3 | murmur3 |
| -----: | --------: | --------: | ------: |
|    1 B |      5.18 |  **3.78** |    4.68 |
|    3 B |      5.55 |  **4.07** |    5.12 |
|    5 B |      5.08 |  **3.69** |    5.27 |
|    7 B |      4.94 |  **3.88** |    5.24 |
|    8 B |      4.96 |  **3.38** |    5.02 |
|   11 B |      4.92 |  **4.62** |    6.22 |
|   15 B |  **4.73** |      4.89 |    5.61 |
|   16 B |      4.98 |  **4.67** |    6.54 |
|   19 B |      6.27 |  **6.04** |    7.18 |
|   22 B |      6.38 |  **5.72** |    7.46 |
|   27 B |      6.35 |  **5.93** |    8.91 |
|   32 B |      6.13 |  **5.64** |    8.62 |
|   38 B |  **7.49** |      7.87 |    9.77 |
|   47 B |  **7.39** |      8.22 |   10.89 |
|   48 B |  **7.12** |      8.18 |   11.47 |
|   63 B |      8.92 |  **8.86** |   13.28 |
|   64 B |      9.66 |  **8.61** |   13.72 |
|  127 B |     13.89 | **13.29** |   22.90 |
|  128 B | **12.19** |     13.77 |   25.12 |
|  256 B | **16.80** |     49.84 |   49.17 |
|  1 KiB | **47.17** |     103.3 |   204.2 |
|  4 KiB | **173.0** |     288.6 |   825.8 |

![mbo/hash 128-bit throughput (Short), Apple M5 Pro · MacOS · arm64 · 18-core · clang-21 · 2b195ec9](measurements/charts/macos-arm64-apple-m5-pro_clang-21_throughput128_Short.svg)

#### 128-bit throughput, Short lengths (GiB/s over lengths <= max, mean of the 3 best of 9 reps; higher is better)

| max len |    jumbo |     xxh3 | murmur3 |
| ------: | -------: | -------: | ------: |
|     8 B |     0.52 | **0.56** |    0.41 |
|    12 B |     0.97 | **1.20** |    0.69 |
|    16 B |     1.34 | **1.52** |    1.34 |
|    23 B |     1.89 | **1.90** |    1.56 |
|    31 B | **2.37** |     2.24 |    1.90 |
|    38 B | **2.23** |     2.20 |    1.76 |
|    53 B |     2.42 | **2.45** |    1.96 |
|    80 B |     2.47 | **2.56** |    1.92 |
|   128 B |     2.46 | **2.47** |    1.94 |

![mbo/hash 128-bit throughput (Web), Apple M5 Pro · MacOS · arm64 · 18-core · clang-21 · 2b195ec9](measurements/charts/macos-arm64-apple-m5-pro_clang-21_throughput128_Web.svg)

#### 128-bit throughput, Web lengths (GiB/s over lengths <= max, mean of the 3 best of 9 reps; higher is better)

| max len |    jumbo |     xxh3 | murmur3 |
| ------: | -------: | -------: | ------: |
|    15 B |     1.11 | **1.36** |    0.99 |
|    28 B |     2.05 | **2.11** |    1.66 |
|    45 B | **3.14** |     2.99 |    2.60 |
|    75 B | **4.16** |     3.73 |    3.08 |
|   120 B | **4.70** |     4.45 |    3.45 |
|   220 B | **4.82** |     4.59 |    3.45 |
|   512 B | **5.68** |     4.70 |    3.69 |
|   2 KiB | **6.40** |     5.54 |    3.64 |
|   4 KiB | **6.62** |     5.22 |    3.67 |

<!-- END mbo/hash benchmark results -->

### Reading the results

Exact numbers are per machine above; the pattern holds across arm64/clang and
x86_64/gcc. In **latency** (exact length, ns), `fnv1a` is quickest on 1-3 byte
keys and `xxh3` across the small-to-mid range, with `mumbo` and `rapidhash` close
behind; `mumbo` gives up a little on the 17-64 byte keys - the cost of the extra
finalizer that earns its clean SMHasher3 pass - and `siphash` trails throughout,
the price of being a keyed PRF (Pseudo-Random Function, see
[SipHash: a fast short-input PRF](https://cr.yp.to/siphash/siphash-20120918.pdf)).
In **throughput** (a realistic bounded mix, GiB/s), `rapidhash` leads as the
upper bound grows into bulk with `mumbo` close behind, `dumbo` is strong on the
short (identifier) mix but falls off on the long (web) one, and `fnv1a` and
`siphash` trail on the larger mixes. For 128-bit output, `xxh3` edges `jumbo` on
latency, but `jumbo` is the only native 128-bit hash here that passes SMHasher3
clean.

## Quality: SMHasher3

[SMHasher3](https://gitlab.com/fwojcik/smhasher3) is the research-grade hash
test battery; passing it is the community bar for a production-quality
general-purpose hash. Results below are **our own measurements**, regenerated
from retained complete-run logs. The [Tembo report](measurements/tembo_quality_20261229.md)
records the current configuration matrix; Methodology describes the original measurement setup.

### Results

<!-- BEGIN SMHasher3 results (generated by `hash_benchmark_report.py quality`; DO NOT EDIT) -->

| Algorithm    | Bits | Role in mbo/hash          | SMHasher3 result | Failures                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| ------------ | ---: | ------------------------- | ---------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `dumbo`      |   64 | `hash.h` (compact MUM)    | **PASS**         | none                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| `fambo`      |   64 | fast (64)                 | **PASS**         | none                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| `fnv1a`      |   64 | `hash.h`                  | 7/186            | Avalanche [3, 4, 5, 6, 7, 8, 9, 10, 12, 16, 20, 64, 128], BIC [3, 8, 11, 15], Zeroes [], Cyclic [4 cycles of 3 bytes, 4 cycles of 4 bytes, 4 cycles of 5 bytes, 4 cycles of 8 bytes, 8 cycles of 3 bytes, 8 cycles of 4 bytes, 8 cycles of 5 bytes, 8 cycles of 8 bytes, 12 cycles of 3 bytes, 12 cycles of 4 bytes, 12 cycles of 5 bytes, 12 cycles of 8 bytes, 16 cycles of 3 bytes, 16 cycles of 4 bytes, 16 cycles of 5 bytes, 16 cycles of 8 bytes], Sparse [6/2, 4/3, 4/4, 4/5, 3/6, 3/7, 3/8, 3/9, 3/10, 3/12, 3/14, 10/2, 20/3, 9/4, 5/9, 4/14, 4/16, 3/32, 3/48, 3/64, 3/96, 2/128, 2/256, 2/512, 2/1024, 2/1280], Permutation [4-bytes [3 low bits; LE], 4-bytes [3 low bits; BE], 4-bytes [3 high bits; LE], 4-bytes [3 high bits; BE], 4-bytes [3 high+low bits; LE], 4-bytes [3 high+low bits; BE], 4-bytes [0, low bit; LE], 4-bytes [0, low bit; BE], 4-bytes [0, high bit; LE], 4-bytes [0, high bit; BE], 8-bytes [0, low bit; LE], 8-bytes [0, low bit; BE], 8-bytes [0, high bit; LE], 8-bytes [0, high bit; BE]], Text [dictionary, numbers without commas, numbers with commas, FXXXXB, FBXXXX, XXXXFB, FooXXXXBar, FooBarXXXX, XXXXFooBar, FooooXXXXBaaar, FooooBaaarXXXX, XXXXFooooBaaar, FooooooXXXXBaaaaar, FooooooBaaaaarXXXX, XXXXFooooooBaaaaar, FooooooooXXXXBaaaaaaar, FooooooooBaaaaaaarXXXX, XXXXFooooooooBaaaaaaar, FooooooooooXXXXBaaaaaaaaar, FooooooooooBaaaaaaaaarXXXX, XXXXFooooooooooBaaaaaaaaar, Words alnum 1-4, Words alnum 5-8, Words alnum 1-16, Words alnum 1-32, Long alnum first 1968-2128, Long alnum last 1968-2128, Long alnum first 4016-4176, Long alnum last 4016-4176, Long alnum first 8112-8272, Long alnum last 8112-8272], TwoBytes [8, 1024, 2048, 4096], PerlinNoise [2], Bitflip [3, 4, 8], SeedZeroes [1280, 8448], SeedSparse [2, 3, 6, 15, 18, 31, 52, 80, 200, 1025], SeedBlockLen [8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31], SeedBlockOffset [0, 1, 2, 3, 4, 5], Seed [2, 3, 6, 15, 18, 31, 52, 80, 200, 1025], SeedAvalanche [4, 8, 16, 24, 32, 64, 128], SeedBIC [3, 8, 11, 15], SeedBitflip [3, 4, 8] |
| `mumbo`      |   64 | default (64/32/streaming) | **PASS**         | none                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| `rapidhash`  |   64 | extra (`hash_extra_cc`)   | **PASS**         | none                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| `siphash`    |   64 | `hash.h` (keyed PRF)      | **PASS**         | none                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| `xxh3`       |   64 | extra (`hash_extra_cc`)   | 166/188          | BIC [3, 8, 11], Sparse [20/3], PerlinNoise [2], Bitflip [8], SeedZeroes [1280, 8448], SeedSparse [2, 3], SeedBlockLen [8, 13, 14, 15, 16], SeedBlockOffset [0, 1, 2, 3, 4], SeedBIC [3, 8]                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| `xxh64`      |   64 | extra (`hash_extra_cc`)   | 181/188          | SeedBlockLen [15, 19, 21, 26, 29, 30], SeedBIC [8]                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| `jumbo`      |  128 | default (128)             | **PASS**         | none                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| `murmur3`    |  128 | `hash.h`                  | 123/188          | BIC [3], Zeroes [], Permutation [4-bytes [3 low bits; LE], 4-bytes [3 low bits; BE], 4-bytes [3 high bits; LE], 4-bytes [3 high bits; BE], 4-bytes [3 high+low bits; LE], 4-bytes [3 high+low bits; BE], 4-bytes [0, low bit; LE], 4-bytes [0, low bit; BE], 4-bytes [0, high bit; LE], 4-bytes [0, high bit; BE], 8-bytes [0, low bit; LE], 8-bytes [0, low bit; BE], 8-bytes [0, high bit; LE], 8-bytes [0, high bit; BE]], SeedZeroes [1280, 8448], SeedSparse [2, 3, 6, 15], SeedBlockLen [8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31], SeedBlockOffset [0, 1, 2, 3, 4, 5], Seed [2, 3, 6, 15], SeedAvalanche [4, 8], SeedBIC [3, 8, 11, 15], SeedBitflip [3, 4, 8]                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| `xxh3`       |  128 | extra (`hash_extra_cc`)   | 162/188          | BIC [3, 8, 15], Sparse [20/3], PerlinNoise [2], Bitflip [3, 4, 8], SeedZeroes [1280, 8448], SeedSparse [2, 3], SeedBlockLen [8, 12, 13, 14, 15, 16], SeedBlockOffset [0, 1, 2, 3, 4, 5], SeedBIC [3, 8]                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| `tembo_3_4`  |   64 | fast (64)                 | **PASS**         | none                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| `tembo_4_4`  |   64 | fast (64)                 | **PASS**         | none                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| `tembo_5_4`  |   64 | fast (64)                 | **PASS**         | none                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| `tembo_6_4`  |   64 | fast (64)                 | **PASS**         | none                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| `tembo_7_4`  |   64 | fast (64)                 | **PASS**         | none                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| `tembo_8_4`  |   64 | fast (64)                 | **PASS**         | none                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| `tembo_8_8`  |   64 | fast (64)                 | **PASS**         | none                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| `tembo_12_4` |   64 | fast (64)                 | **PASS**         | none                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| `tembo_12_8` |   64 | fast (64)                 | **PASS**         | none                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| `tembo_16_4` |   64 | fast (64)                 | **PASS**         | none                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| `tembo_16_8` |   64 | fast (64)                 | **PASS**         | none                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |

<!-- END SMHasher3 results -->

The `SMHasher3 result` column shows `PASS` when every test passes, otherwise the failing `passed/total` count (e.g. `7/186`).

Reading the results:

- SMHasher3 is substantially stricter than the original SMHasher: `xxh64` and
  `xxh3` pass the original battery, and most of their failures above are in
  the newer `Seed*` families (weak seed handling), which the original battery
  does not probe.
- `mumbo`, `rapidhash`, and `dumbo` are the clean 64-bit passes (two of the
  three in-house); `jumbo` (the mumbo family's native 128, "mumbo jumbo") is
  the only clean 128-bit result we have measured on this rig - every other
  tested 128-bit variant fails more of the battery than its 64-bit sibling,
  because the wider output gives the statistics more surface to catch bias and
  lane correlation on.
- Of the classics: `siphash` (a keyed PRF) is clean, as security designs must
  be; `murmur3` (2011) fails the modern battery broadly; and `fnv1a` - the
  algorithm family behind many `std::hash` implementations - passes 7 of 186
  tests. Numbers worth remembering when defaulting to `std::hash`.
- When build with `-march=znsver5` to enable `AVX-512` and any other instruction
  that may optimize the code on an AMD ZEN 5 CPU, the `mumbo/jumbo` and `dumbo`
  family actually performs incredibly well as can be seen in the first report
  set which was measured with `--config=clang` `--copt=-march=znver5`.
- The `mumbo/jumbo` family is thus the default in all forms. The extras remain
  available for canonical-value interop via `hash_extra.h` found in library
  target `//mbo/hash:hash_extra_cc`. That target carries the third-party
  [NOTICE](../../NOTICE).

### mumbo: the measured design iterations

Lineage first: the library's original hash was `dumbo` (originally named
`simple`; the legacy pre-0.13 `GetHash`, still shipped as `mbo::hash::dumbo`
and since redesigned into a compact MUM hash - its own iterations are below).
Its
intended replacement `mh` (never released) accumulated hardening rounds -
sparse-key collision fixes, seed hardening - but its SMHasher3 failure list
never fully cleared, and rapidhash held the default in the interim. The
lessons from that failure analysis fed a clean-sheet widening-multiply (MUM)
redesign under the working name `mh2`, which is where the measured iterations
below begin (v1-v3). On reaching 188/188 in both widths it was renamed
`mumbo` (MUM + mbo), `mh` was dropped entirely, and mumbo/jumbo took the
defaults; v4 landed with that rename.

`mumbo` reached the clean pass in four measured iterations (each step:
benchmark plus both SMHasher3 batteries):

1. v1 (175/188): MUM core with unrolled small-key loads. All failures in
   sparse/short-key families - the finalizer folded the widening product
   early and then multiplied against a constant, leaking quasi-linear deltas.
2. v2 (177/188): the finalizer keeps BOTH product halves and mixes them
   against each other. Remaining failures: for <= 8-byte keys the data sat in
   only one product operand, so permuted keys correlate pairwise through the
   shared seed operand.
3. v3 (188/188 both widths): data loads into both product operands (products
   quadratic in the data), the length folded into the seed, distinct
   bulk-chain initializers.
4. v4 (re-verified PASS 188/188 in both widths): the length moved from the
   seed into
   the finalizer's product operands - equally protective, but known only at
   finalize, which is what makes streaming possible; the 128-bit lane seeds
   derive from secret pairs distinct from the 64-bit chain, so no lane ever
   equals the 64-bit hash. The table above reflects the latest completed
   batteries.
5. v5 (188/188 both widths, mbo version 0.14.0): Retains the exact mathematical
   topology of v4 but restructures the runtime execution layer. The sequential
   loops are unrolled and interleaved. This maximizes instruction-level
   parallelism (ILP) and resolves hardware pipeline execution stalls without
   altering the underlying hash values. Unfortunately even in 2026 the algorithm
   uses more registers than compilers can use for full ILP, so either a redesign
   or altogether new algorithm is needed.

### fambo: the fast mumbo

The issue with `mumbo` is that its concrete implementation needs too many CPU
registers and thus ILP does not work out as expected. This is due to its use of
8 lanes. But together with its finalization it has a very good distribution. So
in order to develop a faster algorithm we need to sacrifice some of the `mumbo`
advantages. So `fambo` is derived from `mumbo` with the primary difference being
its restriction to 4 lanes.

- **The Architecture: 8 Lanes vs. 4 Lanes**

  - **mumbo (The High-Quality Heavyweight)**: Natively relies on an 8-lane parallel bulk ingestion tier (a 128-byte window). While this provides exceptional diffusion and statistical guarantees, it demands more architectural registers than a standard x86-64 or ARM64 CPU can comfortably provide without spilling state to the stack (rsp/rbp thrashing). This register starvation effectively stalls the CPU's out-of-order execution engine, limiting the real-world instruction-level parallelism (ILP) you can achieve. The best measured algorithm in the mid/long term
    usually is `rapidhash` which uses 7 lanes. Conventional wisdom suggests that this is not optimal in many ways (due to
    compute-engine layout in concrete CPU architectures) and that it should be possible to take advantage of AVX registers
    and heavy register renaming capabilities. Nonetheless, empirically `rapidhash` demonstrates 7 as a sweet spot.

  - **fambo (The Lean Speed Demon)**: In the first generation `fambo` intentionally scales the core loop tier down to 4 completely independent lanes, shrinking the bulk window to 64 bytes. This matches standard CPU L1 cache line boundaries perfectly and frees up critical hardware registers. Combined with an explicit read-before-write temporary variable layout, it gives the compiler full clearance to schedule all four Mul128Fold64 pipelines concurrently, maximizing ILP and matching the throughput of ultra-fast hashes like `rapidhash`. However, measurement shows that after 1 KiB of input both `numbo` and `rapidhash` win. Presumably this is the switch from L1 to L2 cache where data fetching takes longer and the higher parallelism wins out. Below 1 KiB `fambo` 1st gen sits between the two, and for some sizes is outright slower anyway. This indicates that a flexible and compile-time-configurable approach is needed.

  - **tail if-ladder and small finalizer**: At the end of the block we have at most one byte less than the block size to process. And have at least the tiny size (16 bytes) to process. So we can use an if-ladder (block count - 1)
    before the final read (backtracked using remaining length). And finally we do an actual finalizer that uses the remainder (instead of size, after bulk processing).

  - **further potential**: While 4 lanes provably allow for full ILP, it remains to be proven what maximum
    lane count is that modern CPUs can handle (4, 5, 6, or 7). However, this is a compromise:
    - More lanes in the bulk block, means faster bulk processing.
    - More lanes also have the potential for slower processing of the non-tiny, non-bulk range `[17, N * 64]`.
    - More lanes likely mean fewer mix-in constants can be used (otherwise they would constantly need to be fetched from L1 cache).

- **The Finalization & Distribution Trade-off**

  - **Quality Matrix**: mumbo uses a strict, multi-multiply finalizer tree that mixes both halves of widening 128-bit products back against each other. This heavy mathematical overhead ensures it easily passes 188/188 tests in the SMHasher3 battery, making it highly resilient against worst-case, sparse, or structured data distributions.

  - **Streamlined Finalization**: fambo optimizes the latency of small keys (≤16 bytes) by dropping to a streamlined, high-efficiency mixing step. While its raw speed is dramatically higher, early iterations risked structural symmetry issues (like the Sanity and Zeroes failures in SMHasher3). By isolating seed transformations from length injection and isolating lane variables using distinct secret primes, fambo maintains its hardware-sympathetic speed edge without dropping its guard on distribution quality.

- **Bottom Line**

  | Metric / Feature  | mumbo                                | fambo                                |
  | ----------------- | ------------------------------------ | ------------------------------------ |
  | Bulk Window Size  | 128 Bytes                            | 64 Bytes                             |
  | Register Pressure | High (Potential stack spilling)      | Low (Pure register execution)        |
  | ILP Efficiency    | Restricted by register availability  | Maximum (Concurrent lane dispatch)   |
  | Small Key Latency | Higher cycle overhead                | Ultra-low cycle overhead             |
  | Primary Target    | General-purpose safety & strict maps | Hot execution paths & data pipelines |

### dumbo: the measured design iterations

`dumbo` was rebuilt from the legacy hash the same measured way (each step:
both benchmarks plus the SMHasher3 battery). It stays deliberately minimal
next to `mumbo` - ONE 64-bit accumulator, ONE 8-byte word folded per step, no
small-key switch, no parallel lanes, no streaming, and no 128-bit form - so it
reads as the compact MUM hash rather than a second tuned one:

1. legacy (40/188): the original `simple` hash. Silly constants (multiply by
   `6571`, add `17`/`193`, a `104729` tail) and a multi-op per-4-byte step
   (two small multiplies, two shifts, an add, two XORs). Barely diffused - it
   failed nearly every family - and slow (the op soup, four bytes at a time).
2. v1 (132/188, ~2-3x faster than legacy): nothing-up-my-sleeve constants
   (golden ratio, sqrt-prime fractions) and a clean single step over 8-byte
   words - `hash = (hash ^ word) * kConst; hash ^= hash >> 29` - then `fmix64`.
   The gross failures cleared, but it caps here: a **constant** multiplier is
   linear, so the collision and distribution families stay red no matter how
   good the constant is. (It also exposed a length-fold bug: folding length at
   init let a single low input bit cancel a length delta -
   `(kInit+16)^4 == kInit+12` - colliding 1-bit keys with all-zero keys; the
   length now folds in at the end, after every bit is diffused.)
3. v2 (186/188): the step becomes the MUM primitive
   `Mul128Fold64(word ^ kWord, state ^ kState)` - the widening multiply with
   **both operands state/data dependent**, so the product is quadratic (mumbo's
   mixing, single-lane). That clears every avalanche, distribution, keyset and
   full-width collision family. The two residual failures are both in
   `SeedZeroes`: dumbo is single-lane, so for zero-data keys the seed (folded
   only at init) enters the finalizer weakly mixed and shows marginal low-bit
   collisions.
4. v3 (188/188, shipped): the finalizer becomes a two-multiply widening
   avalanche (keep BOTH halves of the first product, multiply them together)
   with the **seed injected directly into a product operand**, not only at
   init. That makes the output quadratic in the seed even for zero-data keys,
   clearing the last two `SeedZeroes` windows. A single fold measured against a
   seeded 8-lane merge is what lets mumbo pass with its finalizer; dumbo, being
   single-lane, needs the seed at finalize instead. Clean 188/188, and dumbo
   now has strong (not merely reactive) avalanche. Cost: the two widening
   multiplies are ~0.15-0.35 ns slower on tiny keys than v2's `fmix64`, still
   the fastest hash here at 7-8 B.

### Methodology (reproduction)

- SMHasher3 @ gitlab.com/fwojcik/smhasher3, commit `6ab4343` (2026-03-26),
  built with gcc 13 in a linux/arm64 container, `-march=armv8-a+crc` (two build fixes
  needed: a missing `<cstdlib>` include in `lib/AEStest.cpp`, and replacing
  `-march=native` in CMakeLists.txt, which emits SHA3 `eor3` instructions the
  container toolchain rejects).
- `rapidhash`, `XXH3-64`, `XXH-64`, `XXH3-128`, `FNV-1a-64`,
  `MurmurHash3-128`, and `SipHash-2-4` are SMHasher3's built-in
  registrations of the same reference algorithms our headers transcribe
  (transcriptions are vector- and differential-verified equal, so the results
  transfer; the built-in `XXH3-128` ran its NEON implementation on this rig,
  which produces the identical canonical values).
- The in-house `mumbo-64`/`jumbo-128` and `dumbo-64` are registered by
  `mbo/hash/measurements/smhasher3/mbohash.cpp`, which `#include`s the ACTUAL
  `mbo/hash` headers (so the real implementation is verified, not a
  transcription). `mbo/hash/measurements/build_smhasher3.sh` clones SMHasher3,
  applies the fixes above, installs the plugin + headers, and builds it (the
  plugin uses the mbo C++23 baseline). Reproduce all of it with that one script.
- Full default battery per hash: `./SMHasher3 <name>` (~12 minutes each).
  Full logs are not committed; regenerate as above. Last run (2026-07): all
  three in-house hashes clean - `mumbo-64`/`jumbo-128` and `dumbo-64` PASS
  188 / 188.
- To produce measurements on another machine (or refresh a machine's numbers),
  run the tooling from the repo root (full per-machine and publish steps in
  [`measurements/README.md`](measurements/README.md)):

  ```sh
  # On the new machine: one perf sweep + the SMHasher3 battery, packed into a
  # per-machine Git-LFS bundle whose path the script prints.
  mbo/hash/measurements/run_measurements.py --config clang --jobs 4
  git add mbo/hash/measurements/data/<bundle>.tgz
  git lfs push origin HEAD && git push

  # Re-render this README from the chosen bundles, then refresh the SMHasher3
  # Results table from the same bundle's measured data.
  mbo/hash/measurements/hash_benchmark_report.py publish --bundles data/<bundle>.tgz ...
  git add mbo/hash/README.md mbo/hash/measurements/charts
  ```
