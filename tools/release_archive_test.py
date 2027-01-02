# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Reject archive-local references to content removed by release packaging."""

from pathlib import Path
import json
import tempfile
import unittest

import release_archive as archive


class ReleaseArchiveTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        return path

    def test_shared_exclusions_cover_nested_measurements_and_only_hash_research(self):
        for name in ("mbo/hash/measurements", "mbo/future/deep/measurements/data/raw.gz",
                     ".bazelrc", ".bazelignore", "tools/helper.py", "mbo/hash/experimental/hash_tembo.h",
                     "bazelmod/BUILD.bazel", "bazelmod/clang_tidy_targets.bzl", "MODULE.bazel.orig"):
            with self.subTest(name=name):
                self.assertTrue(archive.excluded(name))
        for name in ("mbo/container/experimental/frozen_map.h", "mbo/measurements.h",
                     "cmake/generate_test.py", "bazelmod/dev.MODULE.bazel", "bazelmod/llvm.MODULE.bazel"):
            with self.subTest(name=name):
                self.assertFalse(archive.excluded(name))

    def test_relocates_inline_reference_image_and_html_links_to_matching_tag(self):
        for target in ("mbo/hash/measurements/report.md", "mbo/hash/measurements/file name.json",
                       "mbo/hash/measurements/chart.svg", "mbo/hash/measurements/chart.png",
                       "tools/helper.py", "mbo/hash/experimental/hash_tembo.h"):
            self.write(target, "")
        document = self.write("mbo/hash/README.md", """# Hash
[Report](measurements/report.md#results)
[Data][data]
[data]: <measurements/file%20name.json> "capture"
![Plot](measurements/chart.svg)
<img src="measurements/chart.png" alt="plot">
<a href="../../tools/helper.py">tool</a>
`experimental/hash_tembo.h`
[Existing `experimental/hash_tembo.h` link](experimental/hash_tembo.h)
""")
        archive.prepare(self.root, "0.16.1")
        result = document.read_text()
        for target in ("mbo/hash/measurements/report.md#results", "mbo/hash/measurements/file%20name.json",
                       "tools/helper.py", "mbo/hash/experimental/hash_tembo.h"):
            self.assertIn("https://github.com/mboworks/mbo/blob/0.16.1/" + target, result)
        self.assertIn("https://raw.githubusercontent.com/mboworks/mbo/0.16.1/mbo/hash/measurements/chart.svg", result)
        self.assertIn("https://raw.githubusercontent.com/mboworks/mbo/0.16.1/mbo/hash/measurements/chart.png", result)
        self.assertIn("[`experimental/hash_tembo.h`](https://", result)
        self.assertNotIn("[Existing [", result)
        self.assertEqual(archive.reference_errors(self.root), [])

    def test_keeps_public_links_external_links_anchors_and_fenced_examples(self):
        self.write("mbo/hash/hash.h", "")
        text = """# Hash
[Header](hash.h#api)
[Remote](https://example.com/measurements/report.md)
[Section](#quality)
`[literal](not-a-file.md)`
```md
[Example](measurements/example.md)
```
~~~md
[Example](missing.md)
~~~
"""
        path = self.write("mbo/hash/README.md", text)
        archive.prepare(self.root, "0.16.1")
        self.assertEqual(path.read_text(), text)
        self.assertEqual(archive.reference_errors(self.root), [])

    def test_rejects_missing_local_links_and_paths_outside_archive(self):
        for link in ("measurements/missing.md", "not-present.md", "../outside.md", "tools/helper.py"):
            with self.subTest(link=link):
                self.write("README.md", f"[Broken]({link})\n")
                with self.assertRaisesRegex(ValueError, "README.md:1: missing local documentation target"):
                    archive.verify_references(self.root)

    def test_excluded_local_targets_are_invalid_even_before_removal(self):
        self.write("tools/helper.py", "")
        self.write("README.md", "[Tool](tools/helper.py)\n")
        with self.assertRaisesRegex(ValueError, "dangling local references"):
            archive.verify_references(self.root)
        archive.prepare(self.root, "0.16.1")
        archive.verify_references(self.root)

    def test_checks_local_bazel_labels_and_input_paths_without_external_false_positives(self):
        path = self.write("mbo/hash/BUILD.bazel", "")
        for label in ("//tools:helper", "//mbo/hash/measurements", "//mbo/hash/experimental:tembo",
                      ":measurements/raw.json", "measurements/raw.json", "../hash/experimental/hash_tembo.h"):
            with self.subTest(label=label):
                path.write_text(f'cc_library(name="x", srcs=["{label}"])\n')
                with self.assertRaisesRegex(ValueError, "Bazel reference targets excluded content"):
                    archive.verify_references(self.root)
        path.write_text('load("@bazel_tools//tools/build_defs/repo:http.bzl", "http_archive")\n'
                        '# //tools:example\ncc_library(name="x", srcs=["hash.h"])\n')
        archive.verify_references(self.root)

    def test_checks_cpp_includes_in_headers_sources_and_include_fragments(self):
        for file, include in (("mbo/hash/hash.h", "mbo/hash/experimental/hash_tembo.h"),
                              ("mbo/hash/hash.cc", "measurements/data.h"),
                              ("mbo/hash/hash.inc", "../../tools/helper.h")):
            with self.subTest(file=file):
                path = self.write(file, f'#include "{include}"\n')
                with self.assertRaisesRegex(ValueError, r"C\+\+ include targets excluded content"):
                    archive.verify_references(self.root)
                path.unlink()
        self.write("mbo/hash/hash.h", '#include <version>\n#include "absl/hash/hash.h"\n')
        archive.verify_references(self.root)

    def test_checks_cmake_source_paths_in_all_known_source_directory_forms(self):
        for expression in ("${MBO_SOURCE_DIR}/tools/helper.py",
                           "${CMAKE_CURRENT_LIST_DIR}/../tools/helper.py",
                           "${CMAKE_CURRENT_SOURCE_DIR}/../mbo/hash/measurements/data.json"):
            with self.subTest(expression=expression):
                self.write("cmake/extra.cmake", f'file(READ "{expression}" data)\n')
                with self.assertRaisesRegex(ValueError, "CMake path targets excluded content"):
                    archive.verify_references(self.root)

    def test_checks_shell_labels_without_treating_comments_as_dependencies(self):
        path = self.write("example.sh", "# //tools:example\nbazel run @other//tools:helper\n")
        archive.verify_references(self.root)
        path.write_text("bazel run //tools:helper\n")
        with self.assertRaisesRegex(ValueError, "shell Bazel label targets excluded content"):
            archive.verify_references(self.root)

    def test_checks_reference_links_and_html_resources(self):
        for text in ('[report]: missing.md "title"\n', '<img src="missing.png">\n',
                     '[Report](<missing%20file.md>)\n'):
            with self.subTest(text=text):
                self.write("README.md", text)
                self.assertEqual(len(archive.reference_errors(self.root)), 1)

    def test_excluded_content_is_not_scanned_and_fixture_strings_are_not_dependencies(self):
        self.write("mbo/hash/measurements/README.md", "[Example](missing.md)\n")
        self.write("tools/helper.py", '#include "mbo/hash/experimental/hash_tembo.h"\n')
        self.write("cmake/generate_test.py", 'fixtures = ["mbo/hash/experimental", "measurements"]\n')
        archive.verify_references(self.root)

    def test_invalid_release_revision_is_rejected_before_rewriting(self):
        path = self.write("README.md", "[Tool](tools/helper.py)\n")
        for revision in ("main", "../bad", "0.16.1/new"):
            with self.subTest(revision=revision):
                with self.assertRaisesRegex(ValueError, "numeric version"):
                    archive.prepare(self.root, revision)
                self.assertEqual(path.read_text(), "[Tool](tools/helper.py)\n")

    def test_missing_source_link_is_not_hidden_by_conversion_to_a_remote_url(self):
        path = self.write("README.md", "[Missing tool](tools/missing.py)\n")
        with self.assertRaisesRegex(ValueError, "cannot relocate missing source target"):
            archive.prepare(self.root, "0.16.1")
        self.assertEqual(path.read_text(), "[Missing tool](tools/missing.py)\n")

    def test_manifested_generated_viewers_link_to_versioned_published_files(self):
        self.write("release-site.json", json.dumps({
            "generated_files": "mbo/hash/measurements/generated-files.json",
            "files": {"mbo/hash/measurements/viewer.html": "hash/viewer.html"},
        }))
        self.write("mbo/hash/measurements/generated-files.json", json.dumps({
            "mbo/hash/measurements/viewer.html": "a" * 64,
            "mbo/hash/measurements/other.html": "b" * 64,
        }))
        path = self.write("mbo/hash/README.md", "[Viewer](measurements/viewer.html#config=m5)\n"
                          "[Other](measurements/other.html)\n")
        archive.prepare(self.root, "0.16.1")
        self.assertIn("https://mboworks.github.io/mbo/site/tag/0.16.1/hash/viewer.html#config=m5", path.read_text())
        self.assertIn("https://mboworks.github.io/mbo/site/tag/0.16.1/mbo/hash/measurements/other.html", path.read_text())
        archive.verify_references(self.root)

    def test_publication_manifest_does_not_allow_unknown_missing_source_files(self):
        self.write("release-site.json", json.dumps({"files": {"tools/missing.py": "missing.py"}}))
        self.write("README.md", "[Missing](tools/missing.py)\n")
        with self.assertRaisesRegex(ValueError, "cannot relocate missing source target"):
            archive.prepare(self.root, "0.16.1")


if __name__ == "__main__":
    unittest.main()
