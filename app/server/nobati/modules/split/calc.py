"""The pure calculation: points (SPLIT-2) and the choice among all allowed ways (SPLIT-6)."""

from collections.abc import Sequence

MISSING = 3


def rounded(top: int, bottom: int) -> int:
    """To the nearest whole number, halves up."""
    return (2 * top + bottom) // (2 * bottom)


def points(rating: Sequence[int | None]) -> list[int]:
    """One person's points per chore. A missing rating counts as 3."""
    filled = [MISSING if r is None else r for r in rating]
    return [rounded(r * 10000, sum(filled)) for r in filled]


type Key = tuple[list[int], int, list[int]]  # totals from high to low, this week's points, owners


class Search:
    """Tries the ways depth first and leaves a branch as soon as it cannot beat the best one found.

    The big chores go first, because that rules out more. Owners are still compared in chore order.
    """

    def __init__(self, table: list[list[int]], allowed: list[list[int]], totals: list[int]):
        self.table = table  # table[person][chore]
        self.allowed = allowed  # allowed[chore]
        self.totals = totals
        chores = range(len(allowed))
        self.order = sorted(chores, key=lambda c: -sum(table[p][c] for p in allowed[c]))
        self.cheapest = [min(table[p][c] for p in allowed[c]) for c in chores]
        self.owners = [-1] * len(allowed)
        self.loads = list(totals)
        self.seen: dict[tuple[int, ...], list[int]] = {}
        self.best = self.first_guess()

    def key(self, owners: list[int]) -> Key:
        loads = list(self.totals)
        for chore, person in enumerate(owners):
            loads[person] += self.table[person][chore]
        return sorted(loads, reverse=True), sum(loads) - sum(self.totals), list(owners)

    def first_guess(self) -> Key:
        """A good way to start from: give out one by one, then move and exchange while that helps."""
        loads = list(self.totals)
        owners = [-1] * len(self.allowed)
        for c in self.order:
            p = min(self.allowed[c], key=lambda p: (loads[p] + self.table[p][c], self.table[p][c], p))
            owners[c] = p
            loads[p] += self.table[p][c]
        best = self.key(owners)
        better = True
        while better:
            better = False
            for a in range(len(owners)):
                for p in self.allowed[a]:
                    found = self.key([*owners[:a], p, *owners[a + 1 :]])
                    if found < best:
                        best, owners, better = found, list(found[2]), True
                for b in range(a + 1, len(owners)):
                    if owners[b] in self.allowed[a] and owners[a] in self.allowed[b]:
                        swapped = list(owners)
                        swapped[a], swapped[b] = owners[b], owners[a]
                        found = self.key(swapped)
                        if found < best:
                            best, owners, better = found, swapped, True
        return best

    def hopeless(self, depth: int) -> bool:
        """Whether no way of giving out the rest can beat the best one."""
        rest = self.order[depth:]
        open_points = sum(self.cheapest[c] for c in rest)
        total = sum(self.loads) - sum(self.totals) + open_points
        # Spreading the open points as evenly as the loads allow gives the lowest totals there could be.
        even = self.spread(open_points)
        # And each open chore goes somewhere, so the highest total is at least this.
        high = sorted(self.loads, reverse=True)
        for c in rest:
            high[0] = max(high[0], min(self.loads[p] + self.table[p][c] for p in self.allowed[c]))
        best_loads, best_sum, best_owners = self.best
        bound = max(even, high)
        if (bound, total) != (best_loads, best_sum):
            return (bound, total) > (best_loads, best_sum)
        first = [self.allowed[c][0] if owner < 0 else owner for c, owner in enumerate(self.owners)]
        return first >= best_owners

    def spread(self, points: int) -> list[int]:
        """The totals from high to low after pouring the points onto the lowest ones."""
        low = sorted(self.loads)
        filled, count = 0, 0
        for load in low:
            if count and load * count - filled >= points:
                break
            filled, count = filled + load, count + 1
        level, more = divmod(filled + points, count)
        return sorted([level + 1] * more + [level] * (count - more) + low[count:], reverse=True)

    def run(self, depth: int = 0) -> None:
        if depth == len(self.order):
            self.best = min(self.best, self.key(self.owners))
            return
        if self.hopeless(depth):
            return
        # the same totals after the same chores: only the first in number order can still win
        state = (depth, *self.loads)
        known = self.seen.get(state)
        if known is not None and known <= self.owners:
            return
        self.seen[state] = list(self.owners)
        c = self.order[depth]
        for p in self.allowed[c]:  # in number order, so the first way to a state is usually the best
            self.owners[c] = p
            self.loads[p] += self.table[p][c]
            self.run(depth + 1)
            self.loads[p] -= self.table[p][c]
            self.owners[c] = -1


def choose(table: list[list[int]], cannot: Sequence[Sequence[int]], totals: list[int]) -> list[int]:
    """The owner of each chore, as numbers of people from 0."""
    allowed = [[p for p in range(len(table)) if p not in out] for out in cannot]
    if not allowed:
        return []
    search = Search(table, allowed, totals)
    search.run()
    return search.best[2]
