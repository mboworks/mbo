# Viewer data-format size comparison

[Machine-readable results](format-sizes.json)

20 profiles, 59 algorithms, 106,200 points and ten selectable means per point. Every format preserves the same quantized means. Raw observations remain in the separate measurement archives. Sizes below cover the data payload; HTML/JavaScript, a SQLite WASM runtime, a zstd decoder and base64 embedding overhead are excluded.

Viewer storage remains packed columns with gzip. SQLite and binary-column containers are size-comparison controls. The viewer uses the browser's native gzip decompression and retains its standalone offline operation.

| Format                        | Data bytes | Relative to current gzip columns |
| ----------------------------- | ---------: | -------------------------------: |
| columns / uncompressed        |  1,959,034 |                           196.8% |
| columns / gzip                |    995,588 |                           100.0% |
| columns / zstd 3              |    957,359 |                            96.2% |
| columns / zstd 9              |    938,176 |                            94.2% |
| columns / zstd 19             |    919,425 |                            92.3% |
| binary-columns / uncompressed |  1,472,470 |                           147.9% |
| binary-columns / gzip         |    874,474 |                            87.8% |
| binary-columns / zstd 3       |    864,886 |                            86.9% |
| binary-columns / zstd 9       |    849,646 |                            85.3% |
| binary-columns / zstd 19      |    841,395 |                            84.5% |
| sqlite-points / uncompressed  |  5,136,384 |                           515.9% |
| sqlite-points / gzip          |  2,924,986 |                           293.8% |
| sqlite-points / zstd 3        |  2,933,778 |                           294.7% |
| sqlite-points / zstd 9        |  2,648,706 |                           266.0% |
| sqlite-points / zstd 19       |  2,560,593 |                           257.2% |
| sqlite-series / uncompressed  |  5,525,504 |                           555.0% |
| sqlite-series / gzip          |    938,844 |                            94.3% |
| sqlite-series / zstd 3        |    902,134 |                            90.6% |
| sqlite-series / zstd 9        |    883,772 |                            88.8% |
| sqlite-series / zstd 19       |    864,270 |                            86.8% |

The SQLite point-row comparison uses integer mantissas, shared CPU/rate exponents, normalized algorithm/profile identifiers and a `WITHOUT ROWID` table ordered by profile, algorithm, workload and length. It receives the same display precision as the compact columns; it is not a larger full-precision control. SQLite retrieval and gzip/zstd decompression are checked byte-for-byte or value-for-value.

The packed-series SQLite comparison stores the current delta/varint byte streams as BLOBs, removing their base64 wrapper while retaining the same metadata and numeric decoder. It supports selecting a profile or algorithm through SQL; individual measurement values remain encoded inside each BLOB. This distinguishes database-container overhead from the effect of numeric encoding.

The binary-columns control removes base64 without SQLite. It stores the same JSON metadata and raw varint streams with a fixed signature and little-endian 32-bit record lengths. Profile and algorithm order come from the metadata. Its complete reconstructed payload is checked against the column payload before compression. This isolates the effect of removing base64 from any database-container effect; it is a size experiment, not a new viewer format.

Whole-file compression requires decompression before a browser SQLite runtime can query these rows. This experiment measures storage, not browser startup, memory or query speed. The comparison databases and compressed files stay outside the repository.

SQLite 3.54.0; zstd 1.5.7. Input SHA-256: `e782fef2b1e36afeb5bb2e703bef463152f136a98fe5b0474e40bf80fdb2147e`.

Reproduce outside hash timing intervals with `python3 mbo/hash/measurements/hash_targets_20261231/compare_formats.py --output /tmp/mbo-format-comparison --zstd-library /path/to/libzstd`.
