"""Score complete names after the opening-only predictions have been saved."""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from itertools import starmap
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.encyclopedia import tokenize
from ai.training.paragraph_facts.learn import DEV, OUT, Association, roster
from ai.training.paragraph_facts.run import FORMS, PANELS, Answer, Request, results_path
from ai.training.paragraph_facts.write import Draw, Link, Name, Offer, Spellings

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

ANSWERS = "2e46efff099bde5c623da2601d8e30fe710d499c1acce9abbd4f22efebd991cc"
type Pair = tuple[str, str]


class Key(NamedTuple):
    """Keep the whole primary label distinct from place or spelling alternatives."""

    city: Pair
    when: Pair
    raw: Pair
    now: Pair


def key(row: list[str]) -> Key:
    """Tokenize the independent spellings using the convention of the articles."""

    def items(i: int) -> Pair:
        return tokenize(row[i]).casefold(), tokenize(row[i + 1]).casefold()

    return Key(items(3), items(1), items(5), items(7))


def references(panel: str) -> dict[str, Key]:
    """Consult the checksummed, independent records only on the scoring pass."""
    if panel == "dev":
        records = {}
        for line in DEV.read_text(encoding="utf-8").splitlines():
            group, person, a, b, *_ = line.split("\t")
            if group == "places":
                places = tokenize(a).casefold(), tokenize(b).casefold()
                records[person] = Key(places, ("", ""), places, places)
        return records
    data = (OUT / "reference" / "answers.tsv").read_bytes()
    if hashlib.sha256(data).hexdigest() != ANSWERS:
        raise ValueError("Unexpected reference file")
    rows = [line.split("\t") for line in data.decode().splitlines()]
    if len(rows) != 556 or any(len(r) != 11 for r in rows):
        raise ValueError("Missing facts")
    return {s[0]: key(s) for s in rows}


class Item(NamedTuple):
    """One isolated question, output and held-out key."""

    code: str
    page: str
    side: int
    request: Request
    answer: Answer
    key: Key

    def word(self, method: str) -> str:
        """Use only the first generated answer."""
        offer = self.answer.choices.get(method)
        return offer.name.name.casefold() if offer else ""

    def correct(self, method: str = "both") -> bool:
        """Count a missing answer as an error."""
        return self.word(method) == self.key.city[self.side]

    def year(self, method: str = "chosen") -> str:
        """Select the specified date evidence."""
        dates = self.answer.spells
        if not dates:
            return ""
        return {
            "opening": dates.opening,
            "label": dates.label,
            "chosen": dates.chosen(),
            "crossed": dates.crossed(),
        }[method].value

    def changed(self, method: str) -> int:
        """Compare the default against another method on this opening."""
        return int(self.correct()) - int(self.correct(method))


def recover(line: str) -> tuple[str, str, Request, Answer]:
    """Reconstruct the proposal and its witnesses without rerunning generation."""
    k, p, _, q, (role, dates, items) = json.loads(line)
    link = Link(Association(*role[0]), *role[1:]) if role else None
    spells = Spellings(*starmap(Draw, dates)) if dates else None
    answers = {m: Offer(Name(*v[0]), *v[1:]) if v else None for m, v in items.items()}
    return k, p, Request(*q), Answer(link, spells, answers)


def cases(panel: str, stride: int) -> Iterator[Item]:
    """Check one prediction for each title and wording in exactly the panel order."""
    people = roster(panel)
    expected = references(panel)
    if expected.keys() != people.keys():
        raise ValueError("Questions and records disagree")
    with results_path(panel, stride).open(encoding="utf-8") as stream:
        for tag, title in people.items():
            for index, form in enumerate(FORMS):
                k, page, request, answer = recover(next(stream))
                if k != tag or request != Request(title, form.format(title)):
                    raise ValueError("Changed question")
                if bool(page) != bool(answer.choices):
                    raise ValueError("Expected one set of choices per matched title")
                yield Item(k, page, index % 2, request, answer, expected[k])
        if stream.read():
            raise ValueError("Unexpected extra predictions")


def by_title(results: Sequence[Item]) -> Iterator[tuple[Item, Item, Item, Item]]:
    """Group the two requests under each wording."""
    for i in range(0, len(results), 4):
        a, b, c, d = results[i : i + 4]
        if len({x.code for x in (a, b, c, d)}) != 1:
            raise ValueError("Split group")
        yield a, b, c, d


def overview(results: Sequence[Item], m: str) -> tuple[int, ...]:
    """Distinguish correct paired switches from repeated or reversed answers."""
    totals: Counter[str] = Counter()
    for a, b, c, d in by_title(results):
        totals["pair"] += a.correct(m) and b.correct(m)
        totals["pair_gain"] += (
            a.correct() and b.correct() and not (a.correct(m) and b.correct(m))
        )
        totals["pair_loss"] += (
            a.correct(m) and b.correct(m) and not (a.correct() and b.correct())
        )
        totals["repeated"] += bool(a.word(m)) and a.word(m) == b.word(m)
        totals["all"] += all(x.correct(m) for x in (a, b, c, d))
        totals["second"] += c.correct(m) + d.correct(m)
        for x in a, b:
            totals["given"] += bool(x.word(m))
            totals["first"] += x.correct(m)
            totals["other"] += x.word(m) == x.key.city[1 - x.side]
            totals["gains"] += x.changed(m) > 0
            totals["losses"] += x.changed(m) < 0
            totals["changed"] += x.word(m) != x.word("both")
    return tuple(
        totals[k]
        for k in [
            "given",
            "first",
            "pair",
            "second",
            "all",
            "repeated",
            "other",
            "changed",
            "gains",
            "losses",
            "pair_gain",
            "pair_loss",
        ]
    )


def dates_and_places(questions: list[tuple[Item, Item]]) -> None:
    """Account for years, place aliases and end-to-end recovery."""
    for method in ("opening", "label", "chosen", "crossed"):
        by_side = Counter[int]()
        totals: Counter[str] = Counter()
        for pair in questions:
            both = True
            for x in pair:
                y = x.year(method)
                ok = y == x.key.when[x.side]
                both = both and ok
                totals["given"] += bool(y)
                totals["dates"] += ok
                totals["opposite"] += y == x.key.when[1 - x.side]
                by_side[x.side] += ok
            totals["pairs"] += both
            totals["dates_and_places"] += both and all(x.correct() for x in pair)
        print(method, dict(totals), dict(by_side))
    for view in ("city", "raw", "aliases"):
        points: Counter[str] = Counter()
        for pair in questions:
            both = True
            for x in pair:
                side = x.side
                values = {
                    "city": {x.key.city[side]},
                    "raw": {x.key.raw[side]},
                    "aliases": {x.key.city[side], x.key.now[side]},
                }
                good = x.word("both") in values[view]
                both = both and good
                points[str(side)] += good
            points["pairs"] += both
        print(view, dict(points))


def report(panel: str, stride: int) -> None:
    """Summarize whole-name recovery and paired changes at fixed coverage."""
    results = list(cases(panel, stride))
    methods = sorted({m for x in results for m in x.answer.choices})
    pairs = [(a, b) for a, b, _, _ in by_title(results)]
    print(panel, len(pairs), "matched", sum(bool(a.page) for a, _ in pairs))
    print(
        "method given direct pair second_form all_four repeated crossed changed gains losses pair_gain pair_loss"
    )
    for method in methods:
        print(method, *overview(results, method))
    if panel != "dev":
        dates_and_places(pairs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stride", type=int, default=1)
    parser.add_argument("--panel", choices=PANELS, required=True)
    args = parser.parse_args()
    report(args.panel, args.stride)
