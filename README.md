# expense-split

A small command-line tool that helps friends, flatmates and travel groups
split shared expenses. It reads a JSON file, calculates each person's balance
and prints a short list of who pays whom.

- Money is calculated exactly, in decimals and whole cents.
- No cent is lost: when a sum does not divide evenly, the leftover cents are
  shared out in turns.
- A group of *n* people needs at most *n* − 1 transfers.

## Setup

You need Python 3.9 or newer. There are no other dependencies.

1. On the GitHub page of this repository press **Code → Download ZIP** and
   unpack it, or clone the repository with git.
2. Open a terminal in the folder that contains this README.

If the `python` command is not found, use `py` on Windows or `python3` on
macOS and Linux.

## Usage

```
python -m expense_split examples/trip.json
```

Output:

```
Balances:
  Anna   +154.05 EUR
  Ben    -35.50 EUR
  Cara   -45.94 EUR
  David  -72.61 EUR

Who pays whom:
  David -> Anna: 72.61 EUR
  Cara -> Anna: 45.94 EUR
  Ben -> Anna: 35.50 EUR
```

A plus means the person gets money back, a minus means the person owes money.

Paying everybody back separately for each expense would take 8 transfers here.
The tool needs 3.

Add `--json` to get the same result in a form that other programs can read:

```
python -m expense_split examples/trip.json --json
```

Output:

```json
{
  "currency": "EUR",
  "balances": {
    "Anna": "154.05",
    "Ben": "-35.50",
    "Cara": "-45.94",
    "David": "-72.61"
  },
  "transfers": [
    {
      "from": "David",
      "to": "Anna",
      "amount": "72.61"
    },
    {
      "from": "Cara",
      "to": "Anna",
      "amount": "45.94"
    },
    {
      "from": "Ben",
      "to": "Anna",
      "amount": "35.50"
    }
  ]
}
```

To use the shorter `expense-split` command, install the tool first:

```
pip install .
expense-split examples/trip.json
```

## Expense file

```json
{
  "currency": "EUR",
  "people": ["Anna", "Ben", "Cara"],
  "expenses": [
    {
      "description": "Museum",
      "paid_by": "Anna",
      "amount": "40.00",
      "split_between": ["Anna", "Ben"]
    }
  ]
}
```

| Field | Required | Meaning |
| --- | --- | --- |
| `currency` | no | Text printed after each amount |
| `people` | yes | Everybody in the group, each name once |
| `expenses` | yes | List of expenses, can be empty |
| `description` | no | What the money was spent on |
| `paid_by` | yes | Who paid; must be in `people` |
| `amount` | yes | More than zero, at most two decimal places |
| `split_between` | no | Who shares the expense; everybody if left out |

If the file has a mistake, the tool says which expense is wrong and exits with
code 1.

## Limitations

- Every expense is split equally between its participants.
- All expenses must be in one currency.
- The list of transfers is short, but for some groups an even shorter one exists.

Planned improvements are in the issue tracker.

## Tests

The tests need no extra packages. Run them from the same folder:

```
python -m unittest
```

The last line should be `OK`.

## Development

| File | Job |
| --- | --- |
| `expense_split/loader.py` | Reads and checks the JSON file |
| `expense_split/balances.py` | Calculates the balances |
| `expense_split/settlement.py` | Builds the list of transfers |
| `expense_split/cli.py` | Handles arguments and prints the report |

To contribute, open an issue first, then send a pull request that links to it.

## License

MIT, see [LICENSE](LICENSE).
