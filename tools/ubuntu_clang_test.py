#!/usr/bin/env python3
# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Execute the reusable runner's compiler selection and probe checks."""

import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import textwrap
import unittest

WORKFLOW = (
    Path(__file__).resolve().parents[1] / ".github/workflows/test.yml"
).read_text()


def step_script(name):
    step = WORKFLOW.split(f"      - name: {name}\n", 1)[1].split("\n      - ", 1)[0]
    script = step.split("        run: ", 1)[1]
    return textwrap.dedent(script[2:]) if script.startswith("|\n") else script


class UbuntuClangTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        (self.root / ".bazelversion").write_text("9.3.2\n")
        self.environment_file = self.root / "environment"
        self.arguments = self.root / "arguments.json"
        executable = self.root / "bazel"
        executable.write_text(
            f"#!{sys.executable}\n"
            "import json, os, pathlib, sys\n"
            "if sys.argv[1:] == ['--version']:\n"
            "    print('bazel 9.3.2')\n"
            "else:\n"
            "    pathlib.Path(os.environ['ARGUMENTS']).write_text(json.dumps(sys.argv[1:]))\n"
            "    print(os.environ['COMPILER_REPORT'])\n"
        )
        executable.chmod(0o755)
        self.environment = dict(
            os.environ,
            PATH=f"{self.root}{os.pathsep}{os.environ['PATH']}",
            GITHUB_ENV=str(self.environment_file),
            ARGUMENTS=str(self.arguments),
        )

    def run_step(
        self,
        name,
        compiler="clang-system",
        version="22",
        bazel_config="opt",
        **environment,
    ):
        inputs = dict(
            compiler=compiler,
            llvm_version=version,
            gcc_version="",
            bazel_config=bazel_config,
            bazel_version="",
        )
        script = re.sub(
            r"\$\{\{inputs\.(\w+)\}\}",
            lambda match: inputs[match[1]],
            step_script(name),
        )
        return subprocess.run(
            ["bash", "-eo", "pipefail", "-c", script],
            cwd=self.root,
            env=dict(self.environment, **environment),
            capture_output=True,
            text=True,
            check=False,
        )

    def select_compiler(self):
        result = self.run_step("Setup")
        self.assertEqual(result.returncode, 0, result.stderr)
        for line in self.environment_file.read_text().splitlines():
            key, value = line.split("=", 1)
            self.environment[key] = value

    def test_distribution_compiler_is_used_without_hermetic_registration(self):
        self.select_compiler()
        self.assertEqual(self.environment["CC"], "/usr/bin/clang-22")
        self.assertEqual(self.environment["CXX"], "/usr/bin/clang++-22")
        result = self.run_step(
            "Show compiler",
            COMPILER_REPORT="Compiler: Clang\nCompiler version: 22.1.8\n",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        arguments = json.loads(self.arguments.read_text())
        self.assertIn("--repo_env=CC=/usr/bin/clang-22", arguments)
        self.assertIn("--repo_env=CXX=/usr/bin/clang++-22", arguments)
        self.assertFalse(
            any(
                argument.startswith("--//mbo/mope:clang_format=")
                for argument in arguments
            )
        )
        self.assertIn("--linkopt=-fuse-ld=lld", arguments)
        self.assertIn("--host_linkopt=-fuse-ld=lld", arguments)
        self.assertNotIn("--config=clang", arguments)
        self.assertIn("opt", arguments)

    def test_compiler_probe_rejects_gcc_fallback(self):
        self.select_compiler()
        result = self.run_step(
            "Show compiler", COMPILER_REPORT="Compiler: GCC\nCompiler version: 15.2.0\n"
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Expected compiler prefix", result.stdout)

    def test_compiler_probe_rejects_wrong_clang_major(self):
        self.select_compiler()
        result = self.run_step(
            "Show compiler",
            COMPILER_REPORT="Compiler: Clang\nCompiler version: 21.1.8\n",
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Expected distribution Clang major version 22", result.stdout)

    def test_container_checkout_trusts_only_its_workspace(self):
        workspace = self.root / "workspace"
        subprocess.run(["git", "init", str(workspace)], check=True, capture_output=True)
        system_configuration = self.root / "system-gitconfig"
        system_configuration.write_text("[safe]\n\tdirectory = *\n")
        environment = dict(
            self.environment,
            GIT_CONFIG_GLOBAL=str(self.root / "gitconfig"),
            GIT_CONFIG_NOSYSTEM="1",
            GIT_CONFIG_SYSTEM=str(system_configuration),
            GIT_CONFIG_COUNT="0",
            GIT_TEST_ASSUME_DIFFERENT_OWNER="1",
            GITHUB_WORKSPACE=str(workspace),
        )

        def repository_status():
            return subprocess.run(
                ["git", "status", "--short"],
                cwd=workspace,
                env=environment,
                capture_output=True,
                check=False,
            )

        environment.pop("GIT_CONFIG_PARAMETERS", None)
        self.assertNotEqual(repository_status().returncode, 0)
        result = self.run_step("Trust the container checkout", **environment)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(repository_status().returncode, 0)
        configuration = (self.root / "gitconfig").read_text()
        self.assertIn(str(workspace), configuration)
        self.assertNotIn("*", configuration)

    def test_hermetic_setup_preserves_pinned_compiler_and_runtimes(self):
        module = self.root / "bazelmod/llvm.MODULE.bazel"
        module.parent.mkdir()
        module.write_text(
            (
                Path(__file__).resolve().parents[1] / "bazelmod/llvm.MODULE.bazel"
            ).read_text()
        )
        original = module.read_bytes()
        result = self.run_step("Setup", compiler="clang", version="23.1.8")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(module.read_bytes(), original)
        self.assertIn('glibc_version = "2.28"', module.read_text())
        self.assertIn('llvm_source = "prefer-hermetic"', module.read_text())

    def test_msan_selects_and_checks_matching_compiler(self):
        uname = self.root / "uname"
        uname.write_text(
            '#!/bin/sh\ncase "$1" in -s) echo Linux;; -m) echo x86_64;; esac\n'
        )
        uname.chmod(0o755)
        module = self.root / "bazelmod/llvm.MODULE.bazel"
        module.parent.mkdir()
        result = self.run_step(
            "Setup", compiler="clang", version="", bazel_config="msan"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        for line in self.environment_file.read_text().splitlines():
            key, value = line.split("=", 1)
            self.environment[key] = value
        self.assertIn("--config=msan", self.environment["BAZEL_ARGS"])
        for version, succeeds in (("23.1.8", True), ("22.1.8", False)):
            with self.subTest(version=version):
                result = self.run_step(
                    "Show compiler",
                    compiler="clang",
                    version="23.1.8",
                    bazel_config="msan",
                    COMPILER_REPORT=f"Compiler: Clang\nCompiler version: {version}\n",
                )
                self.assertEqual(result.returncode == 0, succeeds, result.stdout)

    def test_compiler_selector_checks_the_major(self):
        for selection in ("first:major==23", "latest:major==23"):
            result = self.run_step("Setup", compiler="clang", version=selection)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("--repo_env=LLVM_VERSION=" + selection, self.environment_file.read_text())
            for version in ("23.1.8", "22.1.8", "230.1.8"):
                self.environment_file.write_text("")
                result = self.run_step(
                    "Show compiler", compiler="clang", version=selection,
                    COMPILER_REPORT=f"Compiler: Clang\nCompiler version: {version}\n",
                )
                self.assertEqual(result.returncode == 0, version == "23.1.8", result.stdout)
                expected = "CACHE_REPORT_CLANG=23.1.8\n" if version == "23.1.8" else ""
                self.assertEqual(self.environment_file.read_text(), expected)

    def test_msan_rejects_distribution_compiler(self):
        result = self.run_step("Setup", bazel_config="msan")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("MemorySanitizer requires hermetic Clang", result.stdout)

    def test_sdk_cleanup_clears_bazel_android_autodetection(self):
        action = (
            Path(__file__).resolve().parents[1]
            / ".github/actions/prepare-llvm/action.yml"
        ).read_text()
        script = textwrap.dedent(action.split("      run: |\n", 1)[1])
        # Do not remove any SDKs in this test; verify the environment handoff.
        sudo = self.root / "sudo"
        sudo.write_text("#!/bin/sh\nexit 0\n")
        sudo.chmod(0o755)
        result = subprocess.run(
            ["bash", "-eo", "pipefail", "-c", script],
            cwd=self.root,
            env=dict(self.environment, ANDROID_HOME="/unused/sdk"),
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        environment = dict(
            line.split("=", 1)
            for line in self.environment_file.read_text().splitlines()
        )
        self.assertEqual(environment["ANDROID_HOME"], "")
        self.assertEqual(environment["ANDROID_SDK_ROOT"], "")

    def test_existing_hermetic_mode_still_registers_its_toolchain(self):
        result = self.run_step("Setup", compiler="clang", version="")
        self.assertEqual(result.returncode, 0, result.stderr)
        environment = self.environment_file.read_text()
        self.assertIn("--config=clang", environment)
        self.assertNotIn("--repo_env=CC=", environment)


if __name__ == "__main__":
    unittest.main()
