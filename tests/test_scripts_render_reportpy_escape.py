"""Issue #232: pin the boundary behaviour of escape() in scripts/render_report.py.

escape() is the single point every chain-derived string passes through before it is
written into issue markdown. Its exact output is load-bearing: CR/LF/CRLF collapse to
one space, bidi and zero-width code points are stripped, every MARKDOWN_SPECIAL
character is backslash-escaped, and an eligible @mention is rewritten with the ASCII
entity &#8203; (the stripped U+200B is never emitted). These tests pin boundary and
representative outputs without changing production code or the hidden state comment.
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import render_report  # noqa: E402  (must come after sys.path insert)


class TestEscapeBoundary(unittest.TestCase):
    """Boundary and representative outputs of escape()."""

    def test_empty_input_boundary(self) -> None:
        self.assertEqual(render_report.escape(""), "")

    def test_non_string_objects_are_stringified(self) -> None:
        self.assertEqual(render_report.escape(None), "None")
        self.assertEqual(render_report.escape(0), "0")
        self.assertEqual(render_report.escape(True), "True")

    def test_newline_boundaries_collapse_to_a_single_space(self) -> None:
        self.assertEqual(render_report.escape("a\nb\rc\r\nd"), "a b c d")
        self.assertEqual(render_report.escape("\nleading"), " leading")
        self.assertEqual(render_report.escape("trailing\r\n"), "trailing ")

    def test_bidi_and_zero_width_boundaries_are_stripped(self) -> None:
        hostile = "\u202a\u202eabc\u2066\u2069\u200b\u200c\u200d\u2060\ufeff"
        self.assertEqual(render_report.escape(hostile), "abc")
        self.assertEqual(render_report.escape("\u200b" * 3), "")

    def test_every_markdown_special_character_is_backslash_escaped(self) -> None:
        for char in "\\*_[]<>#|~`&":
            with self.subTest(char=char):
                self.assertEqual(render_report.escape(char), "\\" + char)

    def test_representative_hostile_string_exact_output(self) -> None:
        self.assertEqual(
            render_report.escape("a*b_c[d]e<f>g#h~i`j&k\\l|m"),
            r"a\*b\_c\[d\]e\<f\>g\#h\~i\`j\&k\\l\|m",
        )

    def test_representative_plain_text_is_unchanged(self) -> None:
        self.assertEqual(render_report.escape("flag-drift"), "flag-drift")
        self.assertEqual(render_report.escape("account has no signers"), "account has no signers")
        self.assertEqual(render_report.escape("example.com"), "example.com")

    def test_mention_boundary_lengths_rewrite_with_ascii_entity(self) -> None:
        self.assertEqual(render_report.escape("@all"), "@&#8203;all")
        self.assertEqual(
            render_report.escape("@" + "a" * 39),
            "@&#8203;" + "a" * 39,
        )
        self.assertEqual(
            render_report.escape("@" + "a" * 40),
            "@&#8203;" + "a" * 40,
        )

    def test_mention_lookbehind_exclusions_stay_unchanged(self) -> None:
        self.assertEqual(render_report.escape("foo@bar.com"), "foo@bar.com")
        self.assertEqual(render_report.escape("user@all"), "user@all")
        self.assertEqual(render_report.escape("path/@all"), "path/@all")
        self.assertEqual(render_report.escape("@"), "@")
        self.assertEqual(render_report.escape("@1x"), "@&#8203;1x")
        # Markdown escaping runs first, so the underscore no longer starts a handle.
        self.assertEqual(render_report.escape("@_x"), "@\\_x")

    def test_mention_stops_before_non_word_characters(self) -> None:
        self.assertEqual(render_report.escape("ping @all!"), "ping @&#8203;all!")

    def test_mention_rewrite_emits_no_literal_zero_width_space(self) -> None:
        result = render_report.escape("@all")
        self.assertEqual(result, "@&#8203;all")
        self.assertNotIn("\u200b", result)

    def test_combined_escaping_and_mention_rewrite_exact_output(self) -> None:
        self.assertEqual(
            render_report.escape("@all|a`b"),
            "@&#8203;all\\|a\\`b",
        )


if __name__ == "__main__":
    unittest.main()
