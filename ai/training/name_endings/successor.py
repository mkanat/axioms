"""Compare inferred name boundaries when continuing the ordinary prose."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import Index
from ai.training.name_endings.forms import OUT, SOURCE, read
from ai.training.name_endings.gaps import load
from ai.training.name_endings.prompts import MAX_SIZE
from ai.training.name_endings.run import (
    WIDTH,
    Table,
    Voting,
    branch,
    cues,
    matches,
    observations,
)

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from ai.training.name_endings.gaps import Span

RULES = ("raw", "spelling", "edge", "separate")


def trails(index: Index, table: Table) -> list[Span]:
    """Keep a literal extension through six positions or the first End."""
    return [
        tuple(
            index.text[
                row.at + 1 : min(row.at + 1 + MAX_SIZE, index.starts[row.row + 1])
            ]
        )
        for row in table.rows
    ]


def construct(table: Table, words: list[Span], strengths: list[int]) -> dict[str, Span]:
    """Use the same relative matches to select both names and later tokens."""
    vote = Voting(table.counts, Counter())
    for row, score in zip(table.rows, strengths, strict=True):
        vote.add(row.gap, score)
    name = vote.choice(table.modal)
    literal = list(zip(words, strengths, strict=True))
    initial = branch(literal, binary=False)
    joint = []
    matching = []
    width = len(name)
    for row, (span, level) in zip(table.rows, literal, strict=True):
        if span[:width] == name:
            matching.append((span[width:], level))
        if row.gap == name:
            joint.append((span[width:], level))
    # Treat the name plus its successor as one Collection from the outset.
    offers: Counter[Span] = Counter()
    whole = Voting(offers, Counter())
    for row, (span, level) in zip(table.rows, literal, strict=True):
        entry = span[: len(row.gap) + 1]
        offers[entry] += 1
        whole.add(entry, level)
    grouped = whole.choice(offers.most_common(1)[0][0]) if offers else ()
    rest = [(s[len(grouped) :], n) for s, n in literal if s[: len(grouped)] == grouped]
    return {
        "raw": initial,
        "spelling": name + branch(matching, binary=False),
        "edge": name + branch(joint, binary=False),
        "separate": grouped + branch(rest, binary=False),
    }


def write(index: Index, forms: Sequence[int], split: str, limit: int) -> None:
    """Generate literal continuations using the unlabelled question file."""
    grouped: dict[int, list[tuple[int, list[int]]]] = defaultdict(list)
    with (OUT / f"{split}.txt").open(encoding="utf-8") as prompts:
        for i, prefix in enumerate(prompts):
            ids = index.encode(prefix.split())
            grouped[ids[-1]].append((i, ids[:-1]))
    result = [""] * sum(map(len, grouped.values()))
    gaps = load(index, OUT, 16)
    for n, (head, queries) in enumerate(grouped.items(), 1):
        selected = observations(index, forms, head, gaps, limit)
        table = Table(selected)
        following = trails(index, table)
        for i, history in queries:
            expected = tuple(history[-WIDTH:][::-1])
            prior = cues(index, history)
            scores = [
                matches(expected, r.left)[1] + len(prior.intersection(r.earlier))
                for r in selected
            ]
            proposals = construct(table, following, scores)
            result[i] = "\t".join(" ".join(map(str, proposals[k])) for k in RULES)
        if n % 2000 == 0:
            print(n, len(grouped), flush=True)
    (OUT / f"{split}-{limit}.end").write_text(
        "\n".join(result) + "\n", encoding="utf-8"
    )


class Reference(NamedTuple):
    """A verified scoring position and the Mass immediately beyond the name."""

    title: list[str]
    group: str
    following: Span
    kind: str
    sixth_word: bool


def references(index: Index, split: str) -> Iterator[Reference]:
    """Keep a single article in memory and check every stored spelling."""
    with (
        (OUT / f"{split}.keys").open(encoding="utf-8") as labels,
        (SOURCE / f"{split}.ids").open(encoding="utf-8") as ids,
        (SOURCE / f"{split}.txt").open(encoding="utf-8") as lines,
    ):
        page = ""
        body: list[str] = []
        articles = zip(ids, lines, strict=True)
        for label in labels:
            uid, pos, kind, title, _ = label.rstrip().split("\t")
            if uid != page:
                for raw_id, text in articles:
                    page = raw_id.strip()
                    if page == uid:
                        body = text.split()
                        break
                if page != uid:
                    raise ValueError("No article for prefix")
            start = int(pos)
            name = title.split()
            past = start + len(name)
            if body[start:past] != name:
                raise ValueError("Reference was not at that position")
            target = (*index.encode(body[start + 1 :]), 0)
            if past >= len(body):
                successor = "end"
            elif body[past].isalpha():
                successor = "word"
            elif any(c.isalnum() for c in body[past]):
                successor = "other"
            else:
                successor = "punctuation"
            sixth = start + MAX_SIZE
            yield Reference(
                name,
                kind,
                target,
                successor,
                sixth < len(body) and body[sixth].isalpha(),
            )


def score(
    index: Index,
    split: str,
    limit: int,
    *,
    modes: tuple[str, ...] = RULES,
    extension: str = "end",
) -> None:
    """Measure first positions and the sequence through the first extra token."""
    path = OUT / f"{split}-{limit}.{extension}"
    print("Predictions", sha256(path.read_bytes()).hexdigest())
    scores: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    with path.open(encoding="utf-8") as estimates:
        for key, line in zip(references(index, split), estimates, strict=True):
            width = len(key.title)
            values = dict(
                zip(
                    modes,
                    (tuple(map(int, s.split())) for s in line.rstrip("\n").split("\t")),
                    strict=True,
                )
            )
            labels_by_width = {
                "one": 1,
                "two": 2,
                "three": 3,
                "four": 4,
                "five": 5,
                "six": 6,
                "name": width - 1,
                "through": width,
                f"through_{key.kind}": width,
            }
            sections = (
                ["letters"]
                if key.group == "letters"
                else ["long" if width > 1 else "short", str(width)]
            )
            for label_type, size in labels_by_width.items():
                if len(key.following) < size or size == 0:
                    continue
                good = {k: v[:size] == key.following[:size] for k, v in values.items()}
                for section in sections:
                    outcome = scores[(section, label_type)]
                    outcome["n"] += 1
                    for method, hit in good.items():
                        outcome[method] += hit
                    outcome["added"] += good[modes[2]] and not good["raw"]
                    outcome["lost"] += good["raw"] and not good[modes[2]]
                    outcome["different"] += (
                        values["raw"][:size] != values[modes[2]][:size]
                    )
    print("group length n", *modes, "added lost different")
    for label, totals in sorted(scores.items()):
        print(*label, *(totals[k] for k in ("n", *modes, "added", "lost", "different")))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--limit", type=int, default=2048)
    parser.add_argument("--score", action="store_true")
    args = parser.parse_args()
    book = Index(SOURCE / "index")
    if args.score:
        score(book, args.split, args.limit)
    else:
        with read(OUT / "forms") as mask:
            write(book, memoryview(mask), args.split, args.limit)
