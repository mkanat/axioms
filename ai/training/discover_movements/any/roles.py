"""Compare varying a crossing Collection with varying one outside the exchange."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.tatoeba import words
from ai.training.discover_movements.any.review import (
    SOURCES,
    WORK,
    key,
    sample,
)
from ai.training.discover_movements.any.score import Rating
from ai.training.discover_movements.any.transfer import (
    Tables,
    known_rows,
    lexical,
    proposals,
)
from ai.training.discover_movements.concordance import Pairs
from ai.training.discover_movements.survey import moved

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator, Sequence

    from ai.training.discover_movements.any.transfer import (
        Proposal,
        Request,
    )
    from ai.training.discover_movements.mine import Order

VOTES = Path(__file__).with_name("roles.tsv")
READERS = ("c", "d")


def crosses(t: Proposal) -> bool:
    """Check whether the substituted Collection passes any other one."""
    return t.blank + 1 in moved(t.move.order)


def width(t: Proposal) -> int:
    """Read the number of tokens in the new Collection."""
    return len(t.move.pieces[t.blank])


def rank(t: Proposal) -> tuple[int, int, str, Proposal]:
    """Reuse the same priority as the original transfer."""
    return -t.total, -t.same_width, t.uid(), t


class Comparison(NamedTuple):
    """A pair with exactly one substituted Collection crossing a neighbor."""

    fixed: Request
    crossing: Request

    def label(self) -> str:
        """Name the two panels by whether they involve different utterances."""
        return "same" if self.fixed.row == self.crossing.row else "matched"

    def identity(self) -> str:
        """Keep the reader assignment separate from the displayed strings."""
        return self.fixed.proposal.uid() + self.crossing.proposal.uid()


def one_source(table: Tables, q: Request) -> Comparison | None:
    """Find two proposals for the very same utterance with the same movement."""
    groups: dict[Order, dict[bool, list[Proposal]]] = {}
    for p in table.alternatives(q.proposal.move.rows()[0]):
        if lexical(p.move):
            buckets = groups.setdefault(p.move.order, {True: [], False: []})
            buckets[crosses(p)].append(p)
    paired: list[tuple[Proposal, Proposal]] = []
    for g in groups.values():
        if not (g[True] and g[False]):
            continue
        a = min(g[False], key=rank)
        b = min(g[True], key=rank)
        if a.uid() != b.uid():
            paired.append((a, b))
    if not paired:
        return None
    x, y = min(paired, key=lambda pair: sorted((rank(pair[0]), rank(pair[1]))))
    return Comparison(q._replace(proposal=x), q._replace(proposal=y))


def similarity(u: Request, v: Request) -> tuple[int, int, int, bytes]:
    """Prioritize close lengths of both row and blank, then support and digest."""
    a, b = u.proposal, v.proposal
    return (
        abs(len(a.move.rows()[0]) - len(b.move.rows()[0])),
        abs(width(a) - width(b)),
        abs(a.total - b.total),
        v.key(),
    )


def matched(pool: Sequence[Request]) -> Iterator[Comparison]:
    """Take the same winner conditions on two different utterances."""
    choices: dict[Order, list[Request]] = defaultdict(list)
    for item in pool:
        if crosses(item.proposal):
            choices[item.proposal.move.order].append(item)
    count = 0
    for u in pool:
        a = u.proposal
        if crosses(a):
            continue
        available = choices[a.move.order]
        candidates = [
            v
            for v in available
            if v.proposal.total <= 2 * a.total
            and a.total <= 2 * v.proposal.total
            and similarity(u, v)[0] <= 1
        ]
        if candidates:
            v = min(candidates, key=lambda z, p=u: similarity(p, z))
            available.remove(v)
            yield Comparison(u, v)
            count += 1
            if count >= 24:
                return


def sample_new(table: Tables, known: set[str]) -> list[Comparison]:
    """Exclude every earlier reading and deduplicate normalized new sources."""
    earlier = set()
    sets = []
    for name in SOURCES:
        all_rows = proposals(table, name, "train", known)
        rows = [q for q in all_rows if q.proposal.move.rows()[0] not in earlier]
        chosen = sample(rows)
        earlier.update(q.proposal.move.rows()[0] for _, q in chosen)
        sets.append(rows)
    used = {words(" ".join(row)) for row in earlier}
    trials = []
    for group in sets:
        remaining = []
        for q in group:
            identity = words(" ".join(q.proposal.move.rows()[0]))
            if identity in used:
                continue
            used.add(identity)
            pair = one_source(table, q)
            if pair:
                trials.append(pair)
            else:
                remaining.append(q)
        trials.extend(matched(remaining))
    return trials


def panels(items: Sequence[Comparison]) -> dict[str, list[Proposal]]:
    """Use a separate blind reader for each side of a pair in each round."""
    data: dict[str, list[Proposal]] = defaultdict(list)
    for c in READERS:
        for t in items:
            k = key(c + t.identity())[0] % 2
            for j, q in enumerate(t):
                data[f"{c}{(k + j) % 2}"].append(q.proposal)
    for name, group in data.items():
        group.sort(key=lambda p, label=name: key(label + "/" + p.uid()))
    return dict(data)


def write(items: Sequence[Comparison]) -> None:
    """Present every assigned input and result together."""
    WORK.mkdir(exist_ok=True, parents=True)
    for name, g in panels(items).items():
        with (WORK / f"{name}.tsv").open("w", encoding="utf-8") as f:
            for p in g:
                print(p.uid(), p.text(), sep="\t", file=f)
        print(name, len(g))


def collect(items: Sequence[Comparison]) -> None:
    """Check completeness, IDs and the two independent labels."""
    replies: dict[str, dict[str, str]] = defaultdict(dict)
    for name, g in panels(items).items():
        remaining = {p.uid() for p in g}
        for line in (WORK / f"{name}.answers").read_text(encoding="utf-8").splitlines():
            uid, mark = line.split()
            remaining.remove(uid)
            if mark not in {"M", "D", "Q", "U", "B"} or name[0] in replies[uid]:
                raise ValueError("Invalid grade")
            replies[uid][name[0]] = mark
        if remaining:
            raise ValueError("Responses missing")
    with VOTES.open("w", encoding="utf-8") as f:
        for uid, ans in sorted(replies.items()):
            print(uid, ans["c"], ans["d"], sep="\t", file=f)


def totals(
    items: Iterable[Comparison], grades: dict[str, Rating], table: Pairs
) -> None:
    """Compare exact relationships and agreement on readability separately."""
    out: dict[str, Counter[str]] = defaultdict(Counter)
    for t in items:
        a, b = t.fixed.proposal, t.crossing.proposal
        x, y = grades[a.uid()], grades[b.uid()]
        print(
            t.label(),
            t.fixed.origin,
            t.fixed.row,
            t.crossing.row,
            a.move.order.show(),
            a.total,
            b.total,
            a.uid(),
            b.uid(),
            *x.votes,
            *y.votes,
            sep="\t",
        )
        scores = out[t.label()]
        scores["pairs"] += 1
        for title, r in (("fixed", x), ("crossing", y)):
            scores[title + "_read"] += r.usable()
            scores[title + "_M"] += r.votes == ("M", "M")
            scores[title + "_Q"] += r.votes == ("Q", "Q")
            scores[title] += r.relation()
        scores["win"] += x.relation() > y.relation()
        scores["loss"] += x.relation() < y.relation()
        if t.label() == "same":
            scores["by_support"] += (x if rank(a) < rank(b) else y).relation()
            left, right = table.score(a.move.rows()[1]), table.score(b.move.rows()[1])
            scores["by_positions"] += (
                x if (left, rank(b)) > (right, rank(a)) else y
            ).relation()
    print("comparisons", {k: dict(v) for k, v in out.items()})


def score(items: Sequence[Comparison]) -> None:
    """Verify the restored sample and the labels before counting any outcome."""
    grades = {}
    needed = {q.proposal.uid() for t in items for q in t}
    for line in VOTES.read_text(encoding="utf-8").splitlines():
        uid, x, y = line.split()
        needed.remove(uid)
        grades[uid] = Rating((x, y))
    if needed:
        raise ValueError("Missing votes")
    print("agree", sum(r.votes[0] == r.votes[1] for r in grades.values()), len(grades))
    table = Pairs(
        q.proposal.move.rows()[1] for t in items if t.label() == "same" for q in t
    )
    table.read()
    totals(items, grades, table)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("packets", "collect", "score"))
    args = parser.parse_args()
    records = sample_new(Tables.prepare(), known_rows())
    print("sample", Counter((p.fixed.origin, p.label()) for p in records))
    print(
        "orders",
        Counter((p.label(), p.fixed.proposal.move.order.show()) for p in records),
    )
    if args.action == "packets":
        write(records)
    elif args.action == "collect":
        collect(records)
    else:
        score(records)
