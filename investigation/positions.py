"""Payout for a set of purchases in one game, with one shared final score."""

from .scores import cells, pays


def lot_floor(purchases, payout=1):
    """Compute the worst net after costs for (ticket, units, spend) lots.

    Use a common integer scale. With quantities in whole shares, spend in cents
    and a one-dollar payoff, pass payout=100. With quantities and dollars both
    recorded in millionths, use payout=1. Each spend includes the observed fee.
    """
    lots = list(purchases)
    if not lots or type(payout) is not int or payout <= 0:
        raise ValueError("Need purchases and a positive integer payout")
    for _, units, spend in lots:
        if type(units) is not int or units <= 0 or type(spend) is not int or spend < 0:
            raise ValueError("Units must be positive and costs nonnegative integers")
    return min(
        sum(pays(t, *score) * n * payout - c for t, n, c in lots)
        for _, _, score in cells([t for t, _, _ in lots])
        if score is not None
    )


def main():
    from .scores import Ticket

    home = Ticket("margin", ">", 0.5)
    away = Ticket("margin", "<", 0.5)
    first = [(home, 100, 4800), (away, 60, 2940)]
    second = [(home, 50, 2400), (away, 90, 4410)]
    separate = lot_floor(first, 100) + lot_floor(second, 100)
    joint = lot_floor(first + second, 100)
    print("Hypothetical two-buyer example")
    print(f"Sum of individual minima: {separate / 100:+.2f} dollars")
    print(f"Minimum with one shared final score: {joint / 100:+.2f} dollars")


if __name__ == "__main__":
    main()
