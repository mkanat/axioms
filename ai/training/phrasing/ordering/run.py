"""Predict one prefix at a time, recording the learned positions without answers."""

from __future__ import annotations

import argparse
import csv
from hashlib import sha256
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT
from ai.training.definitions.run import Corpus
from ai.training.phrasing.data import OUT as PARENT
from ai.training.phrasing.data import prompts
from ai.training.phrasing.evidence import Study
from ai.training.phrasing.ordering.positions import rotate, shift, witnesses
from ai.training.phrasing.ordering.rank import choices, observe
from ai.training.phrasing.ordering.search import focus, mentioned, punctuated, search
from ai.training.phrasing.run import choose
from ai.training.subjects.run import Text

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.phrasing.ordering.positions import Origin, Pair, Shift
    from ai.training.phrasing.ordering.rank import Observation, Rank
    from ai.training.phrasing.ordering.search import Candidate, Focus

HERE = Path(__file__).parent
OUT = PARENT / "ordering"
METHODS = (*choices([], (0, 0), old=False), "rotated")
META = (
    "prompt",
    "subject",
    "row",
    "cue",
    "pairs",
    "removed",
    "first",
    "second",
    "direct",
    "reverse",
    "rotated_first",
    "rotated_second",
    "count",
)


def panel(name: str) -> list[str]:
    """Read only the one-column visible prefixes."""
    if name == "dev":
        return prompts("test")[120:240]
    return (HERE / "prompts.tsv").read_text(encoding="utf-8").splitlines()


class Profile(NamedTuple):
    """Record the strongest change of origin on real and re-paired titles."""

    pairs: int
    removed: int
    actual: Shift
    rotated: Shift

    def fields(self, words: list[str]) -> list[str]:
        """Display the placements learned for this particular origin."""
        u, v, d, r = self.actual
        return [
            str(self.pairs),
            str(self.removed),
            words[u],
            words[v],
            str(d),
            str(r),
            words[self.rotated.first],
            words[self.rotated.second],
        ]


class Pool(NamedTuple):
    """Save the last unordered set for repeated queries on one article."""

    key: tuple[int, str, frozenset[int], Pair]
    rows: list[tuple[Candidate, list[Observation]]]
    nearby: set[str]


class Result(NamedTuple):
    """Save every proposal and the positions used for the first answer."""

    fields: list[str]
    ranks: dict[str, dict[str, Rank]]
    evidence: dict[str, tuple[int, Observation]]


def best(values: dict[str, Rank]) -> str:
    """Return all ties, using the first spelling in lexical order for scoring."""
    high = max(values.values(), default=())
    return "|".join(sorted(x for x, v in values.items() if v == high))


class Reader:
    """Read English Wikipedia training introductions only."""

    def __init__(self, folder: Path) -> None:
        """Reuse the earlier subject reader and indexes."""
        self.book = Corpus(folder)
        self.text = Text(folder / "train.txt", self.book)
        self.study = Study(self.book, self.text)
        self.extra = punctuated(folder / "train.titles")
        self.pairs: dict[Origin, list[Pair]] = {}
        self.learned: dict[tuple[Origin, int], Profile] = {}
        self.last: Pool | None = None

    def learn(self, source: Focus) -> Profile:
        """Exclude the selected subject article from either side during discovery."""
        at = source.at
        if at not in self.pairs:
            self.pairs[at] = sorted(set(witnesses(self.book, self.text.case, at)))
        pairs = self.pairs[at]
        eligible = [p for p in pairs if source.row not in p]
        removed = len(pairs) - len(eligible)
        key = (at, source.row if removed else -1)
        if key not in self.learned:
            t = self.book.table
            self.learned[key] = Profile(
                len(eligible), removed, shift(t, eligible), shift(t, rotate(eligible))
            )
        return self.learned[key]

    def pool(self, source: Focus, anchors: Pair) -> Pool:
        """Retrieve both directions once, independent of which slot is requested."""
        x, y = anchors
        key = source.row, source.title, source.cues, (min(x, y), max(x, y))
        if self.last is None or self.last.key != key:
            options = list(
                search(self.book, self.text.case, self.extra, source, anchors)
            )
            t = self.book.table
            nearby = mentioned(t, source.title, options)
            rows = [
                (c, list(observe(t, source, c, anchors, near=c.title in nearby)))
                for c in options
            ]
            self.last = Pool(key, rows, nearby)
        return self.last

    def answer(self, prompt: str) -> Result:
        """Use the prompt independently of any other prefix or answer."""
        request = self.study.question(prompt)
        base = choose(request).get("joint", [])
        scores: dict[str, dict[str, Rank]] = {m: {} for m in METHODS}
        evidence: dict[str, tuple[int, Observation]] = {}
        source = focus(self.book, request)
        if not source:
            return Result(
                [prompt, *([""] * (len(META) - 1)), "|".join(base)], scores, evidence
            )
        profile = self.learn(source)
        pool = self.pool(source, (profile.actual.first, profile.actual.second))
        old = {row.title for row in request.observations}
        words = self.book.table.words
        result = Result(
            [
                prompt,
                source.title,
                str(source.row),
                words[source.at.code],
                *profile.fields(words),
                str(len(pool.rows)),
                "|".join(base),
            ],
            scores,
            evidence,
        )
        self.compare(source, pool, profile, old, result)
        return result

    def compare(
        self, source: Focus, pool: Pool, profile: Profile, old: set[str], result: Result
    ) -> None:
        """Preserve the best witness for every candidate heading."""
        u, v, _, _ = profile.actual
        a, b, _, _ = profile.rotated
        for candidate, rows in pool.rows:
            label = candidate.title
            ranks = choices(rows, (u, v), old=label in old)
            shuffled = observe(
                self.book.table, source, candidate, (a, b), near=label in pool.nearby
            )
            ranks["rotated"] = max(
                (
                    row.rank()
                    for row in shuffled
                    if row.left.anchor == a and row.right.anchor == b
                ),
                default=(),
            )
            for method, rank in ranks.items():
                if rank > result.ranks[method].get(label, ()):
                    result.ranks[method][label] = rank
                    if method == "ordered":
                        observed = next(
                            x
                            for x in rows
                            if x.left.anchor == u
                            and x.right.anchor == v
                            and x.rank() == rank
                        )
                        result.evidence[label] = (candidate.row, observed)

    def details(self, result: Result) -> Iterator[list[str]]:
        """Retain each name's order and the Mass and positions justifying it."""
        for title in sorted(result.ranks["no_order"]):
            extra = [""] * 6
            if title in result.evidence:
                row, p = result.evidence[title]
                extra = [
                    str(row),
                    self.book.table.words[p.left.word],
                    str(p.left.position),
                    str(p.left.distance),
                    str(p.right.position),
                    str(p.right.distance),
                ]
            yield [
                title,
                *extra,
                *[
                    " ".join(map(str, vals.get(title, ())))
                    for vals in result.ranks.values()
                ],
            ]


def save(reader: Reader, starts: list[str], path: Path) -> None:
    """Digest both predictions and the unfiltered candidate records."""
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = path.with_suffix(".rows")
    with (
        path.open("w", encoding="utf-8", newline="") as summary,
        rows.open("w", encoding="utf-8", newline="") as body,
    ):
        out = csv.writer(summary, delimiter="\t", lineterminator="\n")
        data = csv.writer(body, delimiter="\t", lineterminator="\n")
        out.writerow(["i", *META, "joint", *METHODS])
        data.writerow(
            ["i", "name", "row", "word", "left", "offset", "right", "gap", *METHODS]
        )
        for i, prompt in enumerate(starts):
            result = reader.answer(prompt)
            out.writerow(
                [i, *result.fields, *(best(vals) for vals in result.ranks.values())]
            )
            for record in reader.details(result):
                data.writerow([i, *record])
            if (i + 1) % 20 == 0:
                print(path, i + 1, flush=True)
    for f in (path, rows):
        print(f, sha256(f.read_bytes()).hexdigest())


def main() -> None:
    """Freeze one set of continuations or inspect a single question."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--panel", choices=["dev", "test"], default="test")
    parser.add_argument(
        "--source", choices=["structured", "encyclopedia"], default="structured"
    )
    parser.add_argument("--ask", nargs="+")
    args = parser.parse_args()
    reader = Reader(ROOT / args.source)
    if args.ask:
        for prompt in args.ask:
            result = reader.answer(prompt)
            print(*result.fields)
            print({m: best(vals) for m, vals in result.ranks.items()})
    else:
        save(reader, panel(args.panel), OUT / f"{args.source}-{args.panel}.tsv")


if __name__ == "__main__":
    main()
