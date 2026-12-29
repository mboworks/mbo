# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Retain the exact raw rounds emitted by compare.py as a compressed artifact."""

import argparse
import json
import lzma
from pathlib import Path


def pack(directory, output):
    directory = Path(directory)
    provenance = json.loads((directory / "provenance.json").read_text())
    runs = [{"variant": command["variant"], "round": command["round"],
             "result": json.loads((directory / command["raw"]).read_text())}
            for command in provenance["commands"]]
    if len(runs) != 18 or {(run["variant"], run["round"]) for run in runs} != {
            (variant, repetition) for variant in ("baseline", "candidate") for repetition in range(9)}:
        raise ValueError("expected nine complete paired rounds")
    for part in range(3):
        rounds = list(range(part * 3, part * 3 + 3))
        retained = [run for run in runs if run["round"] in rounds]
        context = {**provenance, "rounds_in_part": rounds}
        with lzma.open(f"{output}-{part}.json.xz", "wt", preset=6) as stream:
            json.dump({"provenance": context, "runs": retained}, stream, separators=(",", ":"))
            stream.write("\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory")
    parser.add_argument("output", help="output prefix; writes PREFIX-0.json.xz through PREFIX-2.json.xz")
    arguments = parser.parse_args()
    pack(arguments.directory, arguments.output)
