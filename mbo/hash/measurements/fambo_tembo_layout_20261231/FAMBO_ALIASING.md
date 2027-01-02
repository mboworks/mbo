# Fambo identity and alias design

Status: local design. The layout study is complete; the public identity and release default remain to be selected.

## Identity contract

- Canonical identifier: `fambo-YYYYMMDD`, with the date recorded when the output contract is established.
- C++ namespace: `mbo::hash::fambo_YYYYMMDD`; retain the existing `Algorithm` and `GetHash64` interface.
- C++ convenience namespace: `mbo::hash::fambo`, selected as an alias to one dated namespace.
- Optional Starlark exports: `hash.fambo_YYYYMMDD` and the selected `hash.fambo` function alias.
- A dated identity fixes 64-bit output values, byte ordering, seed interpretation and default-seed behavior.
- A different output contract requires a different identifier. Never replace an existing dated implementation.
- A same-day second incompatible contract needs a unique revision suffix; dates are not taken from the build clock.
- Output-preserving loop scheduling, inlining, loaders and CPU-specific backends retain the identifier.
- CPU-specific lane counts are different algorithms and cannot be selected behind one fixed identity.
- A separate bulk family, if retained, gets its own base name and dated identities.

Example when establishing the new general-purpose contract on 2026-12-31:

| Surface      | Fixed identity                         | Selected alias                |
| ------------ | -------------------------------------- | ----------------------------- |
| Algorithm ID | `fambo-20261231`                       | `fambo`                       |
| C++          | `mbo::hash::fambo_20261231::Algorithm` | `mbo::hash::fambo::Algorithm` |
| Starlark     | `hash.fambo_20261231`                  | `hash.fambo`                  |

The example date remains provisional until a contract is selected and frozen.

## Historical implementations

- Audit every distinct output contract previously exposed as Fambo, including changes in shared loaders.
- Record the establishing commit, first containing release, original date, default seed and known-answer vectors.
- Preserve distinct historical contracts under explicit dated identities.
- Do not assign today's date to an old contract merely because the versioned interface is introduced today.
- Initial audit anchors: introduction in `8547dda3a1` (2026-08-14), single-window change in `8505a42bc5`
  (2026-12-29), and output-preserving facade inlining in `c94323c7a2` (2026-12-30).
- These anchors require output comparison; a commit date alone does not establish a new output contract.
- Preserve the original constants for each identity, independently of future edits to the Tembo table.
- Freeze the explicit-seed function and document any historical difference between facade and namespace defaults.

## Build configuration

- One checked-in manifest lists supported identities, the release default, metadata and historical provenance.
- Release defaults are explicit. Updating the default is a reviewed source change.
- Accept only registered identities; reject unknown selections instead of falling back to another algorithm.
- Expose the resolved canonical identifier from the selected C++ and Starlark interfaces.
- Keep one alias selection across the build. Dated implementations can coexist without changing that selection.
- CMake interface: `MBO_FAMBO_VERSION=YYYYMMDD`, with the same supported values and release default as Bazel.
- Preserve constexpr evaluation and a zero-overhead C++ alias; do not add runtime algorithm dispatch.
- Preserve the existing library-wide default hash policy unless separately requested.

## Optional Starlark implementation

- Current `mbo/hash/hash.bzl` offers Dumbo, FNV-1a and Mumbo; it has no Fambo port.
- Add each supported dated Fambo implementation explicitly, then select `hash.fambo` as a function alias.
- Verify C++/Starlark agreement for explicit seeds, default seeds, empty input, binary byte lists,
  tiny inputs, unaligned-equivalent data and every dispatch/window boundary.
- Keep experimental implementation matrices in the standalone workspace. Normal CI covers only promoted implementations.
- Keep full SMHasher and exhaustive differential campaigns offline.
- BUILD-loading Starlark calls cannot read target build settings or resolve `select()` expressions.
- For one shared loading-time selection, use repository/module configuration to generate both the C++
  selection header and a Starlark configuration module.
- Analysis-time rules may instead read a build-setting provider and pass the selected identity explicitly.
- Avoid independently configured C++ and Starlark defaults.
- Reference: <https://bazel.build/configure/attributes#rules-compatibility>.

## Measurement and quality metadata

- Record both requested alias and resolved dated identity in new benchmark provenance.
- Bind quality results to the concrete identity, source snapshot, actual battery size and LE/BE fingerprints.
- A new output contract requires a complete actual-source 188/188 qualification before promotion.
- Output-preserving replacements require known-answer tests and cross-compiler differential evidence.
- Preserve original measurement archives. Resolve historical bare `fambo` records from their source provenance.
- Group dated Fambo identities together in the viewer; show the selected alias without confusing it with a new hash.
- Keep actual API and forced-inline controls distinct where their measured call shapes differ.

## Completed layout evidence

- The [layout study](README.md) separates medium dispatch from bulk unrolling on M5 and Zen5.
- FamboNext6 has the lowest balanced CPU in both the primary and independent repeat comparisons.
- One-window scheduling improves GCC while retaining the six-lane identity; four windows retain the stronger M5 balance.
- Five-lane Fambo passes the full actual-source 188/188 battery with both loop layouts, but has no balanced CPU advantage.
- Tembo's facade annotation removes an outlined call while preserving values. Pack-based kernels and additional unrolling
  do not show a consistent improvement across the measured family configurations.
- Masked medium paths preserve values but lose clearly; their complete observations remain available.
- The study retains full size sweeps, rejected alternatives, source snapshots and generated-code evidence.
- Dated aliases, default selection and optional Starlark ports remain separate implementation changes.
