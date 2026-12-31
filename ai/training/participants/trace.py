"""Count genuinely new answers and locate their full supporting intervals."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import Index
from ai.training.participants.audit import seen
from ai.training.participants.complete import CORPUS, FOLDER, halves
from ai.training.participants.cross import records
from ai.training.participants.extract import OUT, ROOT
from ai.training.participants.positions import learn

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.participants.positions import Positions, Triple


class Hit(NamedTuple):
    """A successful prefix and its exact hidden continuation."""

    held: int
    row: int
    wide: bool
    x: bytes
    m: bytes
    y: bytes
    tied: int

    def order(self) -> Triple:
        """Count the same change of direction only once across articles."""
        return (self.y, self.m, self.x) if self.wide else (self.x, self.m, self.y)

    def surface(self, p: Positions) -> bytes:
        """Return the observed spelling including each intervening Mass."""
        return b" ".join(
            (self.x, p.order.long(self.m) if self.wide else self.m, self.y)
        )


def successes() -> Iterator[tuple[str, Hit]]:
    """Read whole-Collection successes only."""
    with (OUT / "answers.tsv").open("rb") as src:
        for line in src:
            method, held, row, wide, x, m, y, tied = line.rstrip(b"\n").split(b"\t")
            yield (
                method.decode(),
                Hit(int(held), int(row), wide == b"1", x, m, y, int(tied)),
            )


def opposite(index: Index, fold: bytes, hit: Hit, span: bytes) -> bool:
    """Search the evidence half for any case-folded match, even in longer names."""
    words = index.encode(span.decode().split())
    for pos in index.witnesses(words, 3):
        if (
            fold[index.row(pos)] != hit.held
            and index.text[pos + 1 - len(words) : pos + 1].tolist() == words
        ):
            return True
    return False


def examples(p: Positions, fold: bytes, hits: list[Hit]) -> None:
    """Find the earliest exact reversed evidence and its page ID."""
    needed = {(1 - h.held, not h.wide, (h.y, h.m, h.x)) for h in hits}
    witnesses: dict[tuple[int, bool, Triple], int] = {}
    for n, expanded, triple in records(p, CORPUS):
        key = fold[n], expanded, triple
        if key in needed:
            witnesses.setdefault(key, n)
    if set(witnesses) != needed:
        raise ValueError("Missing training evidence")
    rows = set(witnesses.values()) | {h.row for h in hits}
    with (FOLDER / "train.ids").open("rb") as ids:
        pages = {i: page.strip().decode() for i, page in enumerate(ids) if i in rows}
    for h in hits:
        row = witnesses[(1 - h.held, not h.wide, (h.y, h.m, h.x))]
        print(
            "Evidence",
            pages[row],
            "target",
            pages[h.row],
            "tied",
            h.tied,
            h.surface(p).decode(),
        )


def main() -> None:
    """Check exact answer novelty, fold balance and repeated assertions."""
    p = learn()
    wiki = Index(ROOT / "wiki/index")
    index = Index(FOLDER / "index")
    fold = halves()
    results: dict[str, list[Hit]] = defaultdict(list)
    for method, h in successes():
        results[method].append(h)
    direct = set(results["direct"])
    for baseline in ("direct_then_swap", "direct_then_interior"):
        new = [h for h in results[baseline] if h not in direct]
        print(
            baseline, len(new), sum(1 / h.tied for h in new), Counter(h.m for h in new)
        )
    extra = [h for h in results["direct_then_reverse"] if h not in direct]
    for label, group in [("reverse", results["reverse"]), ("additional", extra)]:
        absent = [
            h
            for h in group
            if not opposite(index, fold, h, h.surface(p))
            and not seen(wiki, h.surface(p))
        ]
        for name, subset in [("all", group), ("unseen", absent)]:
            print(
                label,
                name,
                len(subset),
                len({h.order() for h in subset}),
                sum(1 / h.tied for h in subset),
                "unique",
                sum(h.tied == 1 for h in subset),
                "fold",
                Counter(h.held for h in subset),
                Counter(h.m for h in subset),
            )
    examples(p, fold, extra)


if __name__ == "__main__":
    main()
