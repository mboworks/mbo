# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Check complete-log retention and immutable evidence handling."""

import importlib.util
import json
import lzma
from pathlib import Path
import random
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location('retained_dense_evidence', ROOT / 'retain_evidence.py')
EVIDENCE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(EVIDENCE)


class EvidenceTest(unittest.TestCase):
    def test_chunked_log_preserves_every_byte_and_rejects_changed_evidence(self):
        original = random.Random(5381).randbytes(4096)
        previous_limit = EVIDENCE.LIMIT
        EVIDENCE.LIMIT = 256
        try:
            with tempfile.TemporaryDirectory() as temporary:
                root = Path(temporary)
                source = root / 'capture.log'
                source.write_bytes(original)
                record = EVIDENCE.archive_log(source, root, 'retained')
                self.assertGreater(len(record['parts']), 1)
                packed = b''.join((root / part['file']).read_bytes() for part in record['parts'])
                self.assertEqual(lzma.decompress(packed), original)
                self.assertTrue(all(part['bytes'] <= 256 for part in record['parts']))
                self.assertEqual(record['sha256'], EVIDENCE.hashlib.sha256(original).hexdigest())
                self.assertEqual(record['compressed_sha256'], EVIDENCE.hashlib.sha256(packed).hexdigest())
                self.assertEqual(EVIDENCE.archive_log(source, root, 'retained'), record)
                source.write_bytes(original + b'changed')
                with self.assertRaisesRegex(ValueError, 'retained log'):
                    EVIDENCE.archive_log(source, root, 'retained')
        finally:
            EVIDENCE.LIMIT = previous_limit

    def test_retention_requires_both_finished_host_markers(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            with self.assertRaisesRegex(ValueError, 'host timings are not finished'):
                EVIDENCE.retain(root, root / 'output', 'macos')
            (root / 'macos-complete.json').write_text(json.dumps({'complete': True}))
            with self.assertRaisesRegex(ValueError, 'confirmations-complete'):
                EVIDENCE.retain(root, root / 'output', 'macos')


if __name__ == '__main__':
    unittest.main()
