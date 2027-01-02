# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Standalone checks for research-workspace isolation and source restoration."""

import hashlib
import json
import lzma
from pathlib import Path
import tempfile
import unittest

import prepare


class PrepareTest(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.repo = self.root / 'repo'
        self.experimental = self.repo / 'mbo/hash/experimental'
        self.experimental.mkdir(parents=True)
        (self.experimental / 'original.h').write_text('recorded header\n')
        (self.repo / 'mbo/hash/hash.h').write_text('supported header\n')
        self.data = self.repo / 'mbo/hash/measurements/study/data.txt'
        self.data.parent.mkdir(parents=True)
        self.data.write_text('retained evidence\n')
        (self.experimental / 'sources.json').write_text(json.dumps({
            'mbo/hash/hash.h': {'source': 'mbo/hash/experimental/original.h'},
        }))

    def test_restoration_and_generator_outputs_cannot_mutate_the_checkout(self):
        output = prepare.prepare(self.repo, self.root / 'workspace')
        self.assertEqual((output / 'mbo/hash/hash.h').read_text(), 'recorded header\n')
        self.assertEqual((self.repo / 'mbo/hash/hash.h').read_text(), 'supported header\n')
        (output / self.data.relative_to(self.repo)).write_text('new output\n')
        self.assertEqual(self.data.read_text(), 'retained evidence\n')
        hashes = json.loads((output / 'experimental-workspace.json').read_text())
        self.assertEqual(hashes['mbo/hash/hash.h'], hashlib.sha256(b'recorded header\n').hexdigest())

    def test_git_metadata_is_omitted_from_checkouts_and_linked_worktrees(self):
        git = self.repo / '.git'
        git.mkdir()
        (git / 'HEAD').write_text('ref: refs/heads/main\n')
        checkout = prepare.prepare(self.repo, self.root / 'checkout')
        self.assertFalse((checkout / '.git').exists())
        self.assertFalse((checkout / '.git').is_symlink())

        (git / 'HEAD').unlink()
        git.rmdir()
        git.write_text('gitdir: /another/checkout/.git/worktrees/research\n')
        worktree = prepare.prepare(self.repo, self.root / 'worktree')
        self.assertFalse((worktree / '.git').exists())

    def test_existing_outputs_and_checkout_paths_are_rejected(self):
        with self.assertRaisesRegex(ValueError, 'outside'):
            prepare.prepare(self.repo, self.experimental / 'workspace')
        output = self.root / 'workspace'
        output.mkdir()
        (output / 'keep').write_text('existing work')
        with self.assertRaisesRegex(ValueError, 'empty'):
            prepare.prepare(self.repo, output)
        self.assertEqual((output / 'keep').read_text(), 'existing work')

    def test_compressed_snapshots_restore_the_exact_original_source(self):
        text = b'original shared header\n'
        (self.experimental / 'original.h.xz').write_bytes(lzma.compress(text))
        (self.experimental / 'sources.json').write_text(json.dumps({
            'mbo/hash/hash.h': {'source': 'mbo/hash/experimental/original.h.xz', 'compression': 'xz'},
        }))
        output = prepare.prepare(self.repo, self.root / 'workspace')
        self.assertEqual((output / 'mbo/hash/hash.h').read_bytes(), text)
        hashes = json.loads((output / 'experimental-workspace.json').read_text())
        self.assertEqual(hashes['mbo/hash/hash.h'], hashlib.sha256(text).hexdigest())

    def test_invalid_paths_are_rejected_before_writing(self):
        (self.experimental / 'sources.json').write_text(json.dumps({
            '../escape.h': {'source': 'mbo/hash/experimental/original.h'},
        }))
        output = self.root / 'workspace'
        with self.assertRaisesRegex(ValueError, 'invalid source path'):
            prepare.prepare(self.repo, output)
        self.assertFalse(output.exists())


if __name__ == '__main__':
    unittest.main()
