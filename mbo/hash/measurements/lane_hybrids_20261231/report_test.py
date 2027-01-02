# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Validate actual-source quality, output equivalence and matched lane measurements."""

import hashlib
import importlib.util
import json
import lzma
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('tested_lane_report', ROOT / 'generate_report.py')
report = importlib.util.module_from_spec(spec)
spec.loader.exec_module(report)


class CodegenParserTest(unittest.TestCase):
    def test_x86_counts_the_inner_product_region_once(self):
        assembly = """0000000000000ff0 <fixture>:
 ff0: 90\tmovq\t(%rsi), %r8
1000: 90\tmulq\t%r8
1004: 90\tmulxq\t(%rsi), %rax, %rcx
1008: 90\tmulq\t%r9
100c: 90\tjne\t0x1000 <fixture+0x10>
1010: 90\tjne\t0xff0 <fixture>
"""
        regions = report.codegen.regions(assembly, False)
        self.assertEqual(len(regions), 1)
        self.assertEqual(regions[0]['start'], '0x1000')
        self.assertEqual(regions[0]['end'], '0x100c')
        self.assertEqual(regions[0]['full_products'], 3)
        self.assertEqual(regions[0]['multiply_instructions'], 3)
        self.assertEqual(regions[0]['memory_operations'], 1)

    def test_arm_counts_both_multiply_halves_and_memory_operations(self):
        assembly = """0000000000001000 <fixture>:
1000: 90\tldp\tx1, x2, [x3]
1004: 90\tmul\tx4, x1, x2
1008: 90\tumulh\tx5, x1, x2
100c: 90\tumulh\tx5, x1, x2
1010: 90\tumulh\tx5, x1, x2
1014: 90\tror\tx6, x7, #0x17
1018: 90\tstr\tx8, [sp, #0x10]
101c: 90\teor\tx9, x10, x11, ror #0x17
1020: 90\tb.hi\t0x1000 <fixture>
"""
        regions = report.codegen.regions(assembly, True)
        self.assertEqual(len(regions), 1)
        self.assertEqual(regions[0]['instructions'], 9)
        self.assertEqual(regions[0]['full_products'], 3)
        self.assertEqual(regions[0]['multiply_instructions'], 4)
        self.assertEqual(regions[0]['rotates'], 1)
        self.assertEqual(regions[0]['rotated_operands'], 1)
        self.assertEqual(regions[0]['memory_operations'], 2)
        self.assertEqual(regions[0]['stack_operations'], 1)


class LaneReportTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.confirmations = report.load_profiles('confirmation')
        cls.screens = report.load_profiles('screen')

    def test_complete_matrix_and_matched_reference_cases(self):
        self.assertEqual(len(self.confirmations), 20)
        self.assertEqual(len(self.screens), 12)
        self.assertEqual(len(report.manifest('confirmation')['algorithms']), 17)
        self.assertEqual(len(report.manifest('screen')['algorithms']), 29)
        edges = (80, 96, 160, 192, 240, 288, 320, 384, 400, 480, 576, 640, 768, 960, 1024, 1280)
        for edge in edges:
            for offset in (-1, 0, 1):
                self.assertIn(edge + offset, report.manifest('confirmation')['exact_sizes'])
        for profiles in (self.confirmations, self.screens):
            for profile in profiles.values():
                self.assertEqual(profile['aggregation']['repetitions'], 11)
                self.assertEqual(profile['aggregation']['kept'], 7)
                for name in report.CONTROLS:
                    self.assertIn(name, profile['algorithms'])
                    self.assertEqual(len(profile['algorithms'][name]['short']), 9)
                    self.assertEqual(len(profile['algorithms'][name]['web']), 9)

    def test_all_implementations_agree_across_targets_and_compilers(self):
        probe = lzma.decompress((ROOT / 'proofs/verify-lanes.cc.xz').read_bytes())
        expected = None
        for machine, target, optimization in report.targets.configurations():
            name = f'verify-lanes-{machine}-{target}-{optimization.lower()}.json'
            record = json.loads((ROOT / 'proofs' / name).read_text())
            self.assertEqual(record['inputs'], 787008)
            self.assertEqual(record['probe_sha256'], hashlib.sha256(probe).hexdigest())
            self.assertIn(report.targets.target_flag(target), record['command'])
            self.assertIn('-' + optimization, record['command'])
            values = record['checksums']
            self.assertEqual(len(values), 24)
            if expected is None:
                expected = values
            self.assertEqual(values, expected)
            self.assertEqual(values['f6_lane_control'], values['f6_base'])
            self.assertEqual(values['t5_lane_control'], values['t5_base'])
            for entry in report.candidates('load'):
                baseline = 'f6_base' if entry['name'].startswith('f6_') else 't5_base'
                self.assertEqual(values[entry['name']], values[baseline])
            key = 'mbo/hash/measurements/lane_hybrids_20261231/lane_experiments.h'
            self.assertEqual(record['sources'][key], hashlib.sha256((ROOT / 'lane_experiments.h').read_bytes()).hexdigest())

    def test_failed_new_values_do_not_inherit_pass_metadata(self):
        provenance = json.loads((ROOT / 'quality/provenance.json').read_text())
        plugin = lzma.decompress((ROOT / 'quality/mbohash.cpp.xz').read_bytes())
        self.assertEqual(hashlib.sha256(plugin).hexdigest(), provenance['plugin_sha256'])
        results = report.quality()
        self.assertEqual(len(results), 12)
        self.assertEqual({row['quality'] for row in results.values()}, {'fail'})
        for name in ('t5_arx_c1', 't5_arx_c2'):
            self.assertEqual(results[name]['quality_label'], 'FAIL 182/188')
        meta = report.metadata(report.manifest('screen')['algorithms'])
        for entry in report.candidates('hybrid'):
            self.assertEqual(meta[entry['name']]['quality'], 'fail')
            self.assertFalse(meta[entry['name']]['starlark'])
        for entry in report.candidates('load'):
            self.assertEqual(meta[entry['name']]['quality'], 'pass')
            self.assertIn('identical', meta[entry['name']]['quality_label'])
        self.assertEqual(meta['rapid_inline']['license'], 'MIT')
        self.assertTrue(meta['rapid_inline']['notice_required'])

    def test_disassembly_is_from_the_executable_that_was_timed(self):
        for stem, profiles in (('confirmation', self.confirmations), ('screen', self.screens)):
            for name in profiles:
                with self.subTest(profile=name):
                    record = json.loads((ROOT / 'codegen' / (name + '.json')).read_text())
                    capture = json.loads((ROOT / 'captures' / (name + '.provenance.json')).read_text())
                    self.assertEqual(record['binary_sha256'], capture['binary_sha256'])
                    self.assertEqual(len(record['functions']), 2 * len(report.manifest(stem)['algorithms']))
                    self.assertEqual(record['assembly_sha256'], hashlib.sha256(
                        (ROOT / 'codegen' / record['assembly_archive']).read_bytes()).hexdigest())

    def test_documented_m5_load_placement_matches_the_retained_assembly(self):
        entries = json.loads(lzma.decompress((ROOT / 'loop-regions.json.xz').read_bytes()))
        for entry in entries:
            if not entry['profile'].startswith('confirmation-macos-'):
                continue
            if not entry['algorithm'].startswith(('f6_', 't5_')):
                continue
            expected = (148, 48, 24) if entry['algorithm'].startswith('f6_') else (34, 10, 5)
            region = max(entry['regions'], key=lambda row: (row['full_products'], row['instructions']))
            self.assertEqual(tuple(region[field] for field in ('instructions', 'multiply_instructions', 'memory_operations')), expected)
        profile = 'confirmation-macos-apple-m5-o2'
        index = json.loads((ROOT / 'codegen' / (profile + '.json')).read_text())
        symbols = json.loads((ROOT / 'proofs/constant-symbol-macos-apple-m5-o2.json').read_text())
        self.assertEqual(symbols['binary_sha256'], index['binary_sha256'])
        self.assertTrue(symbols['symbol'].startswith('0000000100036da0 '))
        assembly = lzma.decompress((ROOT / 'codegen' / index['assembly_archive']).read_bytes()).decode()
        for address in ('10000cb48', '10000cb50', '10000cbe0', '10000cc2c',
                        '10000ee74', '10000ee78', '10000eec0', '10000ef18', '10000f26c',
                        '100010360', '100010364', '1000103ac', '100010408', '100010754',
                        '100014220', '100014224', '100014278', '1000142bc', '1000142e0'):
            self.assertIn(address + ':', assembly)

    def test_documented_linux_table_loads_match_the_measured_loops(self):
        def measured(profile, algorithm):
            index = json.loads((ROOT / 'codegen' / (profile + '.json')).read_text())
            assembly = lzma.decompress((ROOT / 'codegen' / index['assembly_archive']).read_bytes()).decode()
            blocks = {block.splitlines()[0]: block for block in
                re.split(r'(?m)^(?=[0-9a-fA-F]+ <)', assembly) if block}
            entry = next(row for row in index['functions']
                         if row['algorithm'] == algorithm and row['workload'] == 'exact')
            block = blocks[entry['function']]
            bulk = max(report.codegen.regions(block, False),
                       key=lambda row: (row['full_products'], row['instructions']))
            return report.codegen.instructions(block), bulk

        gcc = 'screen-linux-gcc-x86-64-v4-o2'
        for algorithm, count in (('f6_load_last1', 4), ('f6_load_last2', 8)):
            code, bulk = measured(gcc, algorithm)
            loads = [address for address, opcode, operands in code
                if int(bulk['start'], 16) <= address <= int(bulk['end'], 16)
                and opcode == 'movq' and 'kRuntimeSecrets' in operands]
            self.assertEqual(len(loads), count)
        code, bulk = measured(gcc, 't5_load_last1')
        load = next(address for address, opcode, operands in code
                    if opcode == 'movq' and 'kRuntimeSecrets' in operands)
        self.assertEqual(load, 0x2273b)
        self.assertLess(load, int(bulk['start'], 16))

        code, bulk = measured('screen-linux-clang-x86-64-v1-o2', 'f6_load_last1')
        operands = {address: text for address, _, text in code}
        self.assertEqual(operands[0x246eb], '0x28(%rsi), %rax')
        self.assertEqual(operands[0x246ef], '%rax, 0x8(%rsp)')
        self.assertEqual(operands[0x247c4], '0x8(%rsp), %rbp')
        self.assertLess(0x246ef, int(bulk['start'], 16))
        self.assertGreater(0x247c4, int(bulk['start'], 16))
        self.assertLess(0x247c4, int(bulk['end'], 16))


if __name__ == '__main__':
    unittest.main()
