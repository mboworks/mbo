# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Verify live hash viewers and shared favicons in the Pages deployment."""

from pathlib import Path
import gzip
import json
import shutil
import tempfile
import sys
import unittest

sys.path.insert(0, str(Path(__file__).parent))
import hash_viewers
import site_artwork


class SiteArtworkTest(unittest.TestCase):
    def test_both_publishers_decorate_only_the_complete_deployment_copy(self):
        root = Path(__file__).resolve().parent.parent
        for name in ("pages", "coverage_pages"):
            workflow = (root / f".github/workflows/{name}.yml").read_text()
            stage = workflow.index("rsync --archive --exclude='.git' site/ public/")
            viewers = workflow.index("python3 source/tools/hash_viewers.py public")
            decorate = workflow.index("python3 source/tools/site_artwork.py source/docs/assets public")
            upload = workflow.index("uses: actions/upload-pages-artifact@")
            self.assertLess(stage, viewers)
            self.assertLess(viewers, decorate)
            self.assertLess(decorate, upload)

    def test_live_viewers_use_current_html_and_leave_tagged_files_alone(self):
        repo = Path(__file__).resolve().parent.parent
        files = json.loads((repo / "release-site.json").read_text())["files"]
        for readme in ("README.md", "mbo/hash/README.md", "mbo/hash/measurements/README.md"):
            self.assertIn("](https://mboworks.github.io/mbo/hash/)", (repo / readme).read_text())
        with tempfile.TemporaryDirectory() as temporary:
            public = Path(temporary)
            release = public / "site/tag/1.2.3"
            for route, name in hash_viewers.VIEWERS.items():
                live = public / route / "index.html"
                live.parent.mkdir(parents=True, exist_ok=True)
                live.write_text("old viewer")
                snapshot = release / files[name]
                snapshot.parent.mkdir(parents=True, exist_ok=True)
                snapshot.write_text("release viewer")
            hash_viewers.stage(public)
            for route, name in hash_viewers.VIEWERS.items():
                prefix = 'data/' if route == 'hash/' else '../data/'
                self.assertEqual((public / route / "index.html").read_text(),
                                 hash_viewers.relocate((repo / name).read_text(), prefix))
                self.assertEqual((release / files[name]).read_text(), "release viewer")
                for pattern in hash_viewers.COMPANIONS:
                    for companion in (repo / name).parent.glob(pattern):
                        self.assertEqual((public / route / companion.name).read_text(),
                                         hash_viewers.relocate(companion.read_text(), prefix))
                        self.assertIn(str(companion.relative_to(repo)), files)
            central = repo / 'mbo/hash/measurements/hash_all_20261231'
            for companion in central.glob('*.data.js'):
                self.assertEqual((public / 'hash/data' / companion.name).read_bytes(), companion.read_bytes())
            self.assertFalse(any(path.name.endswith('.data.js') for path in public.glob('hash/*/*.data.js')
                                 if path.parent.name != 'data'))

    def test_nested_pages_and_idempotence(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            assets = Path(__file__).resolve().parent.parent / "docs/assets"
            documents = {
                "index.html": '<!doctype html><html lang="en"><meta charset="utf-8"><body>Home</body></html>',
                "site/tag/1.2.5/README.html": '<!doctype html><html><head><title>Help</title></head><body>Help</body></html>',
                "coverage/pr/835/index.html": '<HTML><HEAD><TITLE>Coverage</TITLE></HEAD><BODY>Report</BODY></HTML>',
                "fragment.html": '<p>A fragment</p>',
            }
            for name, text in documents.items():
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text)
            site_artwork.decorate(assets, root)
            for name, original in documents.items():
                path = root / name
                decorated = path.read_text()
                if name == "fragment.html":
                    self.assertEqual(decorated, original)
                    continue
                prefix = "." if name == "index.html" else "../../.."
                for icon in site_artwork.ICONS:
                    self.assertIn(f'href="{prefix}/{icon}"', decorated)
                    self.assertEqual((path.parent / prefix / icon).read_bytes(),
                                     (assets / icon).read_bytes())
                self.assertIn('sizes="32x32"', decorated)
                self.assertIn('sizes="180x180"', decorated)
                self.assertEqual(decorated.count(site_artwork.MARKER), 1)
            before = {name: (root / name).read_bytes() for name in documents}
            site_artwork.decorate(assets, root)
            self.assertEqual(before, {name: (root / name).read_bytes() for name in documents})

    def test_packed_report_artwork_changes_only_the_deployment_copy(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            retained = root / 'retained'
            report = retained / 'coverage/pr/42/page.html.gz'
            report.parent.mkdir(parents=True)
            original = gzip.compress(b'<html><head><title>Summary</title></head><body>42</body></html>', mtime=0)
            report.write_bytes(original)
            public = root / 'public'
            shutil.copytree(retained, public)
            assets = Path(__file__).resolve().parent.parent / 'docs/assets'
            site_artwork.decorate(assets, public)
            deployed = public / report.relative_to(retained)
            markup = gzip.decompress(deployed.read_bytes()).decode()
            self.assertIn('href="../../../favicon.ico"', markup)
            self.assertEqual(markup.count(site_artwork.MARKER), 1)
            self.assertEqual(report.read_bytes(), original)
            before = deployed.read_bytes()
            site_artwork.decorate(assets, public)
            self.assertEqual(deployed.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
