"""Issue #233: pin the boundary behaviour of fenced() in scripts/render_report.py.

fenced() wraps a value in single backticks for a GFM table cell. Pipes become \\| before
backticks become &#96;, because a pipe inside a code span still ends the cell, and an
eligible @mention is rewritten with the ASCII entity &#8203;. It does not call escape(),
so markdown characters other than pipes and backticks pass through. These tests pin
boundary and representative outputs without changing production code, escaping, or the
hidden state comment.
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import render_report  # noqa: E402  (must come after sys.path insert)


class TestFencedBoundary(unittest.TestCase):
    """Boundary and representative outputs of fenced()."""

    def test_empty_input_boundary(self) -> None:
        self.assertEqual(render_report.fenced(""), "``")

    def test_non_string_objects_are_stringified_inside_backticks(self) -> None:
        self.assertEqual(render_report.fenced(None), "`None`")
        self.assertEqual(render_report.fenced(0), "`0`")
        self.assertEqual(render_report.fenced(True), "`True`")

    def test_only_pipes_boundary_escapes_each_pipe(self) -> None:
        self.assertEqual(render_report.fenced("|||"), r"`\|\|\|`")

    def test_only_backticks_boundary_uses_the_entity(self) -> None:
        self.assertEqual(render_report.fenced("```"), "`&#96;&#96;&#96;`")

    def test_pipes_are_escaped_before_backticks(self) -> None:
        self.assertEqual(render_report.fenced("a|b`c"), r"`a\|b&#96;c`")

    def test_representative_plain_rule_id_is_unchanged(self) -> None:
        self.assertEqual(render_report.fenced("flag-drift"), "`flag-drift`")
        self.assertEqual(render_report.fenced("acct-missing"), "`acct-missing`")

    def test_representative_hostile_value_exact_output(self) -> None:
        self.assertEqual(
            render_report.fenced("rule|id`x @all *raw*"),
            r"`rule\|id&#96;x @&#8203;all *raw*`",
        )

    def test_mention_boundaries_follow_the_shared_pattern(self) -> None:
        self.assertEqual(render_report.fenced("@all"), "`@&#8203;all`")
        self.assertEqual(render_report.fenced("@" + "a" * 39), "`@&#8203;" + "a" * 39 + "`")
        self.assertEqual(render_report.fenced("@" + "a" * 40), "`@&#8203;" + "a" * 40 + "`")
        self.assertEqual(render_report.fenced("foo@bar.com"), "`foo@bar.com`")
        self.assertEqual(render_report.fenced("a@all"), "`a@all`")
        self.assertEqual(render_report.fenced("path/@all"), "`path/@all`")
        self.assertEqual(render_report.fenced("ping @all!"), "`ping @&#8203;all!`")

    def test_output_has_exactly_one_outer_backtick_on_each_side(self) -> None:
        for value in ["", "a|b", "a`b", "@all", "plain"]:
            with self.subTest(value=value):
                result = render_report.fenced(value)
                self.assertTrue(result.startswith("`"))
                self.assertTrue(result.endswith("`"))
                self.assertNotIn("`", result[1:-1])


if __name__ == "__main__":
    unittest.main()
