# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Capture nine matched rounds of multiply and XOR Tembo reductions."""

import argparse
import datetime
import hashlib
import json
import lzma
import os
from pathlib import Path
import platform
import subprocess


TEMBO = ("tembo_3_4", "tembo_4_4", "tembo_5_4", "tembo_6_4", "tembo_7_4", "tembo_8_4", "tembo_8_8",
         "tembo_12_4", "tembo_12_8", "tembo_16_4", "tembo_16_8")
ALGORITHMS = ("fambo", "rapidhash", *TEMBO, *(f"{name}_X" for name in TEMBO))
SOURCES = ("MODULE.bazel", "mbo/hash/hash.h", "mbo/hash/hash_benchmark.cc", "mbo/hash/hash_dumbo.h",
           "mbo/hash/hash_extra.h", "mbo/hash/hash_fambo.h", "mbo/hash/hash_internal_util.h",
           "mbo/hash/hash_mumbo.h", "mbo/hash/hash_tembo.h", "mbo/hash/hash_test_util.h", "mbo/hash/hash_types.h")


def capture(binary, output, source):
    binary, output, source = Path(binary).resolve(), Path(output), Path(source).resolve()
    directory = output.parent / f"{output.name}-runs"
    directory.mkdir(parents=True, exist_ok=False)
    revision = subprocess.check_output(["git", "-C", str(source), "rev-parse", "HEAD"], text=True).strip()
    subprocess.run(["git", "-C", str(source), "diff", "--exit-code", "HEAD", "--", *SOURCES],
                   stdout=subprocess.DEVNULL, check=True)
    snapshots = {name: (source / name).read_text() for name in SOURCES}
    environment = {**os.environ, "MBO_HASH_BENCHMARK_FULL": "1", "MBO_HASH_BENCHMARK_TEMBO_LENGTH": "0",
                   "MBO_HASH_BENCHMARK_TEMBO_REDUCTION": "1"}
    provenance = {
        "revision": revision, "host": platform.platform(), "architecture": platform.machine(),
        "started": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "binary_sha256": hashlib.sha256(binary.read_bytes()).hexdigest(),
        "sources": {name: hashlib.sha256(text.encode()).hexdigest() for name, text in snapshots.items()},
        "algorithms": list(ALGORITHMS), "repetitions": 9,
        "aggregation": "mean fastest three CPU samples; mean highest three throughput samples",
        "environment": {key: environment[key] for key in ("MBO_HASH_BENCHMARK_FULL", "MBO_HASH_BENCHMARK_TEMBO_LENGTH",
                                                                        "MBO_HASH_BENCHMARK_TEMBO_REDUCTION")},
        "commands": [],
    }
    runs = []
    for repetition in range(9):
        raw = directory / f"round-{repetition}.json"
        command = [str(binary), f"--benchmark_filter=^BmHash64(Throughput)?<({'|'.join(ALGORITHMS)})>/",
                   "--benchmark_repetitions=1", "--benchmark_min_time=0.01s",
                   "--benchmark_min_warmup_time=0.002", "--benchmark_enable_random_interleaving=true",
                   "--benchmark_out_format=json", f"--benchmark_out={raw}"]
        with (directory / f"round-{repetition}.log").open("w") as stream:
            subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT, env=environment, check=True)
        runs.append({"round": repetition, "result": json.loads(raw.read_text())})
        provenance["commands"].append(command)
        print(f"{output.name}: round {repetition + 1}/9", flush=True)
    provenance["ended"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    (directory / "provenance.json").write_text(json.dumps(provenance, indent=2) + "\n")
    for part in range(3):
        with lzma.open(f"{output}-{part}.json.xz", "wt", preset=6) as stream:
            json.dump({"provenance": provenance, "runs": runs[part * 3:part * 3 + 3]},
                      stream, separators=(",", ":"))
            stream.write("\n")
    with lzma.open(f"{output}-sources.json.xz", "wt", preset=6) as stream:
        json.dump(snapshots, stream, separators=(",", ":"))
        stream.write("\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", required=True)
    parser.add_argument("--output", required=True, help="PREFIX for three PREFIX-N.json.xz artifacts")
    parser.add_argument("--source", required=True)
    arguments = parser.parse_args()
    capture(arguments.binary, arguments.output, arguments.source)
