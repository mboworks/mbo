#!/usr/bin/env python3
# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Regression checks for disk eviction and immutable GitHub cache lifecycle."""

import json
import os
import subprocess
import sys
from pathlib import Path
import tempfile
import textwrap
import unittest

sys.path.insert(0, str(Path(__file__).parent))
import bazel_cache


class BazelCacheTest(unittest.TestCase):
    def test_preserves_small_outputs_over_new_large_executable(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            files = [("cas/object", 6, 1), ("ac/object", 2, 2),
                     ("cas/executable", 20, 3), ("ac/executable", 1, 4)]
            for name, size, age in files:
                path = root / name
                path.parent.mkdir(exist_ok=True)
                path.write_bytes(b"x" * size)
                os.utime(path, (age, age))
            self.assertEqual(bazel_cache.trim(root, 9), (29, 9, 1))
            self.assertEqual((root / "cas/object").read_bytes(), b"xxxxxx")
            self.assertEqual((root / "ac/object").read_bytes(), b"xx")
            self.assertFalse((root / "cas/executable").exists())
            self.assertEqual(bazel_cache.trim(root, 9), (9, 9, 0))

    def test_equal_sizes_evict_oldest_first(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "cas").mkdir()
            for name, age in (("old", 1), ("new", 2)):
                path = root / "cas" / name
                path.write_bytes(b"1234")
                os.utime(path, (age, age))
            self.assertEqual(bazel_cache.trim(root, 4), (8, 4, 1))
            self.assertEqual((root / "cas/new").read_bytes(), b"1234")

    def test_cli_budget_and_invalid_limit(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "cas").mkdir()
            (root / "cas/output").write_bytes(b"1234")
            command = [sys.executable, str(Path(bazel_cache.__file__)), str(root)]
            invalid = subprocess.run(command + ["--max-bytes=-1"], capture_output=True, check=False)
            self.assertNotEqual(invalid.returncode, 0)
            self.assertTrue((root / "cas/output").exists())
            subprocess.run(command + ["--max-bytes=2600000000"], capture_output=True, check=True)
            self.assertTrue((root / "cas/output").exists())
            subprocess.run(command + ["--max-bytes=0"], capture_output=True, check=True)
            self.assertFalse((root / "cas/output").exists())

    def test_upload_budget_is_conservative_until_proto_is_measured(self):
        root = Path(__file__).resolve().parent.parent
        save = (root / ".github/actions/bazel-cache-save/action.yml").read_text()
        self.assertIn('default: "600000000"', save)
        self.assertIn('--max-bytes="${CACHE_MAX_BYTES}"', save)

    def test_missing_cache_is_harmless(self):
        with tempfile.TemporaryDirectory() as temporary:
            self.assertEqual(bazel_cache.trim(Path(temporary) / "missing"), (0, 0, 0))

    def test_does_not_follow_symlinks_or_touch_other_files(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "cas").mkdir()
            (root / "keep").write_bytes(b"untouched")
            (root / "cas/link").symlink_to(root / "keep")
            self.assertEqual(bazel_cache.trim(root, 0), (0, 0, 0))
            self.assertEqual((root / "keep").read_bytes(), b"untouched")

    def test_symlinked_cache_partition_cannot_delete_outside_files(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            outside = root / "outside"
            outside.mkdir()
            (outside / "keep").write_bytes(b"untouched")
            cache = root / "cache"
            cache.mkdir()
            (cache / "cas").symlink_to(outside, target_is_directory=True)
            self.assertEqual(bazel_cache.trim(cache, 0), (0, 0, 0))
            self.assertEqual((outside / "keep").read_bytes(), b"untouched")

    def test_cache_metrics_use_portable_names_and_preserve_llvm_selectors(self):
        root = Path(__file__).resolve().parent.parent
        save = (root / ".github/actions/bazel-cache-save/action.yml").read_text()
        bound, record = (textwrap.dedent(step.split("\n    - ", 1)[0])
                         for step in save.split("      run: |\n")[1:])
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            output = directory / "output"
            names = set()
            for selector, version, expected in (
                ("first:major==23", "23.1.8", "clang-23.1.8-first-major-23"),
                ("latest:major==23", "23.1.8", "clang-23.1.8-latest-major-23"),
                ("latest:major==23", "", "clang_latest-major-23"),
            ):
                key = f"bazel-actions-v2-Linux-X64-ubuntu-24.04-bzlmod_clang_{selector}__coverage_bazel-{'a' * 64}-123-1"
                output.write_text("")
                env = dict(os.environ, HOME=temporary, RUNNER_TEMP=temporary, GITHUB_OUTPUT=str(output),
                           CACHE_KEY=key, CACHE_REPORT_CLANG=version, CACHE_MAX_BYTES="600000000",
                           BAZEL_OUTPUT_USER_ROOT="")
                subprocess.run(["bash", "-eo", "pipefail", "-c", "bazel() { :; }\n" + bound],
                               cwd=root, env=env, check=True, stdout=subprocess.PIPE)
                report_id = output.read_text().strip().removeprefix("report_id=")
                self.assertRegex(report_id, "^[a-zA-Z0-9._-]+$")
                self.assertIn(expected, report_id)
                names.add(report_id)
                inventory = [{"id": 1, "key": key, "ref": "refs/heads/main",
                              "sizeInBytes": 42, "createdAt": "2026-12-30T00:00:00Z"}]
                env.update(REPLACEMENT_KEY=key, REPORT_ID=report_id, INVENTORY=json.dumps(inventory))
                mock = 'gh() { [[ "$1 $2" == "cache list" ]] && echo "$INVENTORY"; }\n'
                subprocess.run(["bash", "-eo", "pipefail", "-c", mock + record],
                               cwd=root, env=env, check=True, stdout=subprocess.PIPE)
                metric = json.loads((directory / f"{report_id}.json").read_text())
                self.assertEqual((metric["key"], metric["compressed"]), (key, 42))
            self.assertEqual(len(names), 3)
        self.assertIn("name: cache-metrics-${{ steps.bound.outputs.report_id }}", save)
        self.assertIn("path: ${{ runner.temp }}/${{ steps.bound.outputs.report_id }}.json", save)

    def test_workflows_refresh_only_main_and_release_only_restores(self):
        root = Path(__file__).resolve().parent.parent
        for name, count in (("main", 2), ("test", 1)):
            workflow = (root / f".github/workflows/{name}.yml").read_text()
            self.assertEqual(workflow.count("uses: ./.github/actions/bazel-cache-restore"), count)
            self.assertEqual(workflow.count("uses: ./.github/actions/bazel-cache-save"), count)
            self.assertEqual(workflow.count("!cancelled() && github.ref == 'refs/heads/main'"), count)
            self.assertNotIn("actions/cache/save@", workflow)
        release = (root / ".github/workflows/release.yml").read_text()
        self.assertIn("uses: ./.github/workflows/test.yml", release)
        self.assertIn("bazel_config: coverage", release)
        self.assertNotIn("actions/cache/save", release)
        restore = (root / ".github/actions/bazel-cache-restore/action.yml").read_text()
        for value in ("github.run_id", "github.run_attempt", "runner.arch", "inputs.namespace"):
            self.assertIn(value, restore)
        save = (root / ".github/actions/bazel-cache-save/action.yml").read_text()
        self.assertLess(save.index('shutdown'), save.index("tools/bazel_cache.py"))
        self.assertLess(save.index("tools/bazel_cache.py"), save.index("actions/cache/save@"))
        self.assertLess(save.index("actions/cache/save@"), save.index("--replacement-key"))
        self.assertIn("--output_user_root=", save)
        self.assertIn("--ref refs/heads/main", save)
        cleanup = (root / ".github/workflows/cache_cleanup.yml").read_text()
        self.assertIn("ref: main", cleanup)
        self.assertNotIn("CACHE_ACCESS", cleanup)


if __name__ == "__main__":
    unittest.main()
