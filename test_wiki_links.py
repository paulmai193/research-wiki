"""Tests for wiki link resolution.

Convention under test: wiki folders ARE the categories (``sources/``,
``entities/``, ``claims/``, ``concepts/``, ``syntheses/``, ``questions/``), so
page slugs and files are bare (``paul-mai-profile``, ``paul-mai``,
``ai-rag-capability-increase``).  Links must therefore reference the bare slug.
A category prefix in a link (``[[source-paul-mai-profile]]``) does NOT belong to
the slug and must be reported as a broken link rather than silently stripped.
"""

import sys
import unittest
from pathlib import Path

# Load the wiki CLI module (no .py extension) via importlib
import importlib.util
import importlib.machinery

_wiki_path = Path(__file__).parent / "kit" / "bin" / "wiki"
_loader = importlib.machinery.SourceFileLoader("wiki_cli", str(_wiki_path))
_spec = importlib.util.spec_from_loader("wiki_cli", _loader)
_wiki_mod = importlib.util.module_from_spec(_spec)
_loader.exec_module(_wiki_mod)
Wiki = _wiki_mod.Wiki
WIKI_LINK_RE = _wiki_mod.WIKI_LINK_RE


class TestLinkExtraction(unittest.TestCase):
    """Wiki link extraction should capture the raw target inside [[...]]."""

    def test_basic_link(self):
        text = "See [[paul-mai-profile]] for details."
        self.assertEqual(WIKI_LINK_RE.findall(text), ["paul-mai-profile"])

    def test_link_with_display_text(self):
        text = "See [[paul-mai-profile|Paul's profile]] for details."
        self.assertEqual(WIKI_LINK_RE.findall(text), ["paul-mai-profile"])

    def test_link_with_md_extension(self):
        text = "See [[paul-mai-profile.md]] for details."
        self.assertEqual(WIKI_LINK_RE.findall(text), ["paul-mai-profile.md"])

    def test_multiple_links(self):
        text = "See [[a]] and [[b|c]] and [[d]]."
        self.assertEqual(WIKI_LINK_RE.findall(text), ["a", "b", "d"])


class TestLinkResolutionNormalization(unittest.TestCase):
    """Normalization strips only ``.md``; category prefixes must be preserved."""

    def setUp(self):
        # A bare-slug page set matching the tobe-sme content.
        self.slugs = {
            "paul-mai-profile",
            "paul-mai",
            "ai-transformation-rag-consulting",
            "software-architecture-governance",
            "ai-poc-portfolio-options",
        }
        # _normalize_link_target does not touch the filesystem; any root works.
        self.wiki = Wiki(Path("."))

    def normalize(self, target: str) -> str:
        return self.wiki._normalize_link_target(target)

    def test_bare_slug_resolves(self):
        self.assertEqual(self.normalize("paul-mai"), "paul-mai")
        self.assertIn(self.normalize("paul-mai"), self.slugs)

    def test_strip_md_extension(self):
        # Only the .md extension is stripped; the bare slug then resolves.
        self.assertEqual(self.normalize("paul-mai-profile.md"), "paul-mai-profile")
        self.assertIn(self.normalize("paul-mai-profile.md"), self.slugs)

    def test_source_prefix_is_not_stripped(self):
        # A category prefix is a folder name, not part of the slug: it stays.
        self.assertEqual(self.normalize("source-paul-mai-profile"),
                         "source-paul-mai-profile")
        self.assertNotIn(self.normalize("source-paul-mai-profile"), self.slugs)

    def test_concept_prefix_is_not_stripped(self):
        self.assertEqual(self.normalize("concept-ai-transformation-rag-consulting"),
                         "concept-ai-transformation-rag-consulting")
        self.assertNotIn(self.normalize("concept-ai-transformation-rag-consulting"),
                         self.slugs)

    def test_entity_prefix_is_not_stripped(self):
        self.assertEqual(self.normalize("entity-paul-mai"), "entity-paul-mai")
        self.assertNotIn(self.normalize("entity-paul-mai"), self.slugs)

    def test_prefix_with_md_keeps_prefix(self):
        # .md is stripped but the prefix remains -> still does not resolve.
        self.assertEqual(self.normalize("source-paul-mai-linkedin-profile.md"),
                         "source-paul-mai-linkedin-profile")
        self.assertNotIn(self.normalize("source-paul-mai-linkedin-profile.md"), self.slugs)


class TestLintRealBehavior(unittest.TestCase):
    """Integration tests: real lint() output on a synthetic wiki."""

    def _make_wiki(self, tmpdir: Path) -> None:
        """Build a minimal wiki with a source page and pages linking to it."""
        wiki_dir = tmpdir / "wiki"
        (wiki_dir / "sources").mkdir(parents=True)
        (wiki_dir / "concepts").mkdir(parents=True)
        # source page: bare slug paul-mai-profile
        (wiki_dir / "sources" / "paul-mai-profile.md").write_text(
            "---\nslug: paul-mai-profile\ntype: source\ntitle: Profile\n"
            "status: stable\nsources: [\"raw/x.md\"]\n---\n\n# Profile\n\nBody.\n"
        )
        # concept page links to the source with a bare slug (correct form)
        (wiki_dir / "concepts" / "rag.md").write_text(
            "---\nslug: rag\ntype: concept\ntitle: RAG\nstatus: stable\n---\n\n"
            "# RAG\n\nSee [[paul-mai-profile]] for evidence.\n"
        )
        # index to satisfy not_in_index for both
        (wiki_dir / "index.md").write_text(
            "# Index\n\n- [[paul-mai-profile]]\n- [[rag]]\n"
        )

    def test_bare_link_resolves(self):
        """A [[<bare-slug>]] link must resolve to the page with that slug."""
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            self._make_wiki(tmp)
            wiki = Wiki(tmp)
            issues = wiki.lint()
            broken = [i for i in issues if i["kind"] == "broken_link"]
            self.assertEqual(
                broken, [],
                f"Expected no broken links, got: {[i['summary'] for i in broken]}",
            )

    def test_prefixed_link_is_reported_broken(self):
        """A [[source-<slug>]] link must be flagged broken, not silently resolved."""
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            self._make_wiki(tmp)
            (tmp / "wiki" / "concepts" / "broken.md").write_text(
                "---\nslug: broken\ntype: concept\ntitle: Broken\nstatus: stable\n---\n\n"
                "# Broken\n\nSee [[source-paul-mai-profile]].\n"
            )
            (tmp / "wiki" / "index.md").write_text(
                "# Index\n\n- [[paul-mai-profile]]\n- [[rag]]\n- [[broken]]\n"
            )
            wiki = Wiki(tmp)
            issues = wiki.lint()
            broken = [i for i in issues if i["kind"] == "broken_link"
                      and i["page"] == "concepts/broken.md"]
            self.assertEqual(len(broken), 1,
                             f"Expected the prefixed link to be reported broken, got: {issues}")
            self.assertIn("[[source-paul-mai-profile]]", broken[0]["summary"])

    def test_prefixed_link_does_not_count_as_inbound(self):
        """A prefixed link must NOT satisfy inbound links (target stays orphan)."""
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            self._make_wiki(tmp)
            # Replace the correct bare link with a prefixed one.
            (tmp / "wiki" / "concepts" / "rag.md").write_text(
                "---\nslug: rag\ntype: concept\ntitle: RAG\nstatus: stable\n---\n\n"
                "# RAG\n\nSee [[source-paul-mai-profile]] for evidence.\n"
            )
            wiki = Wiki(tmp)
            issues = wiki.lint()
            orphans = [i for i in issues if i["kind"] == "orphan"
                       and i["page"] == "sources/paul-mai-profile.md"]
            self.assertEqual(len(orphans), 1,
                             "Prefixed link must not count as inbound; page should be orphan")

    def test_md_extension_stripped(self):
        """A [[slug.md]] link should resolve to slug."""
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            self._make_wiki(tmp)
            # Add a page linking with .md extension
            (tmp / "wiki" / "concepts" / "other.md").write_text(
                "---\nslug: other\ntype: concept\ntitle: Other\nstatus: stable\n---\n\n"
                "# Other\n\nSee [[paul-mai-profile.md]].\n"
            )
            (tmp / "wiki" / "index.md").write_text(
                "# Index\n\n- [[paul-mai-profile]]\n- [[rag]]\n- [[other]]\n"
            )
            wiki = Wiki(tmp)
            issues = wiki.lint()
            broken = [i for i in issues if i["kind"] == "broken_link"
                      and i["page"] == "concepts/other.md"]
            self.assertEqual(broken, [], f"Expected no broken links, got: "
                             f"{[i['summary'] for i in broken]}")


if __name__ == "__main__":
    unittest.main()
