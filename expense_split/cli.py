"""Command-line interface."""

import argparse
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


def main(argv=None):
    """Run the command and return its exit code: 0 for success, 1 for a bad file."""
    parser = argparse.ArgumentParser(
        prog="expense-split",
        description="Split shared expenses fairly and print who pays whom.",
    )
    parser.add_argument("file", help="JSON file with people and expenses")
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s {__version__}"
    )
    args = parser.parse_args(argv)

    try:
        ledger = load_ledger(args.file)
    except ExpenseFileError as error:
        print(f"expense-split: error: {error}", file=sys.stderr)
        return 1

    print(format_report(ledger))
    return 0
