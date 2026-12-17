import unittest

from expense_split.balances import calculate_balances
from expense_split.loader import parse_ledger


def balances_for(people, *expenses):
    return calculate_balances(
        parse_ledger({"people": people, "expenses": list(expenses)})
    )


class CalculateBalancesTest(unittest.TestCase):
    def test_equal_split(self):
        balances = balances_for(
            ["Anna", "Ben"], {"paid_by": "Anna", "amount": "10.00"}
        )
        self.assertEqual(balances, {"Anna": 500, "Ben": -500})

    def test_payer_does_not_have_to_participate(self):
        balances = balances_for(
            ["Anna", "Ben", "Cara"],
            {"paid_by": "Anna", "amount": "10.00", "split_between": ["Ben", "Cara"]},
        )
        self.assertEqual(balances, {"Anna": 1000, "Ben": -500, "Cara": -500})

    def test_leftover_cent_is_not_lost(self):
        balances = balances_for(
            ["Anna", "Ben", "Cara"], {"paid_by": "Anna", "amount": "10.00"}
        )
        self.assertEqual(sum(balances.values()), 0)
        self.assertEqual(balances, {"Anna": 666, "Ben": -333, "Cara": -333})

    def test_leftover_cents_take_turns(self):
        # Each 0.01 expense is one leftover cent. After three of them everybody
        # has covered exactly one, and Anna, who paid, is owed the other two.
        cent = {"paid_by": "Anna", "amount": "0.01"}
        balances = balances_for(["Anna", "Ben", "Cara"], cent, cent, cent)
        self.assertEqual(balances, {"Anna": 2, "Ben": -1, "Cara": -1})

    def test_no_expenses(self):
        self.assertEqual(balances_for(["Anna", "Ben"]), {"Anna": 0, "Ben": 0})


if __name__ == "__main__":
    unittest.main()
