"""Regression checks for repository validation using disposable fixtures."""

import importlib.util
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from rdflib import Graph, URIRef


REPOSITORY = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("repository_check", REPOSITORY / "dev/check.py")
check = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(check)


class RepositoryChecks(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        shutil.copy(REPOSITORY / "KNOWLEDGE.ttl", self.root)
        shutil.copytree(REPOSITORY / ".knowledge", self.root / ".knowledge")
        shutil.copy(REPOSITORY / "LICENSE", self.root)
        self.packages = [self.root / "skills" / p.name for p in check.PACKAGES]
        for package in self.packages:
            package.mkdir(parents=True)
            shutil.copy(self.root / "LICENSE", package)
        self.enterContext(patch.object(check, "ROOT", self.root))
        self.enterContext(patch.object(check, "PACKAGES", self.packages))

    def edit(self, relative, old, new):
        path = self.root / relative
        content = path.read_text(encoding="utf-8")
        self.assertIn(old, content)
        path.write_text(content.replace(old, new), encoding="utf-8")

    def catalog_errors(self):
        return check.check_graph_catalog(Graph, URIRef)

    def test_current_catalog_and_licenses_pass(self):
        self.assertEqual(self.catalog_errors(), [])
        self.assertEqual(check.check_licenses(), [])

    def test_catalog_cannot_target_an_existing_markdown_file(self):
        (self.root / "README.md").write_text("existing", encoding="utf-8")
        self.edit("KNOWLEDGE.ttl", "<.knowledge/maintenance.ttl>", "<README.md>")
        self.assertTrue(any("module target" in error for error in self.catalog_errors()))

    def test_missing_definition_dependency_fails(self):
        self.edit("KNOWLEDGE.ttl", "eo:file <.knowledge/delivery.ttl> ; eo:dependsOn eo:inquiry-module .",
                  "eo:file <.knowledge/delivery.ttl> .")
        self.assertTrue(any("no definition" in error for error in self.catalog_errors()))

    def test_transitive_definition_dependency_passes(self):
        self.edit("KNOWLEDGE.ttl", "eo:inquiry-module, eo:delivery-module ;", "eo:evidence-module ;")
        self.assertEqual(self.catalog_errors(), [])

    def test_missing_module_file_fails(self):
        (self.root / ".knowledge/delivery.ttl").unlink()
        self.assertTrue(any("missing or invalid" in error for error in self.catalog_errors()))

    def test_uncataloged_module_fails(self):
        shutil.copy(self.root / ".knowledge/delivery.ttl", self.root / ".knowledge/extra.ttl")
        self.assertTrue(any("Uncataloged" in error for error in self.catalog_errors()))

    def test_unknown_dependency_fails(self):
        self.edit("KNOWLEDGE.ttl", "eo:inquiry-module, eo:delivery-module ;", "eo:nonexistent-module ;")
        self.assertTrue(any("Unknown module" in error for error in self.catalog_errors()))

    def test_unknown_optional_module_endpoints_fail(self):
        catalog = self.root / "KNOWLEDGE.ttl"
        original = catalog.read_text(encoding="utf-8")
        for triple in ("eo:maintenance-module eo:relatesTo eo:missing-module .",
                       "eo:missing-module eo:relatesTo eo:evidence-module ."):
            with self.subTest(triple=triple):
                catalog.write_text(original + "\n" + triple, encoding="utf-8")
                self.assertTrue(any("Unknown module in relatesTo" in error for error in self.catalog_errors()))

    def test_valid_optional_relationship_does_not_supply_definitions(self):
        self.edit("KNOWLEDGE.ttl", "eo:file <.knowledge/delivery.ttl> ; eo:dependsOn eo:inquiry-module .",
                  "eo:file <.knowledge/delivery.ttl> .")
        with (self.root / "KNOWLEDGE.ttl").open("a", encoding="utf-8") as stream:
            stream.write("\neo:maintenance-module eo:relatesTo eo:delivery-module .\n")
        errors = self.catalog_errors()
        self.assertTrue(any("no definition" in error for error in errors))
        self.assertFalse(any("Unknown module" in error for error in errors))

    def test_invalid_module_turtle_fails(self):
        (self.root / ".knowledge/delivery.ttl").write_text("not turtle", encoding="utf-8")
        self.assertTrue(self.catalog_errors())

    def test_multiple_files_for_one_module_fail(self):
        self.edit("KNOWLEDGE.ttl", "eo:file <.knowledge/maintenance.ttl>",
                  "eo:file <.knowledge/maintenance.ttl>, <.knowledge/delivery.ttl>")
        self.assertTrue(any("exactly one" in error for error in self.catalog_errors()))

    def test_duplicate_module_target_fails(self):
        self.edit("KNOWLEDGE.ttl", "<.knowledge/maintenance.ttl>", "<.knowledge/delivery.ttl>")
        self.assertTrue(any("more than once" in error for error in self.catalog_errors()))

    def test_missing_or_changed_license_fails(self):
        for replacement in (None, "wrong license"):
            with self.subTest(replacement=replacement):
                path = self.packages[0] / "LICENSE"
                if replacement is None:
                    path.unlink()
                else:
                    path.write_text(replacement, encoding="utf-8")
                self.assertTrue(check.check_licenses())

    def test_package_file_urls_are_rejected(self):
        package = self.packages[0]
        for destination in ((package / "LICENSE").as_uri(), (self.root / "LICENSE").as_uri(),
                            "file:///nonexistent-review-file.md"):
            with self.subTest(destination=destination):
                self.assertIn("not portable", check.local_link_error(package / "SKILL.md", destination, package))

    def test_absolute_package_paths_are_rejected(self):
        package = self.packages[0]
        for destination in (str(package / "LICENSE"), "/missing.md", "%2Fmissing.md",
                            "C:/package/LICENSE", "C:\\package\\LICENSE"):
            with self.subTest(destination=destination):
                self.assertIn("not portable", check.local_link_error(package / "SKILL.md", destination, package))

    def test_absolute_repository_documentation_path_is_allowed(self):
        self.assertIsNone(check.local_link_error(self.root / "README.md", str(self.root / "LICENSE")))

    def test_relative_package_links_and_remote_urls_pass(self):
        package = self.packages[0]
        for destination in ("LICENSE", "LICENSE#fragment", "https://example.com/docs", "//example.com/docs"):
            with self.subTest(destination=destination):
                self.assertIsNone(check.local_link_error(package / "SKILL.md", destination, package))

    def test_missing_and_escaping_relative_links_fail(self):
        package = self.packages[0]
        for destination in ("missing.md", "../../LICENSE"):
            with self.subTest(destination=destination):
                self.assertIsNotNone(check.local_link_error(package / "SKILL.md", destination, package))

    def test_repository_file_url_is_checked_and_decoded_once(self):
        target = self.root / "literal%20name.md"
        target.write_text("exists", encoding="utf-8")
        source = self.root / "README.md"
        self.assertIsNone(check.local_link_error(source, target.as_uri()))
        target.unlink()
        self.assertIsNotNone(check.local_link_error(source, target.as_uri()))


class CommandChecks(unittest.TestCase):
    def test_command_exit_status_tracks_catalog_and_license_failures(self):
        validator = Path(sys.executable).parent / "skills-ref"
        if not validator.is_file():
            self.skipTest("skills-ref is unavailable")
        interpreter = validator.read_text(encoding="utf-8").splitlines()[0][2:]
        if interpreter and not Path(interpreter).exists():
            self.skipTest("skills-ref interpreter is unavailable")
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            names = subprocess.check_output(
                ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
                cwd=REPOSITORY).decode().split("\0")
            for name in filter(None, names):
                source, target = REPOSITORY / name, root / name
                target.parent.mkdir(parents=True, exist_ok=True)
                if source.is_symlink():
                    target.symlink_to(source.readlink())
                elif not source.exists():
                    continue
                else:
                    shutil.copy(source, target)
            validator = root / "dev/.venv/bin/skills-ref"
            validator.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(REPOSITORY / "dev/.venv/bin/skills-ref", validator)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            for failure in (None, "catalog", "license"):
                with self.subTest(failure=failure):
                    path = root / ("KNOWLEDGE.ttl" if failure == "catalog" else
                                   "skills/meta-prompting-codex/LICENSE")
                    original = path.read_bytes()
                    try:
                        if failure == "catalog":
                            path.write_bytes(original.replace(b"<.knowledge/maintenance.ttl>", b"<README.md>"))
                        elif failure == "license":
                            path.unlink()
                        result = subprocess.run([sys.executable, "dev/check.py"], cwd=root,
                                                capture_output=True, text=True)
                        self.assertEqual(result.returncode, 0 if failure is None else 1,
                                         result.stdout + result.stderr)
                    finally:
                        path.write_bytes(original)


if __name__ == "__main__":
    unittest.main()
