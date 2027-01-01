# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Generated manifests validate payload content across valid gzip encodings."""

import base64
import gzip
from pathlib import Path
import tempfile
import unittest

from generated_artifacts import content_digest


class GeneratedArtifactsTest(unittest.TestCase):
    def test_gzip_encoding_changes_preserve_content_but_wrapper_changes_do_not(self):
        raw = b'{"measured":[1,2,3]}' * 500
        with tempfile.TemporaryDirectory() as temporary:
            for filename, prefix, suffix in (
                ('viewer.html', '<script id="measurement-data" data-encoding="gzip-base64">', '</script>'),
                ('measurements.data.js', 'globalThis.MBO_HASH_CHUNKS["' + 'a' * 64 + '"] = "', '";'),
            ):
                path = Path(temporary) / filename
                hashes = []
                for level in (1, 9):
                    encoded = base64.b64encode(gzip.compress(raw, compresslevel=level, mtime=level)).decode()
                    path.write_text(prefix + encoded + suffix)
                    hashes.append(content_digest(path))
                self.assertEqual(hashes[0], hashes[1])
                self.assertTrue(hashes[0].startswith('gzip-content:'))
                path.write_text(path.read_text() + '\nchanged wrapper')
                self.assertNotEqual(content_digest(path), hashes[0])
                altered = base64.b64encode(gzip.compress(raw + b'changed')).decode()
                path.write_text(prefix + altered + suffix)
                self.assertNotEqual(content_digest(path), hashes[0])

    def test_plain_files_keep_byte_checks_and_invalid_gzip_fails(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / 'viewer.html'
            path.write_text('plain')
            first = content_digest(path)
            self.assertEqual(len(first), 64)
            path.write_text('plain\n')
            self.assertNotEqual(content_digest(path), first)
            path.write_text('<script id="measurement-data" data-encoding="gzip-base64">AAAA</script>')
            with self.assertRaises((ValueError, OSError, EOFError)):
                content_digest(path)
