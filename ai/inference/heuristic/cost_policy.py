"""Check joint question and round budgets on every three- and four-Entity state."""

from __future__ import annotations

from functools import cache
from itertools import combinations, permutations

from similarity import Question, differences, questions

type Graph = tuple[int, tuple[Question, ...]]


def rename(order: tuple[int, ...], edges: set[Question]) -> tuple[Question, ...]:
    """Relabel the groups and remove duplicate comparisons."""
    renamed: set[Question] = set()
    for a, b in edges:
        i, j = order.index(a), order.index(b)
        renamed.add((min(i, j), max(i, j)))
    return tuple(sorted(renamed))


def graphs() -> set[Graph]:
    """Find all comparison graphs after contracting any set of known ties."""
    result: set[Graph] = set()
    for n in (3, 4):
        size = len(differences(n))
        merged = {tuple(range(size))}
        pairs = questions(n)
        for a, b in pairs:
            merged.update(
                {
                    tuple(labels[a] if v == labels[b] else v for v in labels)
                    for labels in merged
                    if labels[a] != labels[b]
                }
            )
        for labels in merged:
            groups = set(labels)
            edges = {(labels[i], labels[j]) for i, j in pairs if labels[i] != labels[j]}

            # Canonicalize by trying all names for the remaining classes.
            result.add(
                (
                    len(groups),
                    min(rename(order, edges) for order in permutations(groups)),
                )
            )
    return result


def check(size: int, pairs: tuple[Question, ...]) -> None:
    """Test every consistent set of strict prior comparisons in one graph."""
    sheets = sorted(
        {
            sum((ranks[i] < ranks[j]) << k for k, (i, j) in enumerate(pairs))
            for ranks in permutations(range(size))
        }
    )
    yes = [
        sum(((s >> k) & 1) << i for i, s in enumerate(sheets))
        for k in range(len(pairs))
    ]
    start = (1 << len(sheets)) - 1
    states = {start}
    for mask in yes:
        states.update(
            {part for state in states for part in (state & mask, state & ~mask) if part}
        )

    @cache
    def pending(state: int) -> tuple[int, ...]:
        return tuple(i for i, mask in enumerate(yes) if 0 < (state & mask) < state)

    @cache
    def feasible(state: int, caps: tuple[int, ...]) -> bool:
        """Test nonincreasing total question limits indexed by finishing round."""
        if state.bit_count() == 1:
            return True
        if not caps or caps[0] < 1:
            return False
        available = pending(state)
        if len(available) <= caps[0]:
            return True
        # We cannot finish this round. The next cap must fit a
        # distinguishing binary transcript for every surviving possibility.
        if len(caps) < 2 or state.bit_count() > 1 << caps[1]:
            return False
        for count in range(1, caps[1]):
            after = tuple(b - count for b in caps[1:] if b > count)
            for batch in combinations(available, count):
                parts = [state]
                for i in batch:
                    parts = [v for s in parts for v in (s & yes[i], s & ~yes[i]) if v]
                parts.sort(key=int.bit_count, reverse=True)
                if all(feasible(s, after) for s in parts):
                    return True
        return False

    def frontier(state: int) -> tuple[int, ...]:
        """Find every fixed-round optimum through the last possible useful round."""
        cap = len(pending(state))
        low = (state.bit_count() - 1).bit_length()
        result: list[int] = []
        for rounds in range(1, cap + 1):
            while cap > low and feasible(state, (cap - 1,) * rounds):
                cap -= 1
            result.append(cap)
            if cap == low or rounds >= cap:
                result.extend([cap] * (len(pending(state)) - rounds))
                break
        return tuple(result)

    for state in sorted(states):
        costs = frontier(state)
        if costs and feasible(state, tuple(q - 1 for q in costs)):
            raise ValueError(
                f"Found a joint improvement {size} {pairs} {state} {costs}"
            )
    print(size, len(pairs), len(states), frontier(start), flush=True)


def main() -> None:
    """List class counts, comparisons, tested states and from-scratch budgets."""
    print("Classes, legal pairs, states, budgets with no prior strict comparisons")
    for size, pairs in sorted(graphs()):
        check(size, pairs)


if __name__ == "__main__":
    main()
