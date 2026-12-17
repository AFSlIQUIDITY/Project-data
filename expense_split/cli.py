"""Command-line interface."""

import argparse
import json
import sys

from expense_split import __version__
from expense_split.balances import calculate_balances
from expense_split.loader import ExpenseFileError, load_ledger
from expense_split.settlement import settle


def format_money(cents, currency=""):
    """Format whole cents, for example 1250 -> '12.50 EUR'."""
    sign = "-" if cents < 0 else ""
    whole, rest = divmod(abs(cents), 100)
    return f"{sign}{whole}.{rest:02d} {currency}".rstrip()


def format_report(ledger):
    """Return the full text report for a ledger."""
    balances = calculate_balances(ledger)
    width = max(len(person) for person in ledger.people)

    lines = ["Balances:"]
    for person, cents in balances.items():
        sign = "+" if cents > 0 else ""
        lines.append(f"  {person:<{width}}  {sign}{format_money(cents, ledger.currency)}")

    lines += ["", "Who pays whom:"]
    transfers = settle(balances)
    for transfer in transfers:
        money = format_money(transfer.cents, ledger.currency)
        lines.append(f"  {transfer.sender} -> {transfer.receiver}: {money}")
    if not transfers:
        lines.append("  Nobody owes anything.")
    return "\n".join(lines)


def format_json(ledger):
    """Return balances and transfers as JSON text for other programs.

    Amounts are strings such as "12.50", so no program reads them as floats.
    """
    balances = calculate_balances(ledger)
    report = {
        "currency": ledger.currency,
        "balances": {person: format_money(cents) for person, cents in balances.items()},
        "transfers": [
            {
                "from": transfer.sender,
                "to": transfer.receiver,
                "amount": format_money(transfer.cents),
            }
            for transfer in settle(balances)
        ],
    }
    return json.dumps(report, indent=2)


def main(argv=None):
    """Run the command and return its exit code: 0 for success, 1 for a bad file."""
    parser = argparse.ArgumentParser(
        prog="expense-split",
        description="Split shared expenses fairly and print who pays whom.",
    )
    parser.add_argument("file", help="JSON file with people and expenses")
    parser.add_argument(
        "--json", action="store_true", help="print the result as JSON"
    )
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s {__version__}"
    )
    args = parser.parse_args(argv)

    try:
        ledger = load_ledger(args.file)
    except ExpenseFileError as error:
        print(f"expense-split: error: {error}", file=sys.stderr)
        return 1

    print(format_json(ledger) if args.json else format_report(ledger))
    return 0
