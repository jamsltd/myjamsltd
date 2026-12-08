import importlib.util
from pathlib import Path
import tempfile
import tomllib
import json
import unittest

spec = importlib.util.spec_from_file_location(
    "check_site", Path(__file__).resolve().parents[1] / "scripts/check_site.py")
site = importlib.util.module_from_spec(spec)
spec.loader.exec_module(site)


class SiteIntegrityTests(unittest.TestCase):
    def test_parser_accepts_minified_hugo_attributes(self):
        page = site.Page('<title>R&amp;D | MyJAMS</title><meta name=description content="Research"><a href=/#contact>Contact</a><div id=contact></div>')
        self.assertEqual(page.title, "R&D | MyJAMS")
        self.assertEqual(page.meta["description"], "Research")
        self.assertIn("contact", page.ids)

    def test_missing_metadata_is_rejected(self):
        errors = site.metadata_errors(site.Page("<title>MyJAMS</title>"))
        self.assertIn("canonical must be one absolute production URL", errors)
        self.assertIn("missing og:image", errors)

    def test_relative_share_target_is_rejected(self):
        page = site.Page('<a href="https://www.linkedin.com/sharing/share-offsite/?url=%2Fblog%2Fnews%2F">Share</a>')
        self.assertTrue(any("share target" in error for error in site.metadata_errors(page)))

    def test_production_share_target_is_accepted(self):
        page = site.Page('<a href="https://x.com/intent/post?url=https%3A%2F%2Fmyjamsltd.netlify.app%2Fblog%2Fnews%2F">Share</a>')
        self.assertFalse(any("share target" in error for error in site.metadata_errors(page)))

    def test_destination_resolves_page_and_fragment(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "blog").mkdir()
            (root / "blog/index.html").write_text("")
            self.assertEqual(site.destination(root, root / "index.html", "/blog/#news"),
                             root / "blog/index.html")


    def test_preview_build_uses_preview_origin_not_production(self):
        config = tomllib.loads((Path(__file__).resolve().parents[1] / "netlify.toml").read_text())
        self.assertNotIn("HUGO_BASEURL", config["build"]["environment"])
        for context in ("deploy-preview", "branch-deploy"):
            self.assertIn('--baseURL "$DEPLOY_PRIME_URL/"',
                          config["context"][context]["command"])

    def test_production_build_does_not_force_unpublished_content(self):
        package = json.loads((Path(__file__).resolve().parents[1] / "package.json").read_text())
        for name in ("build", "build:example"):
            for flag in ("--buildDrafts", "--buildExpired", "--buildFuture"):
                self.assertNotIn(flag, package["scripts"][name])

    def test_external_links_are_not_local_destinations(self):
        self.assertIsNone(site.destination(Path("/site"), Path("/site/index.html"),
                                          "https://arme-project.co.uk/"))


if __name__ == "__main__":
    unittest.main()
