# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Build actual candidate SMHasher3 registrations and retain staged quality evidence."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import lzma
from pathlib import Path
import re
import subprocess
import time


SMHASHER_REVISION = "6ab4343396fbe0f7a1c7ac4f01d0eb9acffe4202"


def build(repo, smhasher, output, plugin):
    (output / "mbohash.cpp").write_text(plugin)
    cache = smhasher / "build"
    args = ["g++", "-std=c++23", "-O3", "-march=x86-64-v2", "-DNDEBUG", "-DHAVE_THREADS"]
    for path in (cache / "include", repo, smhasher / "include/hashlib", smhasher / "include/common"):
        args.append(f"-I{path}")
    subprocess.run([*args, "-c", str(output / "mbohash.cpp"), "-o", str(output / "mbohash.cpp.o")], check=True)
    subprocess.run(["g++", "-no-pie", str(cache / "CMakeFiles/SMHasher3.dir/main.cpp.o"),
                    str(cache / "libSMHasher3Tests.a"), str(output / "mbohash.cpp.o"),
                    str(cache / "libSMHasher3Hashlib.a"),
                    "-o", str(output / "SMHasher3")], check=True)


def run(output, name, phase, endian="default"):
    command = [str(output / "SMHasher3"), "--ncpu=2", "--exit-code-on-failure",
               f"--endian={endian}", "fambo-search-" + name.replace("_", "-")]
    if phase in ("fingerprint", "verify"):
        command.insert(1, "--test=Sanity")
    elif phase == "focused":
        command.insert(1, "--test=Sanity,TwoBytes,Permutation,SeedZeroes")
    filename = f"{phase}-{name}-{endian}.log"
    sidecar = output / filename.replace(".log", ".json")
    if sidecar.exists():
        raise ValueError(f"refusing to overwrite completed evidence: {sidecar}")
    started = time.monotonic()
    with (output / filename).open("w") as stream:
        result = subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT)
    entry = {"candidate": name, "phase": phase, "endian": endian, "returncode": result.returncode,
             "seconds": time.monotonic() - started, "command": command, "log": filename}
    sidecar.write_text(json.dumps(entry, indent=2) + "\n")
    print(json.dumps(entry), flush=True)
    return entry


def prepare(repo, smhasher, output, jobs, manifest=None, header=None, base_revision=None, extra_source=()):
    output.mkdir(parents=True, exist_ok=False)
    revision = subprocess.check_output(["git", "-C", str(smhasher), "rev-parse", "HEAD"], text=True).strip()
    if revision != SMHASHER_REVISION:
        raise ValueError("SMHasher3 revision mismatch")
    source = repo / "mbo/hash/measurements/fambo_search_20261230"
    specs = json.loads((manifest or source / "confirmation-candidates.json").read_text())
    entries = [("rapid", "::mbo::hash::rapidhash::Algorithm"), ("fambo", "::mbo::hash::fambo::Algorithm")]
    entries += [(spec["name"], spec["cpp_type"])
                for index, spec in enumerate(specs)]
    plugin = (repo / "mbo/hash/measurements/smhasher3/mbohash.cpp").read_text()
    plugin += '''
#include "mbo/hash/measurements/fambo_search_20261230/registry.h"
#include "mbo/hash/hash_rapidhash.h"
template<bool bswap, typename Algo>
static void FamboSearchHash(const void* input, size_t length, seed_t seed, void* output) {
  const std::string_view key(static_cast<const char*>(input),length);
  PUT_U64<bswap>(Algo::GetHash64(key,seed),static_cast<uint8_t*>(output),0);
}
'''
    for name, algo in entries:
        plugin += f'''
REGISTER_HASH(fambo_search_{name},
 $.desc = "Fambo research {name}; actual constexpr-compatible implementation",
 $.hash_flags = 0,
 $.impl_flags = FLAG_IMPL_MULTIPLY_64_128 | FLAG_IMPL_CANONICAL_LE,
 $.bits = 64,
 $.verification_LE = 0,
 $.verification_BE = 0,
 $.hashfn_native = FamboSearchHash<false,{algo}>,
 $.hashfn_bswap = FamboSearchHash<true,{algo}>);
'''
    if header:
        plugin = plugin.replace("mbo/hash/measurements/fambo_search_20261230/registry.h", header)
    build(repo, smhasher, output, plugin)
    tasks = [(name, endian) for name, _ in entries for endian in ("default", "nondefault")]
    with ThreadPoolExecutor(max_workers=jobs) as executor:
        fingerprints = list(executor.map(lambda task: run(output, task[0], "fingerprint", task[1]), tasks))
    verification = {}
    for entry in fingerprints:
        text = (output / entry["log"]).read_text()
        match = re.search(r"Verification value (LE|BE) 0x([0-9A-Fa-f]+)", text)
        if not match:
            raise ValueError(f"verification absent from {entry['log']}")
        verification.setdefault(entry["candidate"], {})[match[1]] = match[2].upper().zfill(8)
    for name, values in verification.items():
        pattern = re.compile(rf"(REGISTER_HASH\(fambo_search_{name},.*?\);)", re.DOTALL)
        block = pattern.search(plugin)
        pinned = re.sub(r"(\$\.verification_LE = )0", rf"\g<1>0x{values['LE']}", block[0])
        pinned = re.sub(r"(\$\.verification_BE = )0", rf"\g<1>0x{values['BE']}", pinned)
        plugin = plugin[:block.start()] + pinned + plugin[block.end():]
    build(repo, smhasher, output, plugin)
    with ThreadPoolExecutor(max_workers=jobs) as executor:
        verified = list(executor.map(lambda task: run(output, task[0], "verify", task[1]), tasks))
    for entry in verified:
        text = (output / entry["log"]).read_text()
        if not re.search(r"Verification value (LE|BE) 0x[0-9A-Fa-f]+ .*PASS", text):
            raise ValueError("pinned verification mismatch")
    (output / "verification.json").write_text(json.dumps(verification, indent=2) + "\n")
    files = sorted((repo / "mbo/hash").glob("*.h"))
    files += [repo / header, manifest or source / "confirmation-candidates.json"]
    files += [repo / name for name in extra_source]
    files = sorted(set(path.resolve() for path in files))
    with lzma.open(output / "candidate-sources.json.xz", "wt") as stream:
        stream.write(json.dumps({str(path.relative_to(repo)): path.read_text() for path in files}, sort_keys=True))
    provenance = {"smhasher_revision": revision, "base_revision": base_revision or subprocess.check_output(
        ["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip(),
        "compiler": subprocess.check_output(["g++", "--version"], text=True),
        "candidate_sources": {str(path.relative_to(repo)): hashlib.sha256(path.read_bytes()).hexdigest() for path in files},
        "plugin_sha256": hashlib.sha256(plugin.encode()).hexdigest(), "binary_sha256": hashlib.sha256((output / "SMHasher3").read_bytes()).hexdigest(), "jobs": jobs,
        "test_library_sha256": hashlib.sha256((smhasher / "build/libSMHasher3Tests.a").read_bytes()).hexdigest(),
        "hash_library_sha256": hashlib.sha256((smhasher / "build/libSMHasher3Hashlib.a").read_bytes()).hexdigest(),
        "test_main_sha256": hashlib.sha256((smhasher / "build/CMakeFiles/SMHasher3.dir/main.cpp.o").read_bytes()).hexdigest(),
        "flags": ["-std=c++23", "-O3", "-march=x86-64-v2", "-DNDEBUG", "-DHAVE_THREADS"]}
    (output / "provenance.json").write_text(json.dumps(provenance, indent=2) + "\n")
    (output / "sanity-results.json").write_text(json.dumps(verified, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--smhasher", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--phase", choices=("prepare", "focused", "full"), required=True)
    parser.add_argument("--candidates", help="comma-separated recorded candidate identifiers")
    parser.add_argument("--jobs", type=int, default=3)
    parser.add_argument("--manifest", type=Path)
    parser.add_argument("--header", default="mbo/hash/measurements/fambo_search_20261230/fambo_candidate.h")
    parser.add_argument("--base-revision", help="base commit for an archived source-only checkout")
    parser.add_argument("--extra-source", action="append", default=[], help="additional transitive source to retain")
    args = parser.parse_args()
    if args.phase == "prepare":
        prepare(args.repo.resolve(), args.smhasher.resolve(), args.output.resolve(), args.jobs, args.manifest, args.header,
                args.base_revision, args.extra_source)
    else:
        if not args.candidates:
            parser.error("testing phases require an explicit candidate list")
        with ThreadPoolExecutor(max_workers=args.jobs) as executor:
            results = list(executor.map(lambda name: run(args.output.resolve(), name, args.phase), args.candidates.split(",")))
        (args.output / f"{args.phase}-results.json").write_text(json.dumps(results, indent=2) + "\n")
