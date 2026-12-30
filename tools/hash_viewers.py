# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Stage interactive hash comparisons from main for both Pages publishers."""

import argparse
from pathlib import Path
import shutil


# Each live URL has a corresponding standalone file in the release snapshot.
VIEWERS = {
    "hash/": "mbo/hash/measurements/hash_visualizer.html",
    "hash/fambo-20261229/": "mbo/hash/measurements/fambo_comparison_20261229/visualizer.html",
    "hash/tembo-20261229/": "mbo/hash/measurements/tembo_reduction_20261229/visualizer.html",
}


def stage(output):
    source = Path(__file__).resolve().parent.parent
    for route, name in VIEWERS.items():
        target = output / route / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / name, target)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    stage(parser.parse_args().output)
