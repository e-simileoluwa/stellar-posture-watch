"""Issue #231: pin the boundary behaviour of Refused in scripts/render_report.py.

Refused is the renderer's refusal exception: main() maps it to exit 2 with no partial
body, and callers catch it separately from OSError. It is a direct Exception subclass,
so args and str() follow the standard Exception contract. These tests pin the empty
and representative boundaries without changing production code, escaping, or the
hidden state comment.
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import render_report  # noqa: E402  (must come after sys.path insert)


class TestRefusedBoundary(unittest.TestCase):
    """Refused is a plain Exception subtype with standard args semantics."""

    def test_is_a_direct_exception_subclass_and_not_oserror(self) -> None:
        self.assertEqual(render_report.Refused.__bases__, (Exception,))
        self.assertTrue(issubclass(render_report.Refused, Exception))
        self.assertFalse(issubclass(render_report.Refused, OSError))

    def test_no_argument_boundary(self) -> None:
        exc = render_report.Refused()
        self.assertEqual(exc.args, ())
        self.assertEqual(str(exc), "")
        self.assertIsInstance(exc, Exception)

    def test_empty_message_boundary(self) -> None:
        exc = render_report.Refused("")
        self.assertEqual(exc.args, ("",))
        self.assertEqual(str(exc), "")

    def test_multiple_arguments_follow_the_exception_contract(self) -> None:
        exc = render_report.Refused("first", 2)
        self.assertEqual(exc.args, ("first", 2))
        self.assertEqual(str(exc), "('first', 2)")

    def test_representative_message_is_preserved(self) -> None:
        message = "report report.json: is missing the 'ledger' field"
        exc = render_report.Refused(message)
        self.assertEqual(exc.args, (message,))
        self.assertEqual(str(exc), message)

    def test_raise_and_catch_as_itself_and_as_exception(self) -> None:
        with self.assertRaises(render_report.Refused) as ctx:
            raise render_report.Refused("refused: hostile <value> | @all")
        self.assertEqual(str(ctx.exception), "refused: hostile <value> | @all")
        try:
            raise render_report.Refused("boom")
        except Exception as caught:
            self.assertIsInstance(caught, render_report.Refused)
            self.assertEqual(str(caught), "boom")


if __name__ == "__main__":
    unittest.main()
