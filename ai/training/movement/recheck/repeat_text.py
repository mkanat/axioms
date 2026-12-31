"""Check literal recurrence in the last, separate block of books."""

from __future__ import annotations

from array import array
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.completion.index import Index
from ai.training.movement.recheck.find import BOOKS, LATER, PILOT, pages
from ai.training.movement.recheck.panels import groups
from ai.training.movement.recheck.read import TEMP

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.training.movement.recheck.find import Case

RECURRENCE = TEMP / "recurrence.tsv"


def count(index: Index, cut: int, words: Sequence[str]) -> tuple[int, int]:
    """Count exact folded occurrences, checking the first position of a four."""
    ids = index.encode(words)
    if len(ids) not in {2, 3, 4} or min(ids) < 1:
        raise ValueError("Unexpected input")
    before = after = 0
    for pos in index.witnesses(ids, min(len(ids), 3)):
        if len(ids) == 4 and index.text[pos - 3] != ids[0]:
            continue
        if pos < cut:
            before += 1
        else:
            after += 1
    return before, after


def lookup() -> tuple[Index, int, dict[str, int]]:
    """Find the boundary of the later books and the row offsets per book."""
    books = pages()
    start = 0
    sizes = {}
    with (BOOKS / "books.tsv").open(encoding="utf-8") as f:
        for line in f:
            split, name, n, _, _ = line.split()
            if split == "train":
                sizes[name] = start
                start += int(n)
    index = Index(BOOKS / "index")
    cut = index.starts[sizes[books[LATER].book]]
    print(
        "Later books", len(books[LATER:]), "tokens", sum(b.size for b in books[LATER:])
    )
    if start + 1 != len(index.starts):
        raise ValueError("Changed PG-19 index")
    return index, cut, sizes


def counts(
    c: Case, index: Index, cut: int, sizes: dict[str, int]
) -> tuple[tuple[int, int], ...]:
    """Compare the source four, shifted four, inner pair and shortened three."""
    source = c.sentence[c.at - 1 : c.at + 3]
    at = index.starts[sizes[c.book] + c.paragraph] + c.start + c.at - 1
    if list(index.text[at : at + 4]) != index.encode(source):
        raise ValueError("Source not found in index")
    x, _, b, y = c.words()
    q = c.shifted()
    return (
        count(index, cut, source),
        count(index, cut, q),
        count(index, cut, q[1:3]),
        count(index, cut, (x, b, y)),
    )


def overlaps(index: Index, pilot: int, cut: int) -> None:
    """Audit full-sentence overlap after scoring, including editions and quoted text."""
    seen: set[tuple[str, ...]] = set()
    stats: Counter[tuple[str, str]] = Counter()
    for group in groups():
        for c in group:
            for label, words in [
                ("source", c.sentence),
                ("edit", tuple(c.display().after.split())),
            ]:
                ids = index.encode(words)
                if words in seen:
                    continue
                seen.add(words)
                seq = array("I", ids)
                i = c.at
                # Align on three internal words, then verify the entire text.
                hits = []
                for pos in index.witnesses(ids[i : i + 3], 3):
                    begin = pos - 2 - i
                    if begin >= 0 and index.text[begin : begin + len(seq)] == seq:
                        hits.append(begin)
                if label == "source" and not hits:
                    raise ValueError("Missing source sentence")
                stats[(label, "pilot")] += any(pos < pilot for pos in hits)
                stats[(label, "later")] += any(pos >= cut for pos in hits)
                stats[(label, "selection")] += sum(
                    pilot <= pos < cut for pos in hits
                ) > int(label == "source")
    print("Full sentences with other appearances", stats)


def check() -> None:
    """Check that all four uses of the same pair have identical recurrence counts."""
    index, cut, sizes = lookup()
    tally: dict[tuple[int, int], Counter[str]] = defaultdict(Counter)
    with RECURRENCE.open("w", encoding="utf-8") as f:
        for group in groups():
            pair = None
            for k, c in enumerate(group):
                orig, out, inner, short = counts(c, index, cut, sizes)
                if len(group) == 4 and pair is not None and pair != inner:
                    raise ValueError("Different word pair")
                pair = inner
                if not orig[0]:
                    raise ValueError("Unwitnessed source")
                f.write(
                    "\t".join(map(str, [c.key(), *orig, *out, *inner, *short])) + "\n"
                )
                stats = tally[(len(group), k)]
                stats["n"] += 1
                stats["source"] += orig[1] > 0
                stats["shift"] += out[1] > 0
                stats["inner"] += inner[1] > 0
                stats["shorter"] += short[1] > 0
                stats["before"] += out[0] > 0
                stats["new"] += out[1] > 0 and not out[0]
                stats["new_pair"] += inner[1] > 0 and not inner[0]
    for label, totals in sorted(tally.items()):
        print(label, dict(totals))
    overlaps(index, index.starts[sizes[pages()[PILOT].book]], cut)


if __name__ == "__main__":
    check()
