"""Turn balances into a short list of payments."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Transfer:
    """One payment that the sender has to make to the receiver."""

    sender: str
    receiver: str
    cents: int


def settle(balances):
    """Return the transfers that bring every balance to zero.

    Greedy method: the person who owes the most pays the person who is owed
    the most, until nobody owes anything. Every transfer settles at least one
    person, so a group of n people needs at most n - 1 transfers.
    """
    remaining = {person: cents for person, cents in balances.items() if cents != 0}
    transfers = []

    while remaining:
        sender = min(remaining, key=remaining.get)
        receiver = max(remaining, key=remaining.get)
        cents = min(-remaining[sender], remaining[receiver])
        if cents <= 0:
            raise ValueError("balances must add up to zero")

        transfers.append(Transfer(sender, receiver, cents))
        remaining[sender] += cents
        remaining[receiver] -= cents
        for person in (sender, receiver):
            if remaining[person] == 0:
                del remaining[person]
    return transfers
