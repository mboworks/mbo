# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Prepare archive-only documentation and check retained local references."""

import argparse
import ast
import io
import json
from pathlib import Path, PurePosixPath
import posixpath
import re
import tokenize
from urllib.parse import quote, unquote, urlsplit

from align_markdown_tables import align_text


# Shared by the real packager and the independently extracted-archive verifier.
EXCLUDES = (
    ".bcr", ".gitattributes", ".github", ".gitignore", ".pre-commit",
    ".pre-commit-config.yaml", ".trunk", ".bazelrc", ".bazelignore",
    "bazelmod/BUILD.bazel", "bazelmod/clang_tidy_targets.bzl",
    "compile_commands-update.sh", "MODULE.bazel.orig",
    "mbo/hash/experimental", "release-site.json", "tools",
)
LINKS = re.compile(
    r'\]\(\s*(?:<(?P<angle>[^>\n]+)>|(?P<inline>[^\s)]+))'
    r'|^\s{0,3}\[[^]\n]+\]:\s*(?:<(?P<ref_angle>[^>\n]+)>|(?P<reference>\S+))'
    r'|\b(?:href|src)\s*=\s*[\"\'](?P<html>[^\"\'\n]+)[\"\']',
    re.MULTILINE,
)
FENCES = re.compile(r"^\s{0,3}(`{3,}|~{3,})")
LABELS = re.compile(r"(?<![\w@/])//(?P<package>[\w./-]+)(?::(?P<target>[\w./+-]+))?")
INCLUDES = re.compile(r'^\s*#\s*include\s*[\"<]([^\">]+)[\">]', re.MULTILINE)
CMAKE_PATHS = re.compile(r'\$\{(MBO_SOURCE_DIR|CMAKE_CURRENT_LIST_DIR|CMAKE_CURRENT_SOURCE_DIR)\}/([^\s\";)]+)')


def excluded(name):
    path = PurePosixPath(name)
    return "measurements" in path.parts or any(
        path == PurePosixPath(prefix) or PurePosixPath(prefix) in path.parents
        for prefix in EXCLUDES
    )


def retained_files(root):
    # git ls-files is unavailable when checking an extracted source tarball.
    for path in sorted(root.rglob("*")):
        relative = path.relative_to(root)
        if ".git" not in relative.parts and not excluded(relative.as_posix()) and path.is_file():
            yield path


def markdown_links(text):
    """Return link destination spans outside fenced examples and inline code."""
    offset = 0
    fence = None
    for line in text.splitlines(keepends=True):
        marker = FENCES.match(line)
        if marker:
            token = marker[1]
            if fence is None:
                fence = token
            elif token[0] == fence[0] and len(token) >= len(fence):
                fence = None
        elif fence is None:
            # Mask code spans, keeping offsets intact and link labels readable.
            masked = re.sub(r"(`+).*?\1", lambda match: " " * len(match[0]), line)
            for match in LINKS.finditer(masked):
                group = match.lastgroup
                start, end = match.span(group)
                yield offset + start, offset + end, line[start:end]
        offset += len(line)


def excluded_code_paths(document, text):
    """Link checkout-only paths mentioned as inline code, preserving examples."""
    offset = 0
    fence = None
    for line in text.splitlines(keepends=True):
        marker = FENCES.match(line)
        if marker:
            token = marker[1]
            if fence is None:
                fence = token
            elif token[0] == fence[0] and len(token) >= len(fence):
                fence = None
        elif fence is None:
            for match in re.finditer(r"`([\w./-]+)`", line):
                # Existing link labels already have their own destination.
                if line.rfind("[", 0, match.start()) > line.rfind("]", 0, match.start()):
                    continue
                for candidate in (local_target(document, match[1]), posixpath.normpath(match[1])):
                    if candidate is not None and not candidate.startswith("../") and excluded(candidate):
                        yield offset + match.start(), offset + match.end(), candidate
                        break
        offset += len(line)


def local_target(document, destination):
    url = urlsplit(destination)
    if url.scheme or url.netloc or not url.path:
        return None
    path = unquote(url.path)
    return posixpath.normpath(posixpath.join(
        "" if path.startswith("/") else document.parent.as_posix(), path.lstrip("/")
    ))


def bazel_references(text, directory):
    for token in tokenize.generate_tokens(io.StringIO(text).readline):
        if token.type != tokenize.STRING:
            continue
        value = ast.literal_eval(token.string)
        if not isinstance(value, str) or not re.fullmatch(r"[\w./:+-]+", value):
            continue
        if value.startswith("//"):
            package, _, target = value[2:].partition(":")
            yield value, posixpath.normpath(posixpath.join(package, target))
        else:
            yield value, posixpath.normpath(posixpath.join(directory.as_posix(), value.lstrip(":")))


def reference_errors(root):
    """Check local links, local Bazel labels, includes, and CMake source paths.

    Documentation may discuss checkout-only commands and test code may construct
    excluded-path fixtures. Such text is not an archive dependency. External URLs
    and external-repository Bazel labels are not local archive references.
    """
    errors = []
    for path in retained_files(root):
        relative = path.relative_to(root)
        if path.suffix == ".md":
            text = path.read_text()
            for start, _, destination in markdown_links(text):
                target = local_target(relative, destination)
                if target is not None and (target == ".." or target.startswith("../") or excluded(target) or not (root / target).exists()):
                    line = text.count("\n", 0, start) + 1
                    errors.append(f"{relative}:{line}: missing local documentation target: {destination}")
        elif path.name in ("BUILD", "BUILD.bazel", "MODULE.bazel", ".bazelrc") or path.suffix in (".bzl", ".bazel"):
            for label, target in bazel_references(path.read_text(), relative.parent):
                if excluded(target):
                    errors.append(f"{relative}: Bazel reference targets excluded content: {label}")
        elif path.suffix in (".h", ".cc", ".inc", ".hpp", ".cpp"):
            for match in INCLUDES.finditer(path.read_text()):
                include = match[1]
                candidates = (include, posixpath.normpath(posixpath.join(relative.parent.as_posix(), include)))
                if any(excluded(candidate) for candidate in candidates):
                    errors.append(f"{relative}: C++ include targets excluded content: {include}")
        elif path.suffix == ".cmake" or path.name == "CMakeLists.txt":
            for match in CMAKE_PATHS.finditer(path.read_text()):
                base = "" if match[1] == "MBO_SOURCE_DIR" else relative.parent.as_posix()
                if excluded(posixpath.normpath(posixpath.join(base, match[2]))):
                    errors.append(f"{relative}: CMake path targets excluded content: {match[0]}")
        elif path.suffix == ".sh":
            for line in path.read_text().splitlines():
                if line.lstrip().startswith("#"):
                    continue
                for match in LABELS.finditer(line):
                    target = posixpath.join(match["package"], match["target"] or "")
                    if excluded(target):
                        errors.append(f"{relative}: shell Bazel label targets excluded content: {match[0]}")
    return errors


def verify_references(root):
    errors = reference_errors(root)
    if errors:
        raise ValueError("release archive has dangling local references:\n" + "\n".join(errors))


def published_generated_files(root):
    configuration = root / "release-site.json"
    if not configuration.is_file():
        return {}
    config = json.loads(configuration.read_text())
    if not (manifest := config.get("generated_files")):
        return {}
    generated = json.loads((root / manifest).read_text())
    mappings = config.get("files", {})
    return {name: mappings.get(name, name) for name in generated}


def prepare(root, revision):
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", revision):
        raise ValueError("release documentation requires a numeric version")
    generated = published_generated_files(root)

    def remote_target(target, image=False):
        if target in generated:
            return f"https://mboworks.github.io/mbo/site/tag/{revision}/{quote(generated[target], safe='/')}"
        host = "raw.githubusercontent.com/mboworks/mbo" if image else "github.com/mboworks/mbo/blob"
        return f"https://{host}/{revision}/{quote(target, safe='/')}"

    for path in retained_files(root):
        if path.suffix != ".md":
            continue
        text = path.read_text()
        replacements = []
        for start, end, destination in markdown_links(text):
            target = local_target(path.relative_to(root), destination)
            if target is not None and excluded(target):
                if not (root / target).exists() and target not in generated:
                    raise ValueError(f"cannot relocate missing source target: {path.relative_to(root)}: {destination}")
                url = urlsplit(destination)
                image = bool(re.search(
                    r"\.(?:png|svg|jpg|jpeg|gif|webp)$", url.path, re.IGNORECASE
                ))
                replacement = remote_target(target, image=image)
                if url.query:
                    replacement += "?" + url.query
                if url.fragment:
                    replacement += "#" + url.fragment
                replacements.append((start, end, replacement))
        for start, end, target in excluded_code_paths(path.relative_to(root), text):
            replacement = f"[{text[start:end]}]({remote_target(target)})"
            replacements.append((start, end, replacement))
        if replacements:
            for start, end, replacement in sorted(replacements, reverse=True):
                text = text[:start] + replacement + text[end:]
            path.write_text(align_text(text))
    readme = root / "README.md"
    if readme.is_file():
        text = readme.read_text()
        heading, separator, rest = text.partition("\n")
        notice = (
            f"\nThis source archive omits checkout-only tooling, hash research, and measurements. "
            f"Documentation links to omitted files open the {revision} source tag or versioned website. Commands using "
            "those files require that source checkout.\n"
        )
        readme.write_text(heading + separator + notice + rest)
    attributes = root / ".gitattributes"
    with attributes.open("a") as output:
        output.write("\n# Source release exclusions.\n")
        for prefix in EXCLUDES:
            output.write(f"{prefix} export-ignore\n{prefix}/** export-ignore\n")
        output.write("**/measurements export-ignore\n**/measurements/** export-ignore\n")
    verify_references(root)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=Path.cwd())
    parser.add_argument("--version", required=True)
    args = parser.parse_args()
    prepare(args.source.resolve(), args.version)


if __name__ == "__main__":
    main()
