"""Read and validate the JSON file with expenses.

Amounts are parsed as Decimal and stored as whole cents (int), so binary
floating point never touches the money.
"""

import json
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation

CENT = Decimal("0.01")
MAX_AMOUNT = Decimal("1000000000000")


class ExpenseFileError(Exception):
    """The expense file is missing, unreadable or has invalid content."""


@dataclass(frozen=True)
class Expense:
    """One payment: who paid, how many cents, and who shares the cost."""

    description: str
    paid_by: str
    cents: int
    split_between: tuple


@dataclass(frozen=True)
class Ledger:
    """The checked content of an expense file."""

    currency: str
    people: tuple
    expenses: tuple


def load_ledger(path):
    """Read the file at path and return a validated Ledger."""
    try:
        with open(path, encoding="utf-8-sig") as file:
            # parse_float=Decimal keeps 0.1 as exactly 0.1
            data = json.load(file, parse_float=Decimal)
    except OSError as error:
        raise ExpenseFileError(f"cannot read {path}: {error.strerror}") from error
    except UnicodeDecodeError as error:
        raise ExpenseFileError(f"{path} is not a UTF-8 text file") from error
    except ValueError as error:
        raise ExpenseFileError(f"{path} is not valid JSON: {error}") from error
    return parse_ledger(data)


def parse_ledger(data):
    """Turn already decoded JSON data into a validated Ledger."""
    if not isinstance(data, dict):
        raise ExpenseFileError("the file must contain a JSON object")

    currency = data.get("currency", "")
    if not isinstance(currency, str):
        raise ExpenseFileError('"currency" must be text')

    people = _parse_names(data.get("people"), '"people"')

    raw_expenses = data.get("expenses")
    if not isinstance(raw_expenses, list):
        raise ExpenseFileError('"expenses" must be a list')
    expenses = tuple(
        _parse_expense(raw, number, people)
        for number, raw in enumerate(raw_expenses, start=1)
    )
    return Ledger(currency=currency, people=people, expenses=expenses)


def _parse_expense(raw, number, people):
    """Check one item of "expenses"; number is its position, used in errors."""
    where = f"expense {number}"
    if not isinstance(raw, dict):
        raise ExpenseFileError(f"{where}: must be a JSON object")

    description = raw.get("description", "")
    if not isinstance(description, str):
        raise ExpenseFileError(f'{where}: "description" must be text')
    if description:
        where = f"{where} ({description})"

    paid_by = raw.get("paid_by")
    if paid_by not in people:
        raise ExpenseFileError(f'{where}: "paid_by" is not in "people": {paid_by!r}')

    # Without "split_between" the expense is shared by everybody.
    split_between = people
    if "split_between" in raw:
        split_between = _parse_names(raw["split_between"], f'{where}: "split_between"')
        for name in split_between:
            if name not in people:
                raise ExpenseFileError(
                    f'{where}: "split_between" has a name not in "people": {name!r}'
                )

    return Expense(
        description=description,
        paid_by=paid_by,
        cents=_parse_cents(raw.get("amount"), where),
        split_between=split_between,
    )


def _parse_names(raw, where):
    """Return a tuple of unique, non-empty names."""
    if not isinstance(raw, list) or not raw:
        raise ExpenseFileError(f"{where} must be a non-empty list of names")
    for name in raw:
        if not isinstance(name, str) or not name.strip():
            raise ExpenseFileError(f"{where} must contain only non-empty names")
    if len(set(raw)) != len(raw):
        raise ExpenseFileError(f"{where} contains the same name twice")
    return tuple(raw)


def _parse_cents(raw, where):
    """Convert an amount such as "12.50" to whole cents (1250)."""
    # bool is a subclass of int, and NaN/Infinity arrive as float
    if isinstance(raw, bool) or not isinstance(raw, (int, str, Decimal)):
        raise ExpenseFileError(f'{where}: "amount" must be a number')
    try:
        amount = Decimal(raw)
    except InvalidOperation as error:
        raise ExpenseFileError(f'{where}: "amount" is not a number: {raw!r}') from error

    if not amount.is_finite() or amount <= 0:
        raise ExpenseFileError(f'{where}: "amount" must be greater than zero')
    if amount > MAX_AMOUNT:
        raise ExpenseFileError(f'{where}: "amount" is too large')

    rounded = amount.quantize(CENT)
    if rounded != amount:
        raise ExpenseFileError(f'{where}: "amount" has more than two decimal places')
    return int(rounded * 100)
