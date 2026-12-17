import random
import unittest

from expense_split.settlement import Transfer, settle


class SettleTest(unittest.TestCase):
    def test_nothing_to_settle(self):
        self.assertEqual(settle({"Anna": 0, "Ben": 0}), [])

    def test_one_debt(self):
        self.assertEqual(
            settle({"Anna": 500, "Ben": -500}), [Transfer("Ben", "Anna", 500)]
        )

    def test_middle_person_is_skipped(self):
        # Cara owes Ben and Ben owes Anna the same sum: one transfer is enough.
        self.assertEqual(
            settle({"Anna": 300, "Ben": 0, "Cara": -300}),
            [Transfer("Cara", "Anna", 300)],
        )

    def test_rejects_balances_that_do_not_add_up(self):
        with self.assertRaises(ValueError):
            settle({"Anna": 500, "Ben": -400})

    def test_random_groups_are_settled_with_few_transfers(self):
        generator = random.Random(1)
        for _ in range(200):
            size = generator.randint(2, 10)
            balances = {f"P{i}": generator.randint(-9999, 9999) for i in range(size)}
            balances["P0"] -= sum(balances.values())

            transfers = settle(balances)

            self.assertLessEqual(len(transfers), size - 1)
            for transfer in transfers:
                self.assertGreater(transfer.cents, 0)
                balances[transfer.sender] += transfer.cents
                balances[transfer.receiver] -= transfer.cents
            self.assertEqual(set(balances.values()), {0})


if __name__ == "__main__":
    unittest.main()
