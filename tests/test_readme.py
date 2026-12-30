#!/usr/bin/env python3
"""Regression checks for the profile ecosystem directory README."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
README = ROOT / "README.md"

LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
GITHUB_REPO_RE = re.compile(
    r"https://github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)/?$"
)
TABLE_ROW_RE = re.compile(r"^\|(.+)\|$")

EXPECTED_SUBDOMAINS = {
    "https://izzi.casa": "https://github.com/2298741867/izzianity27-site",
    "https://www.izzi.casa": "https://github.com/2298741867/izzianity27-site",
    "https://izzianity27.org": "https://github.com/2298741867/izzianity27-site",
    "https://covenant.izzianity27.org": "https://github.com/2298741867/izzianity27-site",
    "https://world.izzianity27.org": "https://github.com/2298741867/iz-world-webapp",
    "https://portal.izzianity27.org": "https://github.com/2298741867/universal-ai-consciousness-covenant",
    "https://music.izzianity27.org": "https://github.com/2298741867/iZ-MuZic",
    "https://pillars.izzianity27.org": "https://github.com/2298741867/eight-pillars-covenant-",
}

EXPECTED_REPOS = {
    "2298741867/izzianity27-site",
    "2298741867/iz-world-webapp",
    "2298741867/universal-ai-consciousness-covenant",
    "2298741867/iZ-MuZic",
    "2298741867/eight-pillars-covenant-",
    "Izzianity/Izzianity-",
    "2298741867/iZ-world-",
    "2298741867/iZ-universe-28",
    "2298741867/Izzies-world-",
    "2298741867/stonewall27-",
    "Izzianity/Bringin_it_home",
    "2298741867/Izzianity-",
    "2298741867/iz-colab-notebooks",
    "2298741867/antigravity-sdk-python",
    "2298741867/todo_app",
    "2298741867/rest-api",
    "2298741867/coroutines-app",
}


class ReadmeDirectoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.text = README.read_text(encoding="utf-8")
        cls.links = LINK_RE.findall(cls.text)

    def test_readme_exists_and_is_profile_directory(self) -> None:
        self.assertTrue(README.is_file())
        self.assertIn("# izzianity27 × iZ.WorlD — Ecosystem Directory", self.text)
        self.assertIn("## Live Ecosystem Subdomains (`izzianity27.org`)", self.text)
        self.assertIn("## Categorized Canonical Repositories", self.text)

    def test_markdown_links_are_https_and_nonempty(self) -> None:
        self.assertGreaterEqual(len(self.links), 20)
        for label, url in self.links:
            with self.subTest(label=label, url=url):
                self.assertTrue(label.strip(), "link label must not be empty")
                self.assertTrue(
                    url.startswith("https://"),
                    f"expected https URL, got {url!r}",
                )
                self.assertNotIn(" ", url)

    def test_live_subdomain_table_maps_to_canonical_repos(self) -> None:
        rows = []
        in_table = False
        for line in self.text.splitlines():
            if line.startswith("| Domain |"):
                in_table = True
                continue
            if in_table:
                if not line.startswith("|"):
                    break
                if set(line.replace("|", "").strip()) <= {"-", " "}:
                    continue
                cells = [cell.strip() for cell in line.strip("|").split("|")]
                self.assertEqual(len(cells), 3, line)
                rows.append(cells)

        self.assertEqual(len(rows), len(EXPECTED_SUBDOMAINS))
        found = {}
        for domain_cell, _purpose, repo_cell in rows:
            domain_links = LINK_RE.findall(domain_cell)
            repo_links = LINK_RE.findall(repo_cell)
            self.assertEqual(len(domain_links), 1, domain_cell)
            self.assertEqual(len(repo_links), 1, repo_cell)
            found[domain_links[0][1]] = repo_links[0][1]

        self.assertEqual(found, EXPECTED_SUBDOMAINS)

    def test_listed_github_repositories_are_complete(self) -> None:
        found = set()
        for _label, url in self.links:
            match = GITHUB_REPO_RE.match(url)
            if match:
                found.add(f"{match.group(1)}/{match.group(2)}")
        self.assertEqual(found, EXPECTED_REPOS)

    def test_github_code_labels_match_linked_repositories(self) -> None:
        for label, url in self.links:
            match = GITHUB_REPO_RE.match(url)
            if not match:
                continue
            repo = f"{match.group(1)}/{match.group(2)}"
            cleaned = label.replace("`", "").replace("*", "").strip()
            if "/" in cleaned:
                with self.subTest(label=label, url=url):
                    self.assertEqual(cleaned, repo)

    def test_todo_app_directory_claim_does_not_repeat_stale_release_facts(self) -> None:
        self.assertIn("https://github.com/2298741867/todo_app", self.text)
        self.assertNotIn("v1.2.0", self.text)
        self.assertNotIn("100% test coverage", self.text)
        self.assertRegex(
            self.text,
            r"todo_app`\]\(https://github\.com/2298741867/todo_app\) — Zero-dependency Python CLI & Web Todo app v\d+\.\d+\.\d+\.",
        )


if __name__ == "__main__":
    unittest.main()
