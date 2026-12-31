"""Reconsider a proposed change using the actual aligned training placements."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.mobility.admit import placements, write_lines, written
from ai.training.simple.mobility.answers import articles
from ai.training.simple.mobility.concentration import (
    matched,
    observations,
    subsets,
    tally,
)
from ai.training.simple.mobility.corroborate import spelling
from ai.training.simple.mobility.direct import common, flanks
from ai.training.simple.mobility.positions import FILES, addresses, entries
from ai.training.simple.mobility.touching import admissions, majority
from ai.training.simple.mobility.train import HOME, OUT, freeze, token_rows

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.simple.mobility.admit import Edit
    from ai.training.simple.mobility.answers import Article
    from ai.training.simple.mobility.concentration import Offer
    from ai.training.simple.mobility.direct import Flanks
    from ai.training.simple.mobility.positions import Entry
    from ai.training.simple.mobility.train import Row

NAMES = (
    "joint",
    "seen",
    "twice",
    "local",
    "local-first",
    "local-reciprocal",
    "observed",
)


class Witness(NamedTuple):
    """An actual use, seen by publication, with a flag for two literal edges."""

    context: Flanks
    direct: bool


def history(
    dictionary: list[Entry], folder: Path = OUT, source: Path = HOME / "train.en.txt"
) -> dict[int, list[Witness]]:
    """Read only publication positions and their original ordinary contexts."""
    ids = {spelling(e): k for k, e in enumerate(dictionary)}
    uses: defaultdict[int, list[tuple[int, int, int]]] = defaultdict(list)
    with (folder / "witnesses.tsv").open(encoding="utf-8") as f:
        for raw in f:
            x, y, page, i, _, n = raw.rstrip("\n").split("\t")
            k = ids[(x, y)]
            if int(n) <= dictionary[k].round:
                uses[int(page)].append((k, int(i), int(n)))
    seen: defaultdict[int, list[Witness]] = defaultdict(list)
    for j, row in enumerate(token_rows(source)):
        for k, i, n in uses.get(j, ()):
            e = dictionary[k]
            if row[i : i + len(e.x)] != e.x:
                raise ValueError("Wrong discovery spelling")
            seen[k].append(Witness(flanks(row, i, e), n == 1))
    if any(len(seen[k]) != e.support for k, e in enumerate(dictionary)):
        raise ValueError("Lost a discovery observation")
    return dict(seen)


def count(context: Flanks, p: Edit, seen: list[Witness]) -> tuple[int, int]:
    """Use only the actual positions attaining the best two-sided alignment."""
    matched = direct = 0
    for w in seen:
        a = common(context[0], w.context[0])
        b = common(context[1], w.context[1])
        depth = 10 * min(a, b) + a + b
        if depth > p.depth:
            raise ValueError("Missed a closer position")
        if depth == p.depth:
            matched += 1
            direct += w.direct
    if matched > p.y:
        raise ValueError("More aligned uses than the total number of Y-only uses")
    return direct, matched


def conditions(
    p: Edit, e: Entry, n: int, m: int, reciprocal: set[Entry]
) -> Iterator[tuple[str, Edit]]:
    """Return all stricter conditions for the same original choice."""
    yield "joint", p
    if n >= 1:
        yield "seen", p._replace(y=n)
    if n >= 2:
        yield "twice", p._replace(y=n)
    direct = p._replace(y=n)
    if majority(direct):
        yield "local", direct
        if e.round == 1:
            yield "local-first", direct
        if e in reciprocal:
            yield "local-reciprocal", direct
    observed = p._replace(y=m)
    if majority(observed):
        yield "observed", observed


class Editor:
    """Use different reads of the training evidence with identical placement choices."""

    def __init__(
        self,
        dictionary: list[Entry],
        reciprocal: set[Entry],
        data: dict[int, list[Witness]],
    ) -> None:
        """Retain the publication history for every eligible exchange."""
        self.dictionary = dictionary
        self.reciprocal = reciprocal
        self.seen = data
        self.accepted: Counter[str] = Counter()
        self.available: list[Edit] = []

    def select(self, row: Row, proposals: list[Edit]) -> Iterator[tuple[str, Edit]]:
        """Choose at most one change for each procedure on one ordinary article."""
        choices: dict[str, Edit] = {}
        for p in proposals:
            if majority(p):
                e = self.dictionary[p.k]
                n, m = count(flanks(row, p.i, e), p, self.seen[p.k])
                for name, item in conditions(p, e, n, m, self.reciprocal):
                    self.accepted[name] += 1
                    if name == "local":
                        self.available.append(item)
                    current = choices.get(name)
                    if current is None or current.rank(self.dictionary) < item.rank(
                        self.dictionary
                    ):
                        choices[name] = item
        yield from sorted(choices.items())

    def publish(
        self, source: Path, active: dict[int, list[Edit]], text: Path
    ) -> Iterator[tuple[str, Edit]]:
        """Write each changed introduction, and keep all editor decisions."""
        with text.open("w", encoding="utf-8") as f:
            for page, row in enumerate(token_rows(source)):
                for name, item in self.select(row, active.get(page, [])):
                    if name == "local":
                        print(
                            page,
                            " ".join(written(row, [item], self.dictionary)),
                            sep="\t",
                            file=f,
                        )
                    yield name, item

    def share(self, path: Path) -> None:
        """Offer the same eight fields to the continuation study before the last choice."""
        with path.open("w", encoding="utf-8") as f:
            for p in sorted(self.available):
                x, y = spelling(self.dictionary[p.k])
                print(p.row, p.i, x, y, p.depth, p.y, p.x, p.total, sep="\t", file=f)


def issue(split: str, *, different: bool) -> None:
    """Seal the proposed changes and verify the original unchanged decisions."""
    source, ledger = addresses(split, different=different)
    folder = ledger.with_suffix(".local")
    folder.mkdir(exist_ok=True)
    dictionary = entries(OUT / "exchanges.tsv")
    writer = Editor(
        dictionary,
        set(entries(OUT / "strong" / "final-strict.tsv")),
        history(dictionary),
    )
    active = admissions(ledger.with_suffix(".majority.tsv"), dictionary)
    original = {
        p.row: p.k
        for name, p in placements(ledger.with_suffix(".actions") / "one.tsv")
        if name == "joint"
    }
    with TemporaryDirectory(dir=folder) as tmp:
        path = Path(tmp) / "changes.tsv"
        text = Path(tmp) / "paragraphs.tsv"
        write_lines(writer.publish(source, active, text), path)
        if original != {
            p.row: p.k for label, p in placements(path) if label == "joint"
        }:
            raise ValueError("Changed the original publication order")
        counts = Path(tmp) / "counts.tsv"
        with counts.open("w", encoding="utf-8") as out:
            for name in NAMES:
                print(name, writer.accepted[name], sep="\t", file=out)
        common = Path(tmp) / "shared.tsv"
        writer.share(common)
        files = [p.replace(folder / p.name) for p in (path, counts, text)]
        files.append(common.replace(ledger.with_suffix(".local.tsv")))
        freeze(folder, files)
    print(folder, writer.accepted, flush=True)


def report(
    folder: Path, groups: dict[str, list[Offer]], dictionary: list[Entry]
) -> None:
    """Measure different scopes without changing the membership at any page."""
    header = (
        "n",
        "links",
        "frames",
        "y",
        "x",
        "both",
        "neither",
        "blank",
        "near_y",
        "near_x",
        "wide_y",
        "wide_x",
    )
    with (folder / "scores.tsv").open("w", encoding="utf-8") as f:
        print("method", "group", *header, sep="\t", file=f)
        for name in NAMES:
            options = groups[name]
            for scope, group in subsets(options):
                print(name, scope, *tally(group), sep="\t", file=f)
            print(
                name,
                "new-edges",
                *tally([p for p in options if p.edit.depth < 12]),
                sep="\t",
                file=f,
            )
            print(
                name,
                "later",
                *tally([p for p in options if p.pair.round > 1]),
                sep="\t",
                file=f,
            )
    with (folder / "coverage.tsv").open("w", encoding="utf-8") as f:
        print("against", "scope", "method", *header, sep="\t", file=f)
        for name in NAMES:
            if name == "local":
                continue
            for label, a, b in matched(groups["local"], groups[name], dictionary):
                print(name, label, "local", *tally(a), sep="\t", file=f)
                print(name, label, name, *tally(b), sep="\t", file=f)


def score(split: str, *, different: bool) -> None:
    """Compare both direct editing and agreement over the whole target."""
    source, ledger = addresses(split, different=different)
    folder = ledger.with_suffix(".local")
    if not (folder / "written.sha256").exists():
        raise ValueError("Publish edits before scoring")
    rows = articles(split, different=different)
    dictionary = entries(OUT / "exchanges.tsv")
    with source.open(encoding="utf-8") as f:
        raw = [tuple(x.rstrip("\n").split(" ")) for x in f]
    groups: defaultdict[str, list[Offer]] = defaultdict(list)
    for label, p in placements(folder / "changes.tsv"):
        groups[label].append(observations(rows[p.row], raw[p.row], p, dictionary))
    verify_articles(folder / "paragraphs.tsv", groups["local"], rows, dictionary)
    with (folder / "complete.tsv").open("w", encoding="utf-8") as out:
        print(
            "method",
            "articles",
            "changed_matches",
            "original_matches",
            sep="\t",
            file=out,
        )
        for name in NAMES:
            observed = groups[name]
            print(
                name,
                len(observed),
                sum(v.outcome.y_full for v in observed),
                sum(v.outcome.x_full for v in observed),
                sep="\t",
                file=out,
            )
    report(folder, groups, dictionary)


def verify_articles(
    path: Path, edits: list[Offer], rows: list[Article], dictionary: list[Entry]
) -> None:
    """Confirm whole-paragraph predictions before reporting their scores."""
    with path.open(encoding="utf-8") as f:
        for line, v in zip(f, edits, strict=True):
            page, text = line.rstrip("\n").split("\t")
            i = int(page)
            if v.edit.row != i or text != " ".join(
                written(rows[i].ordinary, [v.edit], dictionary)
            ):
                raise ValueError("Changed placement after issuance")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("issue", "score"))
    parser.add_argument("split", choices=FILES)
    parser.add_argument("--different", action="store_true")
    args = parser.parse_args()
    if args.action == "issue":
        issue(args.split, different=args.different)
    else:
        score(args.split, different=args.different)
