# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Checksum generated text and gzip content independently of compressor versions."""

import base64
import gzip
import hashlib
import re

PAYLOADS = (
    re.compile(rb'(<script[^>]*id="measurement-data"[^>]*data-encoding="gzip-base64"[^>]*>)([A-Za-z0-9+/=\s]+)(</script>)'),
    re.compile(rb'(globalThis\.MBO_HASH_CHUNKS\["[a-f0-9]{64}"\] = ")([A-Za-z0-9+/=]+)(";)'),
)


def content_digest(path):
    """Hash all wrapper bytes plus decompressed payload bytes, when present.

    Gzip is a transport encoding; zlib implementations need not emit identical
    deflate streams. Everything outside the payload remains byte-for-byte
    checked, including the script wrapper and its content-addressed key.
    """
    data = path.read_bytes()
    normalized = False

    def payload(match):
        nonlocal normalized
        normalized = True
        raw = gzip.decompress(base64.b64decode(match[2], validate=False))
        return match[1] + base64.b64encode(raw) + match[3]

    if path.suffix == '.html' or path.name.endswith('.data.js'):
        for pattern in PAYLOADS:
            data = pattern.sub(payload, data)
    return ('gzip-content:' if normalized else '') + hashlib.sha256(data).hexdigest()
