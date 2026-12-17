import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from expense_split.cli import format_json, format_money, main
from expense_split.loader import parse_ledger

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

    def test_json_output(self):
        output = io.StringIO()
        with redirect_stdout(output):
            exit_code = main([str(EXAMPLE), "--json"])
        self.assertEqual(exit_code, 0)
        self.assertEqual(
            json.loads(output.getvalue()),
            {
                "currency": "EUR",
                "balances": {
                    "Anna": "154.05",
                    "Ben": "-35.50",
                    "Cara": "-45.94",
                    "David": "-72.61",
                },
                "transfers": [
                    {"from": "David", "to": "Anna", "amount": "72.61"},
                    {"from": "Cara", "to": "Anna", "amount": "45.94"},
                    {"from": "Ben", "to": "Anna", "amount": "35.50"},
                ],
            },
        )

    def test_json_output_without_expenses(self):
        ledger = parse_ledger({"people": ["Anna"], "expenses": []})
        self.assertEqual(
            json.loads(format_json(ledger)),
            {"currency": "", "balances": {"Anna": "0.00"}, "transfers": []},
        )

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
