"""Chain of Responsibility: each tray hands out what it can and passes the rest to the next tray."""

from __future__ import annotations


class AtmError(Exception):
    pass


class InsufficientFundsError(AtmError):
    """The ATM holds less money than requested."""


class CannotDispenseError(AtmError):
    """There is enough money, but the amount cannot be made from the notes left."""


class Tray:
    """One handler of the chain: notes of a single denomination."""

    def __init__(self, denomination: int, count: int):
        if denomination <= 0 or count < 0:
            raise ValueError("denomination must be positive and count non-negative")
        self.denomination = denomination
        self.count = count
        self.next: Tray | None = None

    def set_next(self, tray: Tray) -> Tray:
        self.next = tray
        return tray

    def plan(self, amount: int) -> dict[int, int]:
        """Return {denomination: notes} for ``amount`` without touching the counts.

        Take what you can from this tray and pass the rest to ``self.next``.
        Raise CannotDispenseError if the chain cannot make the amount.
        TODO: implement. Then make test_greedy_is_not_enough pass (see the README).
        """
        most = min(self.count, amount // self.denomination)
        for take in range(most, -1, -1):
            rest = amount - take * self.denomination
            mine = {self.denomination: take} if take else {}
            if rest == 0:
                return mine
            if self.next is None:
                continue
            try:
                return {**mine, **self.next.plan(rest)}
            except CannotDispenseError:
                continue
        raise CannotDispenseError(f"cannot make {amount}")
class ATM:
    """Builds the chain of trays, largest denomination first. withdraw() is all or nothing."""

    def __init__(self, cash: dict[int, int]):
        self.trays = [Tray(d, c) for d, c in sorted(cash.items(), reverse=True)]
        for current, nxt in zip(self.trays, self.trays[1:]):
            current.set_next(nxt)

    @property
    def balance(self) -> int:
        return sum(t.denomination * t.count for t in self.trays)

    def notes(self) -> dict[int, int]:
        return {t.denomination: t.count for t in self.trays}

    def withdraw(self, amount: int) -> dict[int, int]:
        if amount <= 0:
            raise ValueError("amount must be positive")
        if amount > self.balance:
            raise InsufficientFundsError(f"the ATM holds only {self.balance}")
        if not self.trays:
            raise CannotDispenseError("the ATM is empty")
        plan = self.trays[0].plan(amount)
        for tray in self.trays:
            tray.count -= plan.get(tray.denomination, 0)
        return plan