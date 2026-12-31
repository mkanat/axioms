"""Sample two later uses for masked judgments of an observed exchange."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.reuse.background import key
from ai.training.revisions.reuse.choices import trial, whole
from ai.training.revisions.reuse.exchange import changes, tokens
from ai.training.revisions.reuse.issue import folder, shards
from ai.training.revisions.reuse.reveal import joined
from ai.training.revisions.reuse.score import table

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.revisions.reuse.choices import Trial
    from ai.training.revisions.reuse.exchange import Words
    from ai.training.revisions.reuse.issue import Written
    from ai.training.revisions.reuse.reveal import Outcome
    from ai.training.revisions.reuse.score import Row

READERS = ("a", "b")
HOME = Path(__file__).parent


def excerpt(words: Words, i: int, x: Words) -> str:
    """Show up to twelve positions on either side of the exact occurrence."""
    stop = i + len(x)
    if words[i:stop] != x:
        raise ValueError("Incorrect location")
    return key((*words[max(0, i - 12) : i], "⟦", *x, "⟧", *words[stop : stop + 12]))


class Item(NamedTuple):
    """Keep answer and program fields outside the reader packets."""

    page: int
    old: str
    new: str
    x: Words
    y: Words
    first: str
    second: str
    truth: str
    program: int

    def rank(self, name: str) -> bytes:
        """Deterministic, separate orders for sampling, presentation and side."""
        return sha256(f"reuse/{name}/{self.page}".encode()).digest()


def prepare(record: Written, truth: Outcome) -> Iterator[Item]:
    """Take the first two same-outcome uses and the first mixed pair per page."""
    if not record.proposals:
        return
    article = record.article
    old = whole(article.following)
    new = whole(truth.body)
    seen: dict[tuple[Words, Words, int], Trial] = {}
    have: set[int] = set()
    for i, d in record.proposals.items():
        row = tokens(article.following[i])
        for a, p in zip(d.offers, d.independent, strict=True):
            use = trial((i, a, p), row, 2)
            answer = use.outcome(old, new)
            if answer < 0:
                continue
            for j in (0, 1):
                if j + answer in have:
                    continue
                first = seen.get((a.x, a.y, j))
                if first is None:
                    continue
                have.add(j + answer)
                passage = article.head.passage
                origin = next(c for c in changes(passage) if c.x == a.x and c.y == a.y)
                yield Item(
                    truth.page,
                    excerpt(passage.old, origin.i, a.x),
                    excerpt(passage.new, origin.j, a.y),
                    a.x,
                    a.y,
                    excerpt(tokens(article.following[first.row]), first.a.i, a.x),
                    excerpt(row, a.i, a.x),
                    f"{j}{answer}",
                    first.a.contrast.same - a.contrast.same,
                )
            seen.setdefault((a.x, a.y, answer), use)
            if len(have) == 3:
                return


def sample(run: str) -> list[Item]:
    """Select by page before considering program scores or reader judgments."""
    cases: list[Item] = []
    for record, truth in joined(folder(run, paired=False), shards(run), paired=False):
        cases.extend(prepare(record, truth))
    selected: list[Item] = []
    pages: set[int] = set()
    for desired, n in ((1, 64), (2, 16), (0, 16)):
        groups: Counter[tuple[Words, Words]] = Counter()
        for item in sorted(cases, key=lambda t: t.rank("sample")):
            if item.page in pages or item.truth.count("1") != desired:
                continue
            if groups[(item.x, item.y)] >= 2:
                continue
            selected.append(item)
            groups[(item.x, item.y)] += 1
            pages.add(item.page)
            if groups.total() >= n:
                break
    return selected


class Card(NamedTuple):
    """The label and visible text for one independently ordered packet."""

    name: str
    reversed_order: bool
    item: Item

    def text(self) -> str:
        """Show both earlier versions, followed by only the two older later uses."""
        x = self.item
        a, b = (x.second, x.first) if self.reversed_order else (x.first, x.second)
        return f"{self.name} before  {x.old}\n     after   {x.new}\n     one     {a}\n     two     {b}\n"


def cards(items: list[Item], reader: str) -> Iterator[Card]:
    """Counterbalance order without using either observed outcome."""
    for i, item in enumerate(sorted(items, key=lambda t: t.rank(reader))):
        reverse = bool(item.rank("side")[0] % 2) != (reader == "a")
        yield Card(f"{reader}{i + 1:03}", reverse, item)


def packet(items: list[Item], run: str) -> None:
    """Write no page IDs, target words in position or predictions to the panel."""
    for reader in READERS:
        path = folder(run, paired=False) / f"questions.{reader}.txt"
        path.write_text(
            "\n".join(c.text() for c in cards(items, reader)), encoding="utf-8"
        )
    print(Counter(t.truth.count("1") for t in items))


def ballots(items: list[Item], reader: str) -> dict[int, tuple[str, str]]:
    """Undo the independent side order and verify every judgment."""
    results: dict[int, tuple[str, str]] = {}
    bykey = {c.name: c for c in cards(items, reader)}
    path = HOME / f"votes.{reader}.txt"
    for s in path.read_text(encoding="utf-8").splitlines():
        label, category, a, b = s.split()
        if category not in {"F", "P", "C", "?"} or not {a, b} <= {"Y", "N", "?"}:
            raise ValueError("Invalid review code")
        card = bykey.pop(label)
        results[card.item.page] = (category, b + a if card.reversed_order else a + b)
    if bykey:
        raise ValueError("Missing review")
    return results


def _choice(assignments: str) -> int:
    grade = {"N": -1, "?": 0, "Y": 1}
    return grade[assignments[0]] - grade[assignments[1]]


def audit(items: list[Item]) -> Iterator[Row]:
    """Retain outcome classes, direct judgments, and the program's ordering."""
    first, second = (ballots(items, r) for r in READERS)
    counts: Counter[tuple[str, ...]] = Counter()
    for x in items:
        c, a = first[x.page]
        d, b = second[x.page]
        actual = x.truth
        # Normalize the mixed item orientation for aggregation only.
        if actual == "01":
            actual = "10"
            a = a[::-1]
            b = b[::-1]
        score = x.program if x.truth == "10" else -x.program
        decided = "?" if actual != "10" or score == 0 else "W" if score > 0 else "L"
        counts[(actual, c, d, a, b, decided)] += 1
    for group, n in sorted(counts.items()):
        yield *group, n


def reading(items: list[Item]) -> Iterator[Row]:
    """Count scores for independent and agreed decisions on the mixed items."""
    first, second = (ballots(items, r) for r in READERS)
    totals: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    for x in items:
        if x.truth not in {"01", "10"}:
            continue
        c, a = first[x.page]
        d, b = second[x.page]
        correct = 1 if x.truth == "10" else -1
        criteria = ["all"]
        if c == d:
            criteria.append("both_" + c)
        if a == b:
            criteria.append("agree_places")
        for group in criteria:
            for arm, pick in (
                ("A", _choice(a)),
                ("B", _choice(b)),
                ("program", x.program),
            ):
                result = correct * pick
                totals[(group, arm)][
                    "W" if result > 0 else "L" if result < 0 else "T"
                ] += 1
    for (group, arm), stats in sorted(totals.items()):
        yield group, arm, stats["W"], stats["T"], stats["L"]


def main() -> None:
    """Generate sealed questions or compare independent judgments."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prepare", "score"))
    parser.add_argument("--run", choices=("pilot", "test"), default="test")
    args = parser.parse_args()
    items = sample(args.run)
    if args.action == "prepare":
        packet(items, args.run)
    elif args.run == "test":
        out = folder(args.run, paired=False)
        table(
            out / "review.tsv", "truth A_kind B_kind A B program number", audit(items)
        )
        table(out / "review_pairs.tsv", "group reader win tie lose", reading(items))
    else:
        parser.error("Never join demonstration items to final judgments")


if __name__ == "__main__":
    main()
