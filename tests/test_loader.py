import json
import os
import tempfile
import unittest

from expense_split.loader import ExpenseFileError, load_ledger, parse_ledger


def ledger_data(**expense_changes):
    expense = {"description": "Pizza", "paid_by": "Anna", "amount": "10.00"}
    expense.update(expense_changes)
    return {"currency": "EUR", "people": ["Anna", "Ben"], "expenses": [expense]}


class ParseLedgerTest(unittest.TestCase):
    def assert_rejected(self, data, message):
        with self.assertRaisesRegex(ExpenseFileError, message):
            parse_ledger(data)

    def test_valid_amounts_become_cents(self):
        for amount, cents in [("10.00", 1000), ("0.01", 1), (7, 700), ("7.5", 750)]:
            with self.subTest(amount=amount):
                ledger = parse_ledger(ledger_data(amount=amount))
                self.assertEqual(ledger.expenses[0].cents, cents)

    def test_split_between_defaults_to_everybody(self):
        ledger = parse_ledger(ledger_data())
        self.assertEqual(ledger.expenses[0].split_between, ("Anna", "Ben"))

    def test_rejects_invalid_amounts(self):
        for amount in [0, "-5", "abc", "", None, True, "NaN", "Infinity", "1e999999999"]:
            with self.subTest(amount=amount):
                self.assert_rejected(ledger_data(amount=amount), "amount")

    def test_rejects_fractions_of_a_cent(self):
        for amount in ["1.005", "1." + "0" * 40 + "1"]:
            with self.subTest(amount=amount):
                self.assert_rejected(ledger_data(amount=amount), "two decimal places")

    def test_rejects_unknown_people(self):
        self.assert_rejected(ledger_data(paid_by="Zoe"), "paid_by.*Zoe")
        self.assert_rejected(ledger_data(split_between=["Ana"]), "split_between.*Ana")

    def test_rejects_empty_or_repeated_participants(self):
        self.assert_rejected(ledger_data(split_between=[]), "non-empty")
        self.assert_rejected(ledger_data(split_between=["Ben", "Ben"]), "twice")

    def test_rejects_wrong_structure(self):
        self.assert_rejected([], "JSON object")
        self.assert_rejected({"expenses": []}, "people")
        self.assert_rejected({"people": ["Anna"]}, "expenses")


class LoadLedgerTest(unittest.TestCase):
    def load(self, text):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "expenses.json")
            with open(path, "w", encoding="utf-8") as file:
                file.write(text)
            return load_ledger(path)

    def test_json_number_is_read_exactly(self):
        # With float, 1.15 * 100 is 114.99999999999999 and a cent is lost.
        text = json.dumps(ledger_data(amount=1.15))
        self.assertEqual(self.load(text).expenses[0].cents, 115)

    def test_invalid_json(self):
        with self.assertRaisesRegex(ExpenseFileError, "not valid JSON"):
            self.load("{oops")

    def test_json_nan_is_rejected(self):
        text = json.dumps(ledger_data(amount=float("nan")))
        with self.assertRaisesRegex(ExpenseFileError, "amount"):
            self.load(text)

    def test_missing_file(self):
        with self.assertRaisesRegex(ExpenseFileError, "cannot read"):
            load_ledger("no-such-file.json")


if __name__ == "__main__":
    unittest.main()
