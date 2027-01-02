# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Check standalone-research policy using temporary fixtures, without compiling algorithms."""

import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

from tools import check_headers_claimed

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('header_guard_policy', ROOT / '.pre-commit/check_header_guards.py')
guards = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(guards)


class HashResearchIsolationTest(unittest.TestCase):
    def test_standalone_headers_do_not_require_build_targets(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            experimental = 'mbo/hash/experimental/hash_new.h'
            supported = 'mbo/hash/hash_new.h'
            sibling = 'mbo/hash/experimental_other/hash_new.h'
            self.assertEqual(check_headers_claimed.check([experimental], root), [])
            self.assertEqual(len(check_headers_claimed.check([supported, sibling], root)), 2)

    def test_recorded_guards_are_checked_against_the_staged_include_path(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'snapshot.h'
            logical = 'mbo/hash/measurements/example/source.h'
            expected = guards.expected_guard(logical)
            path.write_text(f'#ifndef {expected}\n#define {expected}\n#endif  // {expected}\n')
            self.assertEqual(guards.check(str(path), logical), [])
            path.write_text('#ifndef WRONG_H_\n#define WRONG_H_\n#endif  // WRONG_H_\n')
            self.assertTrue(guards.check(str(path), logical))

    def test_relocation_metadata_only_overrides_recorded_experimental_headers(self):
        with tempfile.TemporaryDirectory() as directory:
            manifest = Path(directory) / 'sources.json'
            self.assertEqual(guards.recorded_paths(manifest), {})
            snapshot = 'mbo/hash/experimental/recorded/source.h'
            manifest.write_text(json.dumps({
                'mbo/hash/source.h': {'source': snapshot},
                'old/other.h': {'source': 'mbo/hash/normal.h'},
            }))
            self.assertEqual(guards.recorded_paths(manifest), {snapshot: 'mbo/hash/source.h'})
            self.assertNotIn('mbo/hash/experimental/hash_tembo.h', guards.recorded_paths(manifest))


if __name__ == '__main__':
    unittest.main()
