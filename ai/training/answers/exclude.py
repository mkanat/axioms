"""Audit article titles and larger intervals around the seven literal city misses."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.answers.discover import OUT, discover, observations, recognize
from ai.training.answers.report import answer, correct, read, references
from ai.training.answers.roles import occurrences
from ai.training.answers.run import Writer
from ai.training.answers.study import path
from ai.training.completion.index import ROOT, Index

if TYPE_CHECKING:
    from collections.abc import Iterable

    from ai.training.answers.discover import Words
    from ai.training.answers.links import Links

type Titles = dict[Words, list[tuple[int, str]]]


def matching(lines: Iterable[str], names: list[Words]) -> Titles:
    """Use article metadata only for a subsequent exclusion diagnostic."""
    starts: dict[str, list[Words]] = defaultdict(list)
    for name in names:
        starts[name[0]].append(name)
    found: Titles = defaultdict(list)
    for r, line in enumerate(lines):
        title = tuple(line.casefold().split())
        located = set()
        for i, w in enumerate(title):
            if w in starts:
                located.update(k for k in starts[w] if title[i : i + len(k)] == k)
        for k in located:
            found[k].append((r, line.rstrip()))
    return found


def extension(links: Links, echo: Words, result: str) -> None:
    """Count larger adjacent intervals ending in the chosen Mass or Collection."""
    index = links.index
    x, y = tuple(index.encode(echo)), tuple(index.encode(result.split()))
    votes: dict[int, set[Words]] = defaultdict(set)
    for p in occurrences(index, x):
        left, right = links.window(p, len(x))
        for a, b in ((left, p), (p + len(x), right)):
            for start in range(a, b - len(y) + 1):
                if tuple(index.text[start : start + len(y)]) != y:
                    continue
                r = index.row(p)
                for size in range(min(start - a, 2) + 1):
                    votes[r].add(
                        tuple(index.words[w] for w in index.text[start - size : start])
                    )
    counts = Counter(word for group in votes.values() for word in group)
    top = sorted(counts, key=lambda k: (-counts[k], k))
    print(
        " ".join(echo),
        result,
        len(votes),
        *[[(k, counts[k]) for k in top if len(k) == n][:2] for n in (1, 2)],
    )


def main() -> None:
    """Remove every article whose title contains any of the 100 complete names."""
    saved = read(path("places"), "places")
    rows = list(observations())
    frames = discover(rows)
    frame, _ = recognize(frames, saved[0]["prompt"])
    text = Index(ROOT / "structured" / "index")
    writer = Writer(Index(ROOT / "tatoeba" / "index"), text, rows, frame)
    names = [tuple(row["echo"].casefold().split()) for row in saved]
    with (ROOT / "structured" / "train.titles").open(encoding="utf-8") as source:
        titles = matching(source, names)
    blocked = {r for group in titles.values() for r, _ in group}
    for ref, row, city in zip(references(), saved, names, strict=True):
        if not correct(ref, answer(row, "combined")):
            extension(writer.links, city, row["choices"]["combined"]["text"])
    writer.links.skip = {
        p
        for k in names
        for p in occurrences(text, tuple(text.encode(k)))
        if text.row(p) in blocked
    }
    results: Counter[tuple[bool, bool]] = Counter()
    with (OUT / "exclude.tsv").open("w", encoding="utf-8") as output:
        for ref, row, city in zip(references(), saved, names, strict=True):
            _, echo = recognize(frames, row["prompt"])
            request = writer.ask(row["prompt"], echo)
            if request.witnesses.origin != echo:
                raise ValueError("Unexpected shortened city")
            reply = (
                writer.render(echo, request.chosen["combined"].word)
                if "combined" in request.chosen
                else ""
            )
            results[(correct(ref, answer(row, "combined")), correct(ref, reply))] += 1
            exact = sum(
                tuple(title.casefold().split()) == city for _, title in titles[city]
            )
            print(
                ref.city,
                len(titles[city]),
                exact,
                request.witnesses.rows,
                reply,
                sep="\t",
                file=output,
            )
    print(
        len(blocked),
        "excluded articles",
        len(writer.links.skip),
        "removed mentions",
        dict(results),
    )


if __name__ == "__main__":
    main()
