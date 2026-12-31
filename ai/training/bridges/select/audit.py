"""Recheck the fresh displays against actual paragraphs and raw A/B tokens."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ai.training.bridges.frames import OUT, TATOEBA
from ai.training.bridges.select.fresh import panels, sources
from ai.training.bridges.select.readers import BLIND, packet, ratings, review
from ai.training.bridges.sets import read
from ai.training.bridges.tables import PG
from ai.training.completion.index import Index
from ai.training.corpus.overlap import excluded

if TYPE_CHECKING:
    from ai.training.bridges.readings import Display


def verify_sources() -> set[tuple[str, str]]:
    """Locate complete held-out sentences and return every possible adjacency."""
    rows = sources()
    groups = read()
    ids = (PG / "test.ids").read_text(encoding="utf-8").splitlines()
    lines = (PG / "test.txt").read_text(encoding="utf-8").casefold().splitlines()
    blocked = excluded("test")
    questions = set()
    seen = set()
    for r, s in rows.items():
        if s.book != ids[s.row] or s.book in blocked or s.text in seen:
            raise ValueError("Unexpected book or duplicate passage")
        seen.add(s.text)
        words = lines[s.row].split()
        end = s.start
        while words[end] not in {".", "!", "?"}:
            end += 1
        if s.start and words[s.start - 1] not in {".", "!", "?"}:
            raise ValueError("Wrong starting position")
        if " ".join(words[s.start : end + 1]) != s.text:
            raise ValueError("Wrong test words")
        group = groups[s.group].words
        if r.displayed() and s.origin == r.donor:
            raise ValueError("Direction was not reversed")
        if words[s.start + s.cut] != group[s.origin] or s.origin not in {r.i, r.j}:
            raise ValueError("Wrong new donor")
        follower = words[s.start + s.cut + 1]
        if not follower.isalpha() or follower in group:
            raise ValueError("Wrong follower")
        questions.update((x, follower) for x in group)
    if len(questions) != 4 * len(rows):
        print("repeated questions", 4 * len(rows) - len(questions))
    return questions


def scan(index: Index, stop: int, questions: set[tuple[str, str]]) -> None:
    """Scan actual word IDs without using the precomputed neighbor tables."""
    pairs = {tuple(index.encode(row)) for row in questions}
    targets = {x for x, _ in pairs}
    text = index.text[:stop]
    if text[-1] != 0:
        raise ValueError("End of corpus is inside a row")
    for p, x in enumerate(text):
        if x in targets and (x, text[p + 1]) in pairs:
            raise ValueError("Position occurred during training")


def packets(items: list[Display], phase: str) -> None:
    """Check the one-comparison rule and counterbalancing on every actual file."""
    groups = {d.label(): d.group for d in items}
    if len(groups) != len(items):
        raise ValueError("Duplicate comparison")
    expected: dict[str, tuple[str, str]] = {}
    for judge in ("a", "b"):
        found = {}
        for name in packet(items, phase, judge):
            seen = set()
            for line in (
                (BLIND / f"{name}.tsv").read_text(encoding="utf-8").splitlines()
            ):
                code, x, y = line.split("\t")
                if groups[code] in seen or code in found:
                    raise ValueError("Repeated comparison or group")
                seen.add(groups[code])
                found[code] = (x, y)
        if found.keys() != groups.keys() or (judge == "b" and found != expected):
            raise ValueError("Unbalanced assignments")
        expected = {k: (y, x) for k, (x, y) in found.items()}


if __name__ == "__main__":
    comparisons = panels()
    packets(comparisons, "initial")
    packets(review(comparisons, ratings(comparisons, "initial")), "review")
    queries = verify_sources()
    a = Index(TATOEBA / "index")
    scan(a, len(a.text), queries)
    limit = int((OUT / "b.starts").read_text(encoding="utf-8").split()[-1])
    scan(Index(PG / "index"), limit, queries)
    print(
        len(comparisons),
        "new edits,",
        len(queries),
        "distinct signed positions absent in A and B",
    )
