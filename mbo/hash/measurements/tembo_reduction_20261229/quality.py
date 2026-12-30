# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Verify and test XOR reductions using cached, pinned SMHasher3 libraries."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import time


PAIRS = ((3, 4), (4, 4), (5, 4), (6, 4), (7, 4), (8, 4), (8, 8), (12, 4), (12, 8), (16, 4), (16, 8))
SMHASHER_REVISION = "6ab4343396fbe0f7a1c7ac4f01d0eb9acffe4202"


def build(repo, smhasher, output, plugin):
    (output / "mbohash.cpp").write_text(plugin)
    cache = smhasher / "build"
    command = ["g++", "-std=c++23", "-O3", "-march=x86-64-v2", "-DNDEBUG", "-DHAVE_THREADS"]
    for path in (cache / "include", repo, smhasher / "include/hashlib", smhasher / "include/common"):
        command.append(f"-I{path}")
    subprocess.run([*command, "-c", str(output / "mbohash.cpp"), "-o", str(output / "mbohash.cpp.o")], check=True)
    shutil.copyfile(cache / "libSMHasher3Hashlib.a", output / "libSMHasher3Hashlib.a")
    subprocess.run(["ar", "r", str(output / "libSMHasher3Hashlib.a"), str(output / "mbohash.cpp.o")], check=True)
    subprocess.run(["g++", "-no-pie", str(cache / "CMakeFiles/SMHasher3.dir/main.cpp.o"),
                    str(cache / "libSMHasher3Tests.a"), str(output / "libSMHasher3Hashlib.a"),
                    "-o", str(output / "SMHasher3")], check=True)


def run(binary, output, pair, phase, endian="default", xor=True):
    name = f"tembo-{pair[0]}-{pair[1]}" + ("-xor" if xor else "")
    command = [str(binary), "--ncpu=2", "--exit-code-on-failure", f"--endian={endian}", name]
    if phase in ("verify", "control"):
        command.insert(1, "--test=Sanity")
    elif phase == "focused":
        command.insert(1, "--test=Sanity,Permutation,SeedZeroes")
    filename = f"{phase}-{pair[0]}_{pair[1]}-{endian}.log"
    started = time.monotonic()
    with (output / filename).open("w") as stream:
        completed = subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT)
    entry = {"configuration": f"tembo_{pair[0]}_{pair[1]}" + ("_X" if xor else ""), "phase": phase,
             "endian": endian, "returncode": completed.returncode, "seconds": time.monotonic() - started,
             "command": command, "log": filename}
    (output / filename.replace(".log", ".json")).write_text(json.dumps(entry, indent=2) + "\n")
    print(json.dumps(entry), flush=True)
    return entry


def quality(repo, smhasher, output, jobs):
    repo, smhasher, output = Path(repo).resolve(), Path(smhasher).resolve(), Path(output).resolve()
    output.mkdir(parents=True, exist_ok=False)
    revision = subprocess.check_output(["git", "-C", str(smhasher), "rev-parse", "HEAD"], text=True).strip()
    if revision != SMHASHER_REVISION:
        raise ValueError("SMHasher3 revision does not match the pinned comparison")
    plugin = (repo / "mbo/hash/measurements/smhasher3/mbohash.cpp").read_text()
    build(repo, smhasher, output, plugin)
    binary = output / "SMHasher3"
    codes = {}
    for pair in PAIRS:
        values = {}
        for endian in ("default", "nondefault"):
            entry = run(binary, output, pair, "verify", endian)
            text = (output / entry["log"]).read_text()
            match = re.search(r"Verification value (LE|BE) 0x([0-9A-Fa-f]+)", text)
            if match is None:
                raise ValueError(f"verification value missing from {entry['log']}")
            values[match[1]] = match[2].upper().zfill(8)
        codes[f"tembo_{pair[0]}_{pair[1]}_X"] = values
        pattern = re.compile(rf"(REGISTER_HASH\(\s*tembo_{pair[0]}_{pair[1]}_xor,.*?\);)", re.DOTALL)
        block = pattern.search(plugin)
        if block is None:
            raise ValueError("XOR plugin registration missing")
        pinned = re.sub(r"(\$\.verification_LE = )(?:0x[0-9A-Fa-f]+|0)", rf"\g<1>0x{values['LE']}", block[0])
        pinned = re.sub(r"(\$\.verification_BE = )(?:0x[0-9A-Fa-f]+|0)", rf"\g<1>0x{values['BE']}", pinned)
        plugin = plugin[:block.start()] + pinned + plugin[block.end():]
    (output / "verification.json").write_text(json.dumps(codes, indent=2) + "\n")
    build(repo, smhasher, output, plugin)
    for pair in PAIRS:
        for xor in (False, True):
            for endian in ("default", "nondefault"):
                entry = run(binary, output, pair, "verify" if xor else "control", endian, xor)
                text = (output / entry["log"]).read_text()
                if (not xor and entry["returncode"]) or not re.search(r"Verification value (LE|BE) 0x[0-9A-Fa-f]+ .*PASS", text):
                    raise ValueError(f"pinned verification failed: {entry['log']}")
    provenance = {"smhasher_revision": revision, "implementation_revision": subprocess.check_output(
        ["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip(),
        "header_sha256": hashlib.sha256((repo / "mbo/hash/hash_tembo.h").read_bytes()).hexdigest(),
        "plugin_sha256": hashlib.sha256(plugin.encode()).hexdigest(), "jobs": jobs,
        "compiler_flags": ["-std=c++23", "-O3", "-march=x86-64-v2", "-DNDEBUG", "-DHAVE_THREADS"]}
    (output / "provenance.json").write_text(json.dumps(provenance, indent=2) + "\n")
    with ThreadPoolExecutor(max_workers=jobs) as executor:
        focused = list(executor.map(lambda pair: run(binary, output, pair, "focused"), PAIRS))
    candidates = [pair for pair, entry in zip(PAIRS, focused) if entry["returncode"] == 0]
    with ThreadPoolExecutor(max_workers=jobs) as executor:
        full = list(executor.map(lambda pair: run(binary, output, pair, "full"), candidates))
    (output / "results.json").write_text(json.dumps({"focused": focused, "full": full}, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", required=True)
    parser.add_argument("--smhasher", required=True, help="pinned source with existing build libraries")
    parser.add_argument("--output", required=True)
    parser.add_argument("--jobs", type=int, default=3)
    arguments = parser.parse_args()
    quality(arguments.repo, arguments.smhasher, arguments.output, arguments.jobs)
