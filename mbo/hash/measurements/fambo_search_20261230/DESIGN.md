# Fambo/Tembo candidate design

Four development candidates implement fixed, portable 64-bit algorithms. Each has complete
188/188 SMHasher3 qualification. They provide `constexpr GetHash64(string_view, uint64_t)` and
satisfy `IsHashAlgorithm`. They do not change the released `fambo::Algorithm`, hash defaults,
output values, or frozen-container hashes.

The [generated candidate report](../fambo_search_20261230.md) contains the full size sweep,
qualification fingerprints, charts, and reproduction data. Selection uses one fixed candidate
across all lengths. Different lane counts produce different hashes; CPU-dependent selection
is not an output-preserving backend.

## Components

`MUM(a,b)` denotes the XOR of the low and high halves of the unsigned 128-bit product.
`S[i]` denotes the existing documented table in `hash_tembo.h`; the implementation references
that table directly. All arithmetic wraps modulo 2^64.

| Component        | Selected behavior                                                                                                                               |
| ---------------- | ----------------------------------------------------------------------------------------------------------------------------------------------- |
| Bulk mixing      | Six or seven independent Fambo/Tembo MUM recurrences, one per 16 input bytes. Four windows per loop iteration.                                  |
| Bulk reduction   | XOR the lane states once, after the bulk loop.                                                                                                  |
| Byte loading     | Existing little-endian, alignment-safe MBO `Load32`/`Load64`, including their constant-evaluation paths.                                        |
| Constants        | Existing square-root-derived MBO table. Each selected bulk lane has a different table entry; six/seven entries fit within the eight-entry cap.  |
| Finalization     | Existing Fambo two-product structure. Mix original total length into the first product's left operand; mix remaining length into the last fold. |
| Lane preparation | Initialize every lane with `seed ^ MUM(seed ^ S[0], S[1])`. Original length is supplied in finalization rather than repeated initial salts.     |
| Medium keys      | For 17..64 bytes, independently mix up to three prefix blocks, reduce them, then apply the two-product finalizer to the last 16 bytes.          |
| Short keys       | Preserve Fambo byte packing; use `S[0]` in the first product and `S[1]` in the last fold, reducing distinct short-path constants.               |
| Tail             | Above 64 bytes, retain Fambo's serial alternating-constant remainder chain.                                                                     |

Strict `remaining > window` bounds retain a nonempty remainder. The last 16 bytes may overlap
an earlier read. Pointer arithmetic uses `data + remaining - 16`, including after a bulk step;
converting that expression to `data + (remaining - 16)` would introduce unsigned underflow for
short remainders. Empty keys do not dereference the input pointer.

## Qualified configurations

All four use four-window unrolling, the same seed preparation, short path, finalization, and
original-length injection. The medium-prefix index is `j = 0, 1, 2`; prefix left secrets are
`S[2], S[3], S[1]`. `p` is the prepared seed.

| Type              | Bulk lanes | Medium right operand                        | Prefix reduction |
| ----------------- | ---------: | ------------------------------------------- | ---------------- |
| `FamboNext6`      |          6 | `word ^ p ^ salt[j]`, salts `0, S[0], S[3]` | XOR              |
| `FamboNext7`      |          7 | `word ^ p ^ salt[j]`, salts `0, S[0], S[3]` | XOR              |
| `FamboNext7Add`   |          7 | `word ^ p`; add `2*j` to the left operand   | Addition         |
| `FamboNext7Scale` |          7 | `(word ^ p) * (2*j+1)`                      | XOR              |

These are research names, not a versioned public API. The generic options in the development
header retain the experiment axes; other combinations are not qualified by these results.

## Considered optimizations

The source archives and screening summaries are indexed in [experiments](experiments/).
Complete qualification logs, including rejected variants, are retained in its quality archives.
A focused screen is never counted as 188/188. Screening timings select candidates for fresh
confirmation; they do not establish the final performance claim.

| Experiment                              | Reason to consider it                                                                      | Result and decision                                                                                                                         |
| --------------------------------------- | ------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------- |
| Constant-count and lane-count grid      | Balance independent dependency chains, constant setup, remainder length, and register use. | Swept four/eight constants and wider lane counts. Six/seven lanes retained for final confirmation; no universal lane-count claim.           |
| Dropping half of a final product        | Reduce multiplication dependency latency and instruction count.                            | High-only/low-only and feed-forward rotation variants showed no M5 gain; some failed Avalanche. Retain Fambo's two-product finalizer.       |
| Equivalent small loader                 | Share the 8..16-byte branch and reduce dispatch without changing packing.                  | Differential runtime and constant-evaluation checks passed. Retained; no change to which bytes tiny keys sample.                            |
| Explicit initialization and reduction   | Prevent GCC materializing arrays unnecessarily.                                            | Removed the observed seven-lane GCC code-generation regression while preserving values. Retained.                                           |
| Explicit window helpers                 | Keep the intended lane updates in the bulk loop.                                           | Eliminated outlined step lambdas in a twelve-lane experiment. Retained explicit helpers rather than assuming lambdas always inline.         |
| Extended parallel medium path           | Avoid a serial remainder chain for 80..192-byte keys.                                      | The tested larger cutoffs did not improve the M5 aggregate under matched entry conditions. Keep the cutoff at 64.                           |
| Final original-length injection         | Distinguish total lengths after bulk reduction without charging every lane.                | Retained before the first final product; all four exact final configurations qualify.                                                       |
| Four-window unrolling                   | Reduce loop control and expose scheduling freedom across successive windows.               | Retained for six/seven lanes; one/two/four-window transformations preserve lane recurrences when strict bounds are preserved.               |
| Initial length and lane salts           | Test length placement separately from seed preparation and repeated-table differentiation. | Final variants use distinct lane secrets and final original-length injection. Length-disabled medium variants failed 186/188 or 187/188.    |
| Left tags with shared RHS and XOR       | Distinguish parallel prefix blocks with cheap small additions.                             | All four selected experiments failed the complete battery: 187/188, TwoBytes at 48 bytes, two actual collisions in 73,360,440 keys. Reject. |
| Parallel medium prefixes                | Reduce the 17..64-byte critical path while preserving the Fambo finalizer structure.       | Distinct RHS salts, addition reduction, and odd RHS scaling all reach 188/188. Retain those exact configurations.                           |
| Removing seed preparation               | Save a folded multiply when the seed is not a compile-time constant.                       | Early small/medium variants failed SeedZeroes. Retain the existing independent seed preparation.                                            |
| Reusing short-path constants            | Reduce full-width constant materialization on AArch64.                                     | Use existing `S[0]` and `S[1]`; tiny packing and two-product structure retained. Selected configurations pass the full battery.             |
| Simplified balanced medium/final mixing | Reduce constant setup and dependent operations.                                            | A candidate passed focused tests and subsequently failed Sparse in the full battery. Reject that configuration.                             |
| Separate large kernel                   | Keep short-path register saves out of small-key calls.                                     | Useful entry-layout experiment; final candidates force their actual kernels inline. Preserve the experiment in the source archive.          |

For the rejected shared-RHS/XOR medium path, odd RHS scaling and addition reduction were tested
as separate alternatives. Their full results qualify only their recorded exact configurations;
this is not a general statement that an addition or odd multiplier fixes arbitrary hash designs.

## Qualification and portability

- Pin both SMHasher3 output-byte-order verification values before running the full battery.
- Build the plugin against the actual candidate header; do not transcribe the hash into the harness.
- Require all 188 tests, including TwoBytes, Sparse, Avalanche, Permutation, and SeedZeroes.
- Check constexpr/runtime agreement at every dispatch, lane-window, and unroll boundary.
- Check alignment copies and every input byte. Preserve fixed vectors for outputs.
- Differentially compare the packaged header to the four qualified prototypes: 2,097,664 cases,
  sixteen alignments, lengths 0..4096, eight seeds per case, plus constant evaluation.
- Confirm the same differential checksum with Mac Clang, Linux GCC, and Linux Clang.
- Keep unsigned arithmetic, endian-safe loads, and portable constant-evaluation multiplication.

SMHasher3 is a statistical quality battery, not a security proof. These remain noncryptographic
hash functions.

## Measurement protocol

- Use all 64 existing exact sizes, 1..4096 bytes, and the existing nine Short/nine Web bounds.
- Generate the same input strings for all algorithms in one executable.
- Escape input string metadata once before timing; retain `std::string` conversion inside each call.
- Measure generic `-O2`, CPU-targeted `-O2`, and an opaque runtime seed with value 5381 separately.
- Mixed throughput uses the benchmark's integer average bytes per key, identically for every
  algorithm; CPU time is per key.
- Run nine randomized repetitions; report mean fastest three CPU samples and mean highest three
  throughput samples. Also retain medians and coefficients of variation.
- Keep builds and quality tests separate from timings on each machine.
- Preserve raw results, exact compile/run commands, compiler/executable hashes, and source snapshots.
- Report losing ranges and near ties. Sampled-size geometric means are not application distributions.

A subsequent [comparison breakdown](COMPARISON.md) evaluates the qualified candidates against
other algorithms. Candidate construction and qualification are documented here independently.
