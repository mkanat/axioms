"""Find independent boundaries for ambiguous long forms in Wikipedia paragraphs."""

from __future__ import annotations

import argparse
import hashlib
from bisect import bisect_right
from collections import Counter, defaultdict
from io import StringIO
from itertools import combinations
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import Articles
from ai.training.corpus.articles.overlap import OUT, read
from ai.training.corpus.encyclopedia import split as page_split
from ai.training.initials.collect import LIMIT, initial
from ai.training.initials.discover import WORK as INITIALS
from ai.training.initials.realign.paths import WORK, paths, portion
from ai.training.initials.scan import examples

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.initials.collect import Words

ROOT = WORK / "witnesses"
type Name = tuple[str, str]


class Question(NamedTuple):
    """Locate one observed short spelling with at least two possible starts."""

    row: int
    column: int
    page: str
    short: str
    names: tuple[str, ...]
    repeated: bool


class Witness(NamedTuple):
    """One complete parenthesis interval, indexed by its written order."""

    row: int
    column: int
    page: str
    kind: str
    lead: bool
    name: str
    part: int


type Marks = dict[Name, list[Witness]]
type Matches = dict[str, list[Witness]]


class Label(NamedTuple):
    """Use one source of evidence and one boundary throughout a comparison."""

    source: str
    channel: str
    name: str
    refs: list[Witness]


def starts(before: Words, short: str) -> tuple[int, ...]:
    """Enumerate subsets of positions, imposing only order and the final neighbor."""
    letters = [initial(w) for w in before[-LIMIT:]]
    if len(letters) < len(short) or letters[-1] != short[-1]:
        return ()
    widths = {
        len(letters) - choice[0]
        for choice in combinations(range(len(letters) - 1), len(short) - 1)
        if all(letters[i] == c for i, c in zip(choice, short[:-1], strict=True))
    }
    return tuple(sorted(widths))


def questions(split: str) -> Iterator[Question]:
    """Expose every ambiguous start without using the result of any reader."""
    articles = Articles(split)
    repeated = {row for row, _ in read(OUT / f"{split}.tsv")}
    for example in examples(split):
        short = example.answer()
        if not short:
            continue
        widths = starts(example.prior, short)
        if set(widths) != {len(p) for p in paths(example.prior, short)}:
            raise ValueError("Possible starts do not match the independent enumeration")
        if len(widths) > 1:
            page = articles.by_row(example.row)
            if page_split(page.page) != split:
                raise ValueError("Question assigned to wrong split")
            yield Question(
                example.row,
                example.column,
                page.page,
                short,
                tuple(" ".join(example.prior[-n:]) for n in widths),
                example.row in repeated,
            )


def sources(split: str, wanted: set[Name]) -> Marks:
    """Index the precomputed literal boundaries, independent of candidate widths."""
    articles = Articles(split)
    marks: Marks = defaultdict(list)
    with (ROOT / f"{split}.marked").open(encoding="utf-8") as stream:
        for line in stream:
            r, c, kind, short, name = line.rstrip("\n").split("\t")
            key = short, name.casefold()
            if key not in wanted:
                continue
            row, column = int(r), int(c)
            index = bisect_right(articles.rows, row) - 1
            page = str(articles.ids[index])
            if page_split(page) != split:
                raise ValueError("Witness assigned to wrong split")
            marks[key].append(
                Witness(
                    row,
                    column,
                    page,
                    kind,
                    row == articles.rows[index],
                    name,
                    portion(page),
                )
            )
    return marks


def forward(wanted: set[Name]) -> set[Name]:
    """Flag a literal suffix L ( S ) anywhere in training, ignoring the saved mask."""
    sizes: dict[str, set[int]] = defaultdict(set)
    for short, phrase in wanted:
        sizes[short].add(phrase.count(" ") + 1)
    repeated: set[Name] = set()
    with (INITIALS / "training.tsv").open(encoding="utf-8") as stream:
        for line in stream:
            _, _, prior, short, _, _ = line.rstrip("\n").split("\t")
            if short not in sizes:
                continue
            tokens = prior.casefold().split()
            for n in sizes[short]:
                key = short, " ".join(tokens[-n:])
                if n <= len(tokens) and key in wanted:
                    repeated.add(key)
    return repeated


def matches(q: Question, marks: Marks) -> dict[str, Matches]:
    """Preserve every supported width, including those with conflicting evidence."""
    groups: dict[str, Matches] = defaultdict(dict)
    for name in q.names:
        for w in marks.get((q.short, name.casefold()), []):
            if w.page == q.page:
                raise ValueError("Question page used as its own witness")
            groups["fold_" + w.kind].setdefault(name, []).append(w)
            if w.name != name:
                continue
            groups[w.kind].setdefault(name, []).append(w)
            if w.kind == "start":
                groups["article" if w.lead else "body"].setdefault(name, []).append(w)
            if w.part >= 2:
                groups["part23_" + w.kind].setdefault(name, []).append(w)
    return groups


def agreement(reverse: Matches, start: Matches) -> tuple[Witness, Witness] | None:
    """Require unique equal widths and distinct witness pages in both orders."""
    if len(reverse) != 1 or reverse.keys() != start.keys():
        return None
    name = next(iter(reverse))
    for a in reverse[name]:
        for b in start[name]:
            if a.page != b.page:
                return a, b
    return None


HEADER = (
    "row",
    "column",
    "channel",
    "width",
    "page",
    "short",
    "name",
    "first_pair",
    "overlap",
    "seen",
    "any_seen",
    "source",
    "ref_page",
    "ref_row",
    "ref_col",
    "second_page",
    "second_row",
    "second_col",
    "support_pages",
)


def record(
    q: Question,
    label: Label,
    forward_pairs: set[Name],
    first: set[Name],
) -> str:
    """Save the width and an auditable location for each distinct source."""
    source, channel, name, refs = label
    key = q.short, name.casefold()
    first_pair = key not in first
    first.add(key)
    second = ("", "", "")
    if channel == "agree":
        second = (refs[1].page, str(refs[1].row), str(refs[1].column))
    values = (
        q.row,
        q.column,
        channel,
        len(name.split()),
        q.page,
        q.short,
        name,
        int(first_pair),
        int(q.repeated),
        int(key in forward_pairs),
        int(any((q.short, n.casefold()) in forward_pairs for n in q.names)),
        source,
        refs[0].page,
        refs[0].row,
        refs[0].column,
        *second,
        len({w.page for w in refs}),
    )
    return "\t".join(map(str, values)) + "\n"


def save(path: Path, data: str) -> None:
    """Fail on a changed rerun without modifying previously published locations."""
    b = data.encode("utf-8")
    if path.exists():
        if path.read_bytes() != b:
            raise ValueError(f"Attempt to change frozen file {path}")
    else:
        with path.open("xb") as output:
            output.write(b)
    print(hashlib.sha256(b).hexdigest(), path)


def label(split: str) -> None:
    """Use training witnesses and, on the final split, a separate development source."""
    cases = list(questions(split))
    wanted = {(q.short, n.casefold()) for q in cases for n in q.names}
    forward_pairs = forward(wanted)
    output = StringIO()
    output.write("\t".join(HEADER) + "\n")
    summary = StringIO()
    summary.write(
        "source\tchannel\teligible\tconflict\tunique\tpairs\tclean\tunseen\tall_unseen\n"
    )
    print(len(cases), "ambiguous starts", len(wanted), "candidate pairs")
    for source in ("train", "dev") if split == "test" else ("train",):
        marks = sources(source, wanted)
        totals: dict[str, Counter[str]] = defaultdict(Counter)
        first: dict[str, set[Name]] = defaultdict(set)
        for q in cases:
            groups = matches(q, marks)
            pair = agreement(groups["reverse"], groups["start"])
            if pair:
                groups["agree"] = {pair[0].name: list(pair)}
            elif (
                len(groups["reverse"]) == len(groups["start"]) == 1
                and groups["reverse"].keys() != groups["start"].keys()
            ):
                totals["agree"]["conflict"] += 1
            for channel, names in sorted(groups.items()):
                if source == "dev" and channel not in {"start", "reverse", "agree"}:
                    continue
                if not names:
                    continue
                count = totals[channel]
                if len(names) > 1:
                    count["conflict"] += 1
                    continue
                name, refs = next(iter(names.items()))
                count["unique"] += 1
                count["clean"] += not q.repeated
                count["unseen"] += (q.short, name.casefold()) not in forward_pairs
                count["all_unseen"] += all(
                    (q.short, n.casefold()) not in forward_pairs for n in q.names
                )
                output.write(
                    record(
                        q,
                        Label(source, channel, name, refs),
                        forward_pairs,
                        first[channel],
                    )
                )
        for channel, counts in sorted(totals.items()):
            fields = (
                source,
                channel,
                len(cases),
                counts["conflict"],
                counts["unique"],
                len(first[channel]),
                counts["clean"],
                counts["unseen"],
                counts["all_unseen"],
            )
            summary.write("\t".join(map(str, fields)) + "\n")
    print(summary.getvalue(), end="")
    save(ROOT / f"{split}.labels.tsv", output.getvalue())
    save(ROOT / f"{split}.coverage.tsv", summary.getvalue())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    label(parser.parse_args().split)
