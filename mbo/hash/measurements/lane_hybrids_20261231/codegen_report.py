# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Index scalar bulk-loop regions in the assembly of measured executables."""

import json
import lzma
from pathlib import Path
import re


def instructions(block):
    result = []
    for line in block.splitlines():
        match = re.match(r'\s*([0-9a-fA-F]+):', line)
        fields = re.split(r'\t+', line.strip())
        if match and len(fields) >= 2:
            result.append((int(match[1], 16), fields[1].strip(), fields[2].strip() if len(fields) > 2 else ''))
    return result


def backedges(code):
    result = []
    for address, opcode, operands in code:
        if not (opcode == 'b' or opcode.startswith(('b.', 'cbz', 'cbnz', 'tbz', 'tbnz', 'j'))):
            continue
        targets = re.findall(r'\b0x([0-9a-fA-F]+)\b', operands.partition('<')[0])
        if not targets:
            continue
        target = int(targets[-1], 16)
        if code[0][0] <= target < address:
            result.append((target, address))
    return result


def regions(block, arm):
    code = instructions(block)
    edges = backedges(code)
    result = []
    for lower, upper in edges:
        if any(lower <= begin and end <= upper and (begin, end) != (lower, upper) for begin, end in edges):
            continue
        body = [(opcode, operands) for address, opcode, operands in code if lower <= address <= upper]
        full_products = sum(opcode == 'umulh' if arm else bool(re.fullmatch(r'mulx?q?', opcode)) for opcode, _ in body)
        if full_products < 3:
            continue  # Excludes RNG loops, seed preparation and two-product finalizers.
        loads = sum(opcode.startswith(('ldr', 'ldp', 'ldur', 'str', 'stp', 'stur')) if arm else
                    '(' in operands and not opcode.startswith(('lea', 'j', 'call')) for opcode, operands in body)
        result.append({'start': hex(lower), 'end': hex(upper), 'instructions': len(body),
            'full_products': full_products,
            'multiply_instructions': sum(opcode.startswith(('mul', 'umulh', 'imul')) for opcode, _ in body),
            'rotates': sum(opcode.startswith(('ror', 'rol')) for opcode, _ in body),
            'rotated_operands': sum(bool(re.search(r'\b(?:ror|rol)\s+#', operands)) for _, operands in body),
            'xor': sum(opcode.startswith(('xor', 'eor')) for opcode, _ in body),
            'adds': sum(opcode.startswith('add') for opcode, _ in body),
            'memory_operations': loads,
            'stack_operations': sum(bool(re.search(r'\bsp\b|\bx29\b|\bfp\b|%[er]sp\b|%[er]bp\b', operands))
                                    for _, operands in body),
            'literal_materializations': sum(opcode in ('mov', 'movk', 'movn') and '#' in operands
                if arm else opcode.startswith('movabs') for opcode, operands in body)})
    return result


def generate(source, destination, table):
    rows, records = [], []
    for path in sorted((source / 'codegen').glob('*.json')):
        index = json.loads(path.read_text())
        with lzma.open(source / 'codegen' / index['assembly_archive'], 'rt') as stream:
            blocks = re.split(r'(?m)^(?=[0-9a-fA-F]+ <)', stream.read())
        functions = {block.splitlines()[0]: block for block in blocks if block}
        for entry in sorted(index['functions'], key=lambda row: (row['algorithm'], row['workload'])):
            name = entry['algorithm']
            if entry['workload'] != 'exact' or not (name.startswith(('f6_', 't5_')) or
                    name in ('fambo_next6', 'fambo_next7', 'rapid_inline', 'tembo5_inline', 'tembo5_lean_short')):
                continue
            candidates = regions(functions[entry['function']], '-macos-' in path.name)
            record = {'profile': path.stem, 'algorithm': name, 'assembly_archive': index['assembly_archive'],
                'binary_sha256': index['binary_sha256'], 'regions': candidates,
                'hash_helper_calls': entry['core_calls'], 'indirect_calls': entry['indirect_calls']}
            records.append(record)
            if not candidates:
                rows.append([path.stem, f'`{name}`', 'none identified', '-', '-', '-', '-', '-', '-', '-', '-'])
                continue
            # Select by static product count; retain every identified region.
            bulk = max(candidates, key=lambda region: (region['full_products'], region['instructions']))
            rows.append([path.stem, f'`{name}`', f"`{bulk['start']}..{bulk['end']}`", str(bulk['instructions']),
                str(bulk['full_products']), str(bulk['multiply_instructions']), str(bulk['rotates']),
                str(bulk['rotated_operands']),
                str(bulk['memory_operations']), str(bulk['stack_operations']), str(bulk['literal_materializations'])])
    with lzma.open(destination / 'loop-regions.json.xz', 'wt') as stream:
        stream.write(json.dumps(records, indent=2) + '\n')
    (destination / 'CODEGEN.md').write_text('\n'.join(['# Lane experiment code generation', '',
        'The table identifies innermost backward-branch regions containing at least three full-width '
        'products in each exact-input benchmark entry. The largest product region is listed; every '
        'identified candidate remains in `loop-regions.json.xz`. Addresses refer to the retained assembly '
        'from the measured executable. No separately compiled kernel substitutes for that code.', '',
        'Instruction counts describe static regions, not cycles, dynamic execution counts, or observed '
        'hotness. Fambo may contain both four-window and one-window loops. Short and medium inputs '
        'do not enter these regions. The whole benchmark-function totals include setup and input generation '
        'and must not be treated as hash-kernel instruction counts.', '',
        'Full products count `umulh` on AArch64 and `mul`/`mulq`/`mulx`/`mulxq` on x86. '
        'The multiplication column also counts the low-half multiply on AArch64. Memory counts include '
        'loads/stores and x86 memory operands; they do not identify the accessed object. Stack counts '
        'are operands mentioning stack/frame registers, not an inferred spill count. Literal counts cover '
        'immediate move materializations inside the region. Hoisted constants outside it remain visible '
        'in the complete assembly; a zero does not imply that the function needs no constants. '
        'Explicit rotates count standalone ROR/ROL instructions. Rotated operands count rotations encoded '
        'inside another instruction, such as AArch64 EOR; these do not require a separate rotate instruction.', '',
        table(['Profile', 'Implementation', 'Region addresses', 'Instructions', 'Full products',
               'Multiply instructions', 'Explicit rotates', 'Rotated operands', 'Memory operations', 'SP/FP register operands', 'Literal moves'], rows), '']))
