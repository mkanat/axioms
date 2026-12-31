"""Draw previously unseen, independent uses of familiar ambiguous names."""

from __future__ import annotations

from hashlib import sha256
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import Index

if TYPE_CHECKING:
    from collections.abc import Iterator

ROOT = Path("tmp/symbols/structured")
OUTPUT = Path("tmp/symbols/homographs")
HERE = Path(__file__).parent
SIDES = 16
CAP = 32
OPENING = 32


class Pair(NamedTuple):
    """Two articles to compare, with separate glosses for blind readers."""

    mass: str
    first: str
    second: str
    a: str
    b: str

    def titles(self) -> tuple[str, str]:
        """Keep the parenthetical suffix in the lookup key alone."""

        def title(q: str) -> str:
            return self.mass if q == "-" else f"{self.mass} ( {q} )"

        return title(self.first), title(self.second)


def names() -> Iterator[Pair]:
    """Supply the chosen articles in a fixed order."""
    for line in (HERE / "names.tsv").read_text(encoding="utf-8").splitlines():
        mass, q, r, a, b = line.split("\t")
        yield Pair(mass, q, r, a, b)


class Use(NamedTuple):
    """One test page around a marked Mass."""

    key: str
    row: int
    pos: int
    original: str
    left: list[str]
    right: list[str]


def occurrences(split: str) -> dict[Pair, list[Use]]:
    """Take the first use per page, ordering pages by hash within each Mass."""
    by_mass = {p.mass.casefold(): p for p in names()}
    found: dict[Pair, list[Use]] = {p: [] for p in by_mass.values()}
    with (
        (ROOT / f"{split}.txt").open(encoding="utf-8") as rows,
        (ROOT / f"{split}.ids").open(encoding="utf-8") as ids,
    ):
        for row, (line, page) in enumerate(zip(rows, ids, strict=True)):
            words = line.split()
            seen: set[str] = set()
            for pos, w in enumerate(words):
                mass = w.casefold()
                if mass not in by_mass or mass in seen:
                    continue
                seen.add(mass)
                key = sha256(f"{mass}/{page.strip()}".encode()).hexdigest()[:10]
                found[by_mass[mass]].append(
                    Use(
                        key,
                        row,
                        pos,
                        w,
                        words[max(pos - SIDES, 0) : pos],
                        words[pos + 1 : pos + 1 + SIDES],
                    )
                )
    return {p: sorted(uses) for p, uses in found.items()}


def introductions() -> dict[str, str]:
    """Supply the actual descriptions for the stricter second reading."""
    index = Index(ROOT / "index")
    wanted = {t for p in names() for t in p.titles()}
    result: dict[str, str] = {}
    with (ROOT / "train.titles").open(encoding="utf-8") as titles:
        for row, line in enumerate(titles):
            title = line.rstrip()
            if title in wanted:
                start, end = index.starts[row : row + 2]
                words = [
                    index.words[w]
                    for w in index.text[start : min(end - 1, start + OPENING)]
                ]
                result[title] = " ".join(words).partition(" .")[0]
    return result


def display(split: str) -> None:
    """Present full excerpts to the readers without any predictions."""
    data = {p: uses[:CAP] for p, uses in occurrences(split).items()}
    cards = introductions() if split == "dev" else {}
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for i in range(2):
        lines = []
        for pair, uses in list(data.items())[i::2]:
            if cards:
                a, b = pair.titles()
                lines.append(f"## {pair.mass}\n A = {cards[a]}\n B = {cards[b]}")
            else:
                lines.append(f"## {pair.mass}   A = {pair.a}   B = {pair.b}")
            for u in uses:
                lines.append(
                    f"{u.key}\t{' '.join(u.left)} [{pair.mass}] {' '.join(u.right)}"
                )
        (OUTPUT / f"{split}_panel{i}.txt").write_text(
            "\n".join(lines) + "\n", encoding="utf-8"
        )
    print("Pages by Mass", {p.mass: len(v) for p, v in data.items()})
    print("Total", sum(map(len, data.values())))


if __name__ == "__main__":
    display("test")
    display("dev")
