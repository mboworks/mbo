# Constant-load placement

Chart and CSV links open the corresponding viewer selection. Use its SVG/CSV export controls. Raw repetitions, assembly and runner logs remain local research evidence.

## M5 / Clang 23.1.5 / apple-m5 / -O2

- Physical host: Apple M5 Pro; Clang 23.1.5; `-mcpu=apple-m5 -O2`.
- Measured profile: `confirmation-macos-apple-m5-o2`.
- Assembly: `codegen/confirmation-macos-apple-m5-o2.asm.xz` (local evidence).
- Provenance: `captures/confirmation-macos-apple-m5-o2.provenance.json` (local evidence),
  `codegen/confirmation-macos-apple-m5-o2.json` (local evidence).
- Addresses are linked-image addresses before runtime relocation.
- The external six-word secret table starts at `0x100036da0`, confirmed with
  `llvm-nm --demangle` on the measured executable.

| Entry             | Observed placement                                                                                                                                                                                          |
| ----------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `f6_lane_control` | Benchmark start at `0x10000cb48`; common literal materializations span `0x10000cb50`–`0x10000cbe0`; repeated hash dispatch starts at `0x10000cc2c`.                                                         |
| `f6_load_last1`   | Table base established at `0x10000ee74`–`0x10000ee78`, before repeated dispatch at `0x10000eec0`. Secret 5 loads at `0x10000ef18` before the four-window loop and `0x10000f26c` before the one-window loop. |
| `f6_load_last2`   | Table base established at `0x100010360`–`0x100010364`, before repeated dispatch at `0x1000103ac`. Secrets 4 and 5 load together at `0x100010408` and `0x100010754`, before the respective bulk loops.       |
| `t5_load_last1`   | Table base established at `0x100014220`–`0x100014224`, before repeated dispatch at `0x100014278`. Secret 0 loads at `0x1000142bc`, before the bulk loop at `0x1000142e0`.                                   |

- Fambo's four-window loop has 148 instructions, including 24 input load pairs and 48 multiply
  instructions. Every M5 per-lane load policy has those same counts at both CPU targets and
  both optimization levels.
- Tembo5's single-window loop has 34 instructions, including five input load pairs and ten
  multiply instructions. Every M5 per-lane load policy has those same counts in the four builds.
- The selected table values are loaded outside these inner loops. The table address is established
  outside the repeated benchmark dispatch; individual values can load within the hash invocation.
- Common literal materialization occurs after timing starts and before repeated hash dispatch.
  Its cost is amortized across the benchmark iterations.
- Timings include dispatch and tails. The [generated loop index](CODEGEN.md) measures static
  regions and records every identified backedge; it does not measure cycles or prove spill counts.

Measured executable SHA-256: `6aab1bb9d0e87f052bb3f4ed05d638efc7b982367a4d09c56d0b9113a1293a3c`.

## Zen5 / GCC 15.2 / x86-64-v4 / -O2

- Measured profile: `screen-linux-gcc-x86-64-v4-o2`.
- Assembly: `codegen/screen-linux-gcc-x86-64-v4-o2.asm.xz` (local evidence).
- The assembly index and capture provenance retain the executable fingerprint.
- The external table starts at `0x6c360`; secret 5 is at `0x6c388`.

| Entry           | Observed placement                                                                                                                                                               |
| --------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `f6_load_last1` | The four-window loop spans `0x1feb0`–`0x201f9`. Secret 5 loads through RIP-relative memory at `0x1ff25`, `0x1fff0`, `0x200cb` and `0x201d9`: one table read per unrolled window. |
| `f6_load_last2` | The four-window loop spans `0x20900`–`0x20c9f`. Secrets 4 and 5 load through RIP-relative memory eight times inside that loop.                                                   |
| `t5_load_last1` | Secret 0 loads at `0x2273b`, before the single-window loop at `0x22760`–`0x227de`.                                                                                               |

- The literal Fambo clone uses vector registers to retain some constants; the loop includes
  transfers such as `vmovq %xmm0, %r12` at `0x1eea0`.
- Fambo's one-lane table mask leaves four table reads inside the four-window loop. Tembo5's
  corresponding selected table value is loaded before its loop.
- GCC uses `%rbp` as an input pointer in these Fambo entries. The generated SP/FP-register
  operand count therefore includes input-buffer accesses through `%rbp` as well as accesses
  through `%rsp`; it is not a spill count.

## Zen5 / Clang 23.1.7 / x86-64-v1 / -O2

- Measured profile: `screen-linux-clang-x86-64-v1-o2`.
- Assembly: `codegen/screen-linux-clang-x86-64-v1-o2.asm.xz` (local evidence).
- The external table starts at `0x6a390`.

| Entry           | Observed placement                                                                                                                                                                              |
| --------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `f6_load_last1` | Table address at `0x246e4`; secret 5 loads at `0x246eb` and is stored at `0x246ef` in `0x8(%rsp)`, before the four-window loop at `0x24710`–`0x24a1b`. The loop reloads that slot at `0x247c4`. |
| `f6_load_last2` | Secrets 4 and 5 load at `0x25a1e` and `0x25a26`, then occupy stack slots before the four-window loop at `0x25a50`–`0x25d52`.                                                                    |
| `t5_load_last1` | Table address at `0x29450`; secret 0 loads at `0x29457`, before the loop at `0x29470`–`0x294ee`.                                                                                                |

- Moving the table read before the loop can leave a stack-slot reload inside it. Source-level
  placement alone does not establish the repeated memory cost.
- The Fambo literal clone has 188 instructions in its four-window region, including ten
  immediate move materializations. The last-one and last-two table masks have 185 and 186
  instructions respectively. These static counts do not establish a latency improvement.
- The complete [timing tables](README.md) compare each mask with its clone and original entry
  in the same capture. The source masks and hash values are identical across the measured hosts.
