"""Issue #230: pin the boundary behaviour of Finding in scripts/render_report.py.

Finding is the TypedDict every state-marker entry and change-list row is built from.
At runtime it is a plain dict constructor: it enforces neither the required keys nor
the value types, and it stores strings verbatim without escaping them. The five
declared string keys are the contract encode_state, decode_state, finding_rows and
render rely on. These tests pin that contract without changing production code,
escaping, or the hidden state comment.
"""

from __future__ import annotations

import sys
import typing
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import render_report  # noqa: E402  (must come after sys.path insert)

REQUIRED_FIELDS = {"account", "fingerprint", "message", "rule", "severity"}


class TestFindingBoundary(unittest.TestCase):
    """Finding's typed-dict declaration and its plain-dict runtime behaviour."""

    def test_declares_exactly_five_required_string_fields(self) -> None:
        self.assertTrue(typing.is_typeddict(render_report.Finding))
        self.assertEqual(set(render_report.Finding.__annotations__), REQUIRED_FIELDS)
        self.assertEqual(render_report.Finding.__required_keys__, frozenset(REQUIRED_FIELDS))
        self.assertEqual(render_report.Finding.__optional_keys__, frozenset())
        self.assertTrue(render_report.Finding.__total__)

    def test_empty_call_is_an_empty_dict_boundary(self) -> None:
        """Boundary: a TypedDict call does not enforce required keys at runtime."""
        self.assertEqual(render_report.Finding(), {})
        self.assertEqual(render_report.Finding({}), {})

    def test_non_string_values_are_not_coerced_at_the_boundary(self) -> None:
        finding = render_report.Finding(severity=1)
        self.assertEqual(finding, {"severity": 1})

    def test_dict_argument_is_copied_not_aliased(self) -> None:
        source = {"account": "GACCOUNT"}
        finding = render_report.Finding(source)
        self.assertEqual(finding, source)
        self.assertIsNot(finding, source)

    def test_representative_finding_round_trips_all_fields_verbatim(self) -> None:
        fields = {
            "account": "GBQHXYDEJD6NEIUQ5NYDBVNTRCACJXMLO32JUQHBGO524NMVYOMIN5CP",
            "fingerprint": "a" * 64,
            "message": "no signers on the account",
            "rule": "acct-missing",
            "severity": "high",
        }
        finding = render_report.Finding(**fields)
        self.assertIsInstance(finding, dict)
        self.assertEqual(finding, fields)
        self.assertEqual(list(finding), ["account", "fingerprint", "message", "rule", "severity"])

    def test_hostile_values_are_stored_without_escaping(self) -> None:
        message = "unsafe <b>|@all`\nnext"
        finding = render_report.Finding(
            account="acct",
            fingerprint="f" * 64,
            message=message,
            rule="rule|id",
            severity="warn",
        )
        self.assertEqual(finding["message"], message)
        self.assertEqual(finding["rule"], "rule|id")
        self.assertEqual(finding["account"], "acct")


if __name__ == "__main__":
    unittest.main()
