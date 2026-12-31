"""Compare saved routes on disjoint Masses using new position decisions."""

from __future__ import annotations

from collections import Counter, defaultdict

from ai.training.allpairs.questions.observe import (
    DATA,
    NAMES,
    collect,
    decisions,
    observe,
    sign,
)

from .route import ABSTAIN, CHECK, DEST, DIRECT, FLANKS, SEEDS, inputs, matrix, triples

VOTE = len(NAMES) + 3
FREQUENCY = VOTE + 1
type Routes = dict[tuple[str, int, int, str], Counter[int]]
type Table = dict[tuple[str, int], list[list[int]]]


def routes() -> Routes:
    """Report question recovery independently of prediction results."""
    counts: Routes = defaultdict(Counter)
    strict: Counter[tuple[str, int, int, str]] = Counter()
    for line in (DEST / "routes.txt").read_text().splitlines():
        kind, k, q, how, r, n = line.split()
        key = (kind, int(k), int(q), how)
        counts[key][int(r)] += 1
        strict[key] += int(n)
    print("pool k method request strict recovered abstained other")
    total: Counter[tuple[str, int, str]] = Counter()
    for key, c in sorted(counts.items()):
        kind, size, t, method = key
        if c.total() != len(SEEDS):
            raise ValueError("Missing decks")
        if method == "majority":
            continue
        if method == "route":
            total[(kind, size, method)] += c[t]
        if method == "route" or t in CHECK:
            print(
                kind,
                size,
                method,
                NAMES[t],
                strict[key],
                c[t],
                c[ABSTAIN],
                c.total() - c[t] - c[ABSTAIN],
            )
    for key3, nright in sorted(total.items()):
        print(*key3, "correct", nright)
    return counts


def record(rows: list[list[int]], gold: int, pred: list[int]) -> None:
    """Record outcome and changes from vote, counting abstention in between."""
    for row, v in zip(rows, pred, strict=True):
        row[1 - v * gold] += 1
        change = (v - pred[VOTE]) * gold
        if change:
            row[3 + (change < 0)] += 1
            if abs(change) == 2:
                row[5 + (change < 0)] += 1


def check() -> Table:
    """Tabulate each possible route once per test triple, including abstention."""
    words, counts, _, pairs = inputs()
    n = len(words)
    with (DATA / "train.groups").open() as a, (DATA / "test.groups").open() as b:
        if not set(a).isdisjoint(b):
            raise ValueError("Overlapping groups")
    (sample,) = collect(words, "test", 32)
    if not all(len(s) == 32 for s in sample):
        raise ValueError("Incomplete exposure")
    test = observe(words, sample, list(CHECK))
    train = matrix(n, 1)
    table: Table = defaultdict(lambda: [[0] * 7 for _ in range(FREQUENCY + 2)])
    opportunities = 0
    for i, j in triples(pairs, n):
        row = decisions(train, i, j)
        pred = [*row, -1, 0, 1, sign(sum(row)), sign(counts[i % n] - counts[j % n]), 0]
        gold = {q: sign(test[q][i] - test[q][j]) for q in CHECK}
        for q, v in gold.items():
            if v:
                record(table[("all", q)], v, pred)
        if row[DIRECT] * row[FLANKS] == -1:
            opportunities += 1
            if gold[DIRECT] and gold[FLANKS]:
                for q in (DIRECT, FLANKS):
                    record(table[("conflict", q)], gold[q], pred)
                    if gold[DIRECT] != gold[FLANKS]:
                        record(table[("opposed", q)], gold[q], pred)
    print("queries", 2 * len(pairs) * (len(pairs) - 1), "B opposed", opportunities)
    return table


def main() -> None:
    """Aggregate exactly across repeated predictions of the same test items."""
    chosen = routes()
    table = check()
    print("subset request pool k rule wins ties losses better worse toWin toLoss")
    for (subset, t), rows in sorted(table.items()):
        for label, index in (("named", t), ("vote", VOTE), ("frequency", FREQUENCY)):
            print(subset, NAMES[t], "-", 0, label, *rows[index])
        for (kind, size, q, method), c in sorted(chosen.items()):
            if q == t:
                results = [sum(rows[i][j] * n for i, n in c.items()) for j in range(7)]
                print(subset, NAMES[q], kind, size, method, *results)


if __name__ == "__main__":
    main()
