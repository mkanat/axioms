"""Enumerate all orders preserving the observed spelling and the final neighbor."""

from __future__ import annotations

from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.corpus.articles.lookup import Articles
from ai.training.initials.collect import LIMIT, compress, initial, observed

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.initials.collect import Words

WORK = Path("tmp/symbols/initial-realign")
TRAIN = WORK / "alignments.tsv"
type Paths = tuple[str, ...]


def paths(prior: Words, label: str) -> Paths:
    """Generate bit strings from nearest to farthest when reading backward."""
    if not label or not prior or initial(prior[-1]) != label[-1]:
        return ()
    letters = "".join(initial(w) or "." for w in prior[-LIMIT:])

    def extend(end: int, i: int, bits: str) -> Iterator[str]:
        if i < 0:
            yield bits
            return
        for j in range(end - 1, i - 1, -1):
            if letters[j] == label[i]:
                yield from extend(j, i - 1, "1" + "0" * (end - 1 - j) + bits)

    return tuple(extend(len(letters) - 1, len(label) - 2, "1"))


def portion(page: str) -> int:
    """Assign each entire training page to one of four sources."""
    return sha256(("letter positions/" + page).encode()).digest()[0] % 4


class Uses:
    """Tally which interior words supplied an initial in rows with one choice."""

    def __init__(self) -> None:
        """Begin with no special words."""
        self.taken: Counter[str] = Counter()
        self.omitted: Counter[str] = Counter()

    def add(self, prior: Words, mask: str) -> None:
        """Skip the two boundaries, which must always contribute a letter."""
        for w, b in zip(prior[1 - len(mask) : -1], mask[1:-1], strict=True):
            (self.taken if b == "1" else self.omitted)[w] += 1

    def markers(self) -> set[str]:
        """Keep the same omission rule as the original writer."""
        return {
            w
            for w, count in self.omitted.items()
            if count >= 10 and count > self.taken[w]
        }


PARTS = ((0, 1, 2, 3), (0, 1), (2, 3), (0,), (0, 1, 2))
HALVES = PARTS[1:3]
ALL = PARTS[0]


def family(part: tuple[int, ...]) -> str:
    """Give a compact name to each source combination."""
    return "".join(map(str, part))


def markers() -> dict[str, set[str]]:
    """Read omission lists learned independently on each source."""
    return {
        family(part): set(
            (WORK / (family(part) + ".words")).read_text(encoding="utf-8").splitlines()
        )
        for part in PARTS
    }


def prepare() -> None:
    """Start from the primary training rows. Never rewrite a previous count."""
    WORK.mkdir(parents=True, exist_ok=True)
    pages = Articles("train")
    totals: dict[int, Counter[str]] = defaultdict(Counter)
    uses = {part: Uses() for part in PARTS}
    sizes: Counter[int] = Counter()
    with TRAIN.open("w", encoding="utf-8") as dest:
        for item in observed():
            page = pages.by_row(item.row).page
            fold = portion(page)
            counter = totals[fold]
            counter["all"] += 1
            p = paths(item.prior, item.word)
            sizes[len(p)] += 1
            if (p[0] if p else "") != item.mask:
                raise ValueError("Inconsistent backward position")
            if not p:
                continue
            if len(set(p)) != len(p) or any(
                compress(item.prior, m) != item.word for m in p
            ):
                raise ValueError("Illegal path")
            if len(p) == 1:
                counter["single"] += 1
                for part, counts in uses.items():
                    if fold in part:
                        counts.add(item.prior, p[0])
            else:
                counter["several"] += 1
                counter["starts"] += len({len(m) for m in p}) > 1
            dest.write(
                "\t".join(
                    (
                        str(fold),
                        page,
                        str(item.row),
                        str(item.column),
                        " ".join(item.prior),
                        item.word,
                        " ".join(p),
                    )
                )
                + "\n"
            )
    for part, counts in uses.items():
        names = counts.markers()
        print(family(part), len(names), "differently marked")
        (WORK / (family(part) + ".words")).write_text(
            "".join(w + "\n" for w in sorted(names)), encoding="utf-8"
        )
    print("counts", sorted(sizes.items()))
    print("parts", sorted(totals.items()))
    print("total", sum(totals.values(), Counter()))


if __name__ == "__main__":
    prepare()
