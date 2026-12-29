# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Measure the disabled/enabled Tembo length modes together in nine rounds."""

import argparse
import datetime
import hashlib
import json
import lzma
import os
from pathlib import Path
import platform
import subprocess


def measure(binary, output, revision, header, harness):
    binary, output = Path(binary).resolve(), Path(output)
    directory = output.parent / f"{output.name}-runs"
    directory.mkdir(parents=True, exist_ok=False)
    environment = {**os.environ, "MBO_HASH_BENCHMARK_FULL": "1", "MBO_HASH_BENCHMARK_TEMBO_LENGTH": "1"}
    provenance = {
        "host": platform.platform(), "architecture": platform.machine(), "revision": revision,
        "started": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "binary_sha256": hashlib.sha256(binary.read_bytes()).hexdigest(),
        "header_sha256": hashlib.sha256(Path(header).read_bytes()).hexdigest(),
        "harness_sha256": hashlib.sha256(Path(harness).read_bytes()).hexdigest(),
        "modes": {"unsuffixed": "disabled", "_L": "enabled"},
        "repetitions": 9, "minimum_time": "0.01s", "environment": {
            key: environment[key] for key in ("MBO_HASH_BENCHMARK_FULL", "MBO_HASH_BENCHMARK_TEMBO_LENGTH")},
        "aggregation": "mean of fastest 3 CPU-time samples; throughput highest 3 samples",
        "commands": [],
    }
    runs = []
    for repetition in range(9):
        raw = directory / f"round-{repetition}.json"
        command = [str(binary), "--benchmark_filter=^BmHash64(Throughput)?<tembo_[345]_4(_L)?>/",
                   "--benchmark_repetitions=1", "--benchmark_min_time=0.01s",
                   "--benchmark_min_warmup_time=0.002", "--benchmark_enable_random_interleaving=true",
                   "--benchmark_out_format=json", f"--benchmark_out={raw}"]
        with (directory / f"round-{repetition}.log").open("w") as stream:
            subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT, env=environment, check=True)
        runs.append({"round": repetition, "result": json.loads(raw.read_text())})
        provenance["commands"].append(command)
        print(f"length modes: round {repetition + 1}/9", flush=True)
    provenance["ended"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
    (directory / "provenance.json").write_text(json.dumps(provenance, indent=2) + "\n")
    for part in range(3):
        rounds = list(range(part * 3, part * 3 + 3))
        with lzma.open(f"{output}-{part}.json.xz", "wt", preset=6) as stream:
            json.dump({"provenance": provenance,
                       "runs": [run for run in runs if run["round"] in rounds]}, stream, separators=(",", ":"))
            stream.write("\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", required=True)
    parser.add_argument("--output", required=True, help="PREFIX for three PREFIX-N.json.xz artifacts")
    parser.add_argument("--revision", required=True)
    parser.add_argument("--header", required=True)
    parser.add_argument("--harness", required=True)
    arguments = parser.parse_args()
    measure(arguments.binary, arguments.output, arguments.revision, arguments.header, arguments.harness)
