# Constant-loading observations

## Scope

- Optimization: `-O2`. The matched `-O3` captures retain their own assembly; the addresses below
  refer to the `-O2` binaries.
- Source: [constants.h](../../experimental/hash_remeasure_20261231/constants.h); four placements for each unchanged hash.
- Executables: `views-macos`, `views-linux-clang`, `views-linux-gcc`.
- Archives: matching `codegen/views-*.asm.xz`; fingerprints: matching `codegen/views-*.json`.
- Addresses below are linked-image disassembly addresses, before runtime relocation.
- Descriptor mapping: `Desc5` = `f6_c_lit`, `Desc6` = `f6_c_entry`, `Desc7` = `f6_c_table`,
  `Desc8` = `f6_c_table_entry`, `Desc9`–`Desc12` = the corresponding Tembo5 placements.
- “Entry” means entry to the inlined hash invocation. It does not promise loading before the
  benchmark loop. No volatile access or instruction barrier forces the compiler's choice.

## M5 / Clang 23.1.5

| Entry               | Observed placement                                                                                                                    |
| ------------------- | ------------------------------------------------------------------------------------------------------------------------------------- |
| `f6_c_lit`, exact   | `StartKeepRunning` at `0x100009e20`; literal materialization at `0x100009e28`–`0x100009edc`; repeated hash dispatch at `0x100009f1c`. |
| `f6_c_entry`, exact | Same placement pattern: start at `0x10000b354`; common literals before repeated dispatch at `0x10000b450`.                            |
| `f6_c_table`, exact | Table base before dispatch; individual secret loads inside hash paths, including `0x10000c954` and `0x10000c978`.                     |
| `f6_c_table_entry`  | Repeated dispatch at `0x10000de90` starts with `ldp x17, x16, [x12]`; another pair loads after the short-path guard.                  |
| `t5_c_lit`, exact   | Common literal materialization after start at `0x10000f27c` and before repeated dispatch at `0x10000f344`.                            |
| `t5_c_entry`, exact | Common literals remain outside repeated dispatch at `0x1000101b4`; source-level entry locals do not create a new hoisting win.        |
| `t5_c_table_entry`  | Repeated dispatch at `0x100011e28` loads a secret pair; another pair loads at `0x100011e48` after the short-path guard.               |

- The external table is at `0x100032338`, confirmed by `llvm-nm --demangle` on the measured binary.
- The literal setup instructions execute once per benchmark invocation, after timing starts,
  rather than once per hash. Their cost is amortized across the timed iterations.
- External-table entry locals reduce some repeated scalar loads to paired loads. They still
  introduce repeated loads absent from the literal control.
- Complete function instruction counts include RNG setup, allocation, benchmark state, label
  construction, cleanup and cold paths. Smaller totals do not establish a faster hash loop.

## Zen5 / Clang 23.1.7

- `f6_c_lit`: start at `0x17132`; common `movabsq` constants at `0x17146`–`0x17178` precede
  repeated dispatch at `0x171f1`.
- Some additional medium-path constants materialize inside the repeated path, including
  `0x1724a` and `0x1725b`. Cached derived values also occupy stack slots. The complete constant
  set is not held in general-purpose registers throughout every path.
- `f6_c_table_entry`: the table address is established at `0x1ae17`; dispatch at `0x1ae65`
  reloads two secrets and the medium path loads another pair at `0x1ae90`–`0x1ae94`.
- Source-level entry declarations do not force all constants into a loop preheader. The
  measured Fambo table-entry layout remains slower than its literal control in both callers.

## Zen5 / GCC 15.2

- `f6_c_table`: start at `0x1698e`; two table values load at `0x169b4`–`0x169b7` and occupy
  stack slots before repeated dispatch at `0x16a1a`.
- Other secrets load in the medium path, including `0x16a39` and the memory operand at
  `0x16a70`. GCC therefore combines preloaded values with loads at their use sites.
- `f6_c_table_entry`: three `movdqu` instructions load all six secrets at `0x1734c`,
  `0x17350` and `0x1735d` before dispatch. The loop at `0x173c7` then stores these vector
  values into stack slots and retrieves scalar values for the hash.
- This layout removes repeated table loads while adding repeated vector-to-stack and scalar
  accesses. Moving loads earlier does not remove the full repeated cost.
- The point-load Fambo layout improves this GCC caller measurement, while the table-entry
  layout regresses. M5 has the opposite tradeoff between those two table layouts. Neither is
  a common replacement for literals across the measured hosts.

## Measured conclusion

- Literal entry locals are a small Fambo candidate: aggregate CPU changes range from approximately
  −0.05% to −1.08% across the six matched compiler/caller profiles. These are exploratory gaps;
  the source also changes register allocation and scheduling.
- Tembo5 entry-local results change direction with caller and compiler. They do not establish
  a common improvement.
- External-table placement has no common win across both machines. The source should retain
  the existing compile-time constants for a general-purpose implementation.
- No multiplication, constant value, seed expansion, lane recurrence, length treatment or
  finalization changes. All eight layouts preserve their family's outputs in the retained
  three-compiler differential checks.
- These observations concern constant seed 5381, generic `-O2`, the recorded callers and these
  compiler versions. They do not establish a result for opaque runtime seeds or other callers.
