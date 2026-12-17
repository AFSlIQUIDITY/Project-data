"""Calculate how much each person is owed or owes."""


def calculate_balances(ledger):
    """Return {person: cents}.

    A positive balance means the person gets money back, a negative one means
    the person owes money. The balances always add up to exactly zero.
    """
    balances = {person: 0 for person in ledger.people}
    extra_cents = {person: 0 for person in ledger.people}

    for expense in ledger.expenses:
        balances[expense.paid_by] += expense.cents
        for person, share in _split(expense, extra_cents).items():
            balances[person] -= share
    return balances


def _split(expense, extra_cents):
    """Split one expense into equal shares without losing a cent.

    10.00 / 3 leaves one cent over. Leftover cents go to the participants who
    have taken the fewest so far, so nobody is always the one who pays more.
    extra_cents keeps that count and is updated here.
    """
    share, leftover = divmod(expense.cents, len(expense.split_between))
    shares = {person: share for person in expense.split_between}

    # sorted() is stable: on a tie the order in the file decides
    by_extra = sorted(expense.split_between, key=lambda person: extra_cents[person])
    for person in by_extra[:leftover]:
        shares[person] += 1
        extra_cents[person] += 1
    return shares
