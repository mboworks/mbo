# Next6/Next7 measured code generation

- Assembly comes from each timed executable; the JSON indexes bind it to the executable hash.
- Tables select the largest innermost backward-branch region containing at least three full products. Every identified region remains in `loop-regions.json.xz`.
- Static instruction counts do not identify cycle counts or observed hotness. Whole benchmark-entry totals include setup and input generation.
- Full products count `umulh` on AArch64 and full-width `mul`/`mulx` forms on x86. Memory counts include loads, stores and x86 memory operands. SP/FP operands are register mentions, not a claim that every mention is a stack spill.

- [M5 Pro / Clang 23.1.5](codegen-macos.md)
- [Zen5 / Clang 23.1.7](codegen-linux-clang.md)
- [Zen5 / GCC 15.2](codegen-linux-gcc.md)
