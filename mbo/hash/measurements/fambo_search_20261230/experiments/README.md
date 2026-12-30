# Candidate experiment evidence

These development records support the decisions in [DESIGN.md](../DESIGN.md). They are
screening evidence, not the final comparison dataset. The final [captures](../captures/)
and [qualification](../quality/) qualify the four named implementations in the report.

| Files                                    | Contents                                                                                                       |
| ---------------------------------------- | -------------------------------------------------------------------------------------------------------------- |
| `canonical*-summary.json.xz`             | Three-repetition typed benchmark screening summaries, identified by stage and compiler.                        |
| `canonical*-linux-*.json.xz`             | Raw late-stage Linux typed screening observations.                                                             |
| `canonical9-*.json.partNN.xz`            | Ordered compressed fragments of the larger rejected-stage raw JSON; concatenate decompressed parts to restore. |
| `index.json`                             | SHA-256 and size of every archived evidence file.                                                              |
| `late-sources.tar.xz`                    | Exact later candidate headers, benchmark sources, manifests, generator scripts, and differential probes.       |
| `parts.json`                             | Ordered fragment names and the SHA-256 of each reconstructed raw JSON.                                         |
| `quality-*.tar.xz`                       | Source-only quality registrations, full/focused logs, verification values, commands, scores, and provenance.   |
| `smhasher-local-build.patch`             | Local harness build adaptations relative to the pinned SMHasher3 revision; no statistical-test changes.        |
| `stage1-sources.tar.xz` .. `stage6-*.xz` | Exact earlier headers, manifests, and harness sources.                                                         |
| `stage*-*.jsonl.xz`                      | Earlier indirect-function screening observations.                                                              |

## Stage mapping

| Stage          | Experiment scope                                                                                         | Selection status                                                                            |
| -------------- | -------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------- |
| 1              | Short packing, constant reuse, serial/parallel medium paths, lane counts.                                | Exploratory; focused failures include SeedZeroes.                                           |
| 2              | Explicit initialization/reduction, constant windows, lane/unroll grid.                                   | Output-preserving GCC code-generation improvement retained.                                 |
| 3              | Balanced small/medium finalization and length placement.                                                 | One serial candidate reaches 188/188; a cheaper focused survivor subsequently fails Sparse. |
| 4              | Explicit window updates and larger lane counts.                                                          | Used to identify outlined step lambdas and compare kernel layout.                           |
| 5              | Fambo packing, reduced short-path constants, six/seven lanes.                                            | Four full 188/188 variants; superseded in final candidate selection.                        |
| 6 and `final2` | Parallel medium prefix with/without medium length injection; consolidated development header.            | Length-enabled choices pass 188/188; disabled choices fail 186/188 or 187/188.              |
| 8              | Fully inlined kernels and extended 80..192-byte parallel medium cutoffs.                                 | Larger medium cutoffs not selected for M5 performance.                                      |
| 9              | Medium left tags/common right operand, length/init placement, four/eight constants, unroll factors.      | All four full-tested finalists fail TwoBytes at 48 bytes, 187/188. Reject.                  |
| 10             | Product-half elimination and feed-forward rotations.                                                     | No M5 performance improvement; some Avalanche failures. No claim of complete qualification. |
| 11             | Distinct medium right salts, addition reduction, odd RHS scaling, original total length at finalization. | Four selected exact configurations pass 188/188; mapped to the final names in DESIGN.md.    |

`quality-final2` is an earlier qualified family. Its scores do not qualify a later implementation.
`quality-stage11` records the selected prototypes; `../quality` repeats the complete battery using
the actual packaged header and names. Both-endian fingerprints match for each selected pair.

## Inspecting records

```sh
xz -dc stage3-macos.jsonl.xz
xz -dc canonical9-linux-gcc.json.part*.xz > /tmp/canonical9-linux-gcc.json
tar tf quality-stage9.tar.xz
tar xf quality-stage9.tar.xz -C /tmp/quality-stage9
```

Create the extraction directory first. `parts.json` verifies reconstruction without relying on
JSON formatting. Archives contain source and evidence, never compiled libraries, objects, or
executables. Source-only snapshots exclude research narrative documents. Paths and compiler
versions in logs describe the machines used; reproducing a historical screen requires adjusting
those paths to the local checkout and cached tools.
