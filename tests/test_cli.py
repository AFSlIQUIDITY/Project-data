import io
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from expense_split.cli import format_money, main

EXAMPLE = Path(__file__).parent.parent / "examples" / "trip.json"

EXPECTED_REPORT = """\
Balances:
  Anna   +154.05 EUR
  Ben    -35.50 EUR
  Cara   -45.94 EUR
  David  -72.61 EUR

Who pays whom:
  David -> Anna: 72.61 EUR
  Cara -> Anna: 45.94 EUR
  Ben -> Anna: 35.50 EUR
"""


class CliTest(unittest.TestCase):
    def test_example_report(self):
        output = io.StringIO()
        with redirect_stdout(output):
            exit_code = main([str(EXAMPLE)])
        self.assertEqual(exit_code, 0)
        self.assertEqual(output.getvalue(), EXPECTED_REPORT)

    def test_bad_file_gives_short_error(self):
        errors = io.StringIO()
        with redirect_stderr(errors):
            exit_code = main(["no-such-file.json"])
        self.assertEqual(exit_code, 1)
        self.assertIn("expense-split: error: cannot read", errors.getvalue())

    def test_format_money(self):
        self.assertEqual(format_money(5, "EUR"), "0.05 EUR")
        self.assertEqual(format_money(-1250), "-12.50")


if __name__ == "__main__":
    unittest.main()
