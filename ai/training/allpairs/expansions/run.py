"""Learn recurring relationships between a Collection and one Mass, then check links."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.allpairs.expansions.discover import DATA, OUT, rows

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.allpairs.expansions.discover import Words

type Exchange = tuple[Words, str]
type Change = tuple[str, str]
type Families = dict[Words, dict[Change, set[str]]]


def references(split: str) -> dict[str, Counter[Exchange]]:
    """Read only the evaluation split. One type can have several linked examples."""
    with (DATA / f"{split}.ids").open() as ids, (DATA / f"{split}.txt").open() as text:
        lookup = dict(
            zip(map(int, ids), (tuple(s.casefold().split()) for s in text), strict=True)
        )
    counts: dict[str, Counter[Exchange]] = {"direct": Counter(), "indirect": Counter()}
    with (DATA / f"{split}.links").open() as links:
        for line in links:
            a, b, d, n = map(int, line.split())
            if not d and n < 2:
                continue
            x, y = sorted((lookup[a], lookup[b]), key=len, reverse=True)
            while x and y and x[0] == y[0]:
                x, y = x[1:], y[1:]
            while x and y and x[-1] == y[-1]:
                x, y = x[:-1], y[:-1]
            if (
                len(x) in {2, 3}
                and len(y) == 1
                and y[0] not in x
                and all(w[0].isalpha() for w in x + y)
            ):
                counts["direct" if d else "indirect"][(x, y[0])] += 1
    return counts


def learn() -> dict[Words, Counter[str]]:
    """Keep distinct shared exteriors."""
    direct: dict[Words, Counter[str]] = defaultdict(Counter)
    with (OUT / "frames.tsv").open() as stream:
        for line in stream:
            x, y, *_ = line.split("\t")
            direct[tuple(x.split())][y] += 1
    return direct


def origins(x: Words) -> Iterator[tuple[Words, Words, str]]:
    """Form exact and pooled origins at each position."""
    for i, w in enumerate(x):
        yield (
            (*x[:i], "", *x[i + 1 :]),
            ("*",) * i + ("",) + ("*",) * (len(x) - i - 1),
            w,
        )


def families(direct: dict[Words, Counter[str]]) -> Families:
    """Compare member and output spellings, then align relationships."""
    result: Families = defaultdict(lambda: defaultdict[(Change, set[str])](set))
    for x, units in direct.items():
        for key, pool, w in origins(x):
            for y in units:
                i = 0
                while i < min(len(w), len(y)) and w[i] == y[i]:
                    i += 1
                if i >= 2:
                    change = (w[i:], y[i:])
                    result[key][change].add(w[:i])
                    result[pool][change].add(w[:i])
    return result


class Proposal(NamedTuple):
    """One rule and its surviving evidence."""

    output: str
    count: int
    pooled: int
    key: Words
    change: Change


def apply(x: Words, table: Families, uses: Counter[str]) -> Iterator[Proposal]:
    """Never count the proposed stem as a source."""
    for key, pool, w in origins(x):
        for (old, new), group in table.get(key, {}).items():
            if len(group) < 2 or not w.endswith(old):
                continue
            stem = w.removesuffix(old)
            y = stem + new
            count = len(group) - int(stem in group)
            if len(stem) >= 2 and count >= 2 and y in uses and y not in x:
                broad = table[pool][(old, new)]
                yield Proposal(
                    y, count, len(broad) - int(stem in broad), key, (old, new)
                )


def audit(
    queries: set[Words],
) -> tuple[Counter[str], Counter[Words], dict[Words, set[str]]]:
    """Find even short and crowded full exterior matches independent of discovery."""
    corpus = list(rows())
    uses = Counter(w for row in corpus for w in row)
    phrases: Counter[Words] = Counter()
    slots: dict[tuple[int, Words], set[Words]] = defaultdict(set)
    starts = {x[0] for x in queries}
    for row in corpus:
        for i, w in enumerate(row):
            if w in starts:
                for size in range(2, min(3, len(row) - i) + 1):
                    x = row[i : i + size]
                    if x in queries:
                        phrases[x] += 1
                        slots[(i, row[:i] + row[i + size :])].add(x)
    matches: dict[Words, set[str]] = defaultdict(set)
    for row in corpus:
        for i, w in enumerate(row):
            for x in slots.get((i, row[:i] + row[i + 1 :]), ()):
                matches[x].add(w)
    return uses, phrases, matches


def choose(votes: Counter[str], uses: Counter[str]) -> str:
    """Prefer most observed output for equal support."""
    return min(votes, key=lambda w: (-votes[w], -uses[w], w), default="")


def main() -> None:  # ruff: ignore[too-many-locals]
    """Score one reserved split."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    split: str = parser.parse_args().split
    channels = references(split)
    uses, phrases, matches = audit({x for pairs in channels.values() for x, _ in pairs})
    direct = learn()
    table = families(direct)
    print(
        "frames types origins recurrent",
        sum(counts.total() for counts in direct.values()),
        sum(map(len, direct.values())),
        sum("*" not in key for key in table),
        sum(
            len(group) >= 2
            for key, changes in table.items()
            if "*" not in key
            for group in changes.values()
        ),
    )
    with (OUT / f"{split}.tsv").open("w") as trace:
        print(
            "channel phrase target rows phrases uses raw direct family pool common options rule".replace(
                " ", "\t"
            ),
            file=trace,
        )
        for channel, pairs in channels.items():
            stats: dict[str, Counter[str]] = defaultdict(Counter)
            for (x, y), n in sorted(pairs.items()):
                proposals = list(apply(x, table, uses))
                exact: Counter[str] = Counter()
                general: Counter[str] = Counter()
                for p in proposals:
                    exact[p.output] = max(exact[p.output], p.count)
                    general[p.output] = max(general[p.output], p.pooled)
                votes = direct.get(x, Counter())
                first = choose(votes, uses)
                best = choose(exact, uses) or first
                broad = choose(general, uses) or first
                common = choose(Counter(dict.fromkeys(exact, 1)), uses) or first
                rule = next(
                    (
                        p
                        for p in proposals
                        if p.output == best and p.count == exact[best]
                    ),
                    None,
                )
                raw = y in matches[x]
                print(
                    channel,
                    " ".join(x),
                    y,
                    n,
                    phrases[x],
                    uses[y],
                    int(raw),
                    first,
                    best,
                    broad,
                    common,
                    len(exact),
                    rule,
                    sep="\t",
                    file=trace,
                )
                groups = ["types"]
                if not raw:
                    groups.append("unseen")
                    if all(w.isalpha() for w in (*x, y)):
                        groups.append("unseen_alpha")
                    if not phrases[x]:
                        groups.append("missing_phrase")
                    if rule:
                        groups.append("later" if rule.key[0] else "initial")
                if len(exact) > 1:
                    groups.append("choice")
                values = {
                    "total": True,
                    "unit": bool(uses[y]),
                    "direct_offered": bool(votes),
                    "family_offered": bool(exact),
                    "reachable": y in votes or y in exact,
                    "first": first == y,
                    "best": best == y,
                    "broad": broad == y,
                    "common": common == y,
                    "gain": best == y != first,
                    "loss": first == y != best,
                    "pool_gain": best == y != broad,
                    "pool_loss": broad == y != best,
                    "freq_gain": best == y != common,
                    "freq_loss": common == y != best,
                }
                for group in [*groups, "rows"]:
                    stats[group].update(
                        {
                            k: int(v) * (n if group == "rows" else 1)
                            for k, v in values.items()
                        }
                    )
            for group in sorted(stats):
                print(channel, group, *stats[group].values())


if __name__ == "__main__":
    main()
