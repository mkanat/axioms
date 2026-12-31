"""Find development illustrations by stated outcomes after the writing is done."""

from __future__ import annotations

from bisect import bisect_right
from dataclasses import dataclass
from struct import Struct
from typing import TYPE_CHECKING

from ai.training.corpus.links.lookup import Paragraphs
from ai.training.prose.joint.check.collect import Corpus, words
from ai.training.prose.joint.run import WORK

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

GAP = Struct("<II72x4I4H24x")
MARKED = Struct("<23I")
PROOF = Struct("<8I")


@dataclass(frozen=True)
class Alignment:
    """Keep actual donor addresses for tracing a six-position reply."""

    number: int
    length: int
    distance: int
    site: int
    sites: int
    witnesses: int
    mask: int = 0
    frequency: int = 0
    six: int = 0
    absent: bool = False


def gaps() -> Iterator[Alignment]:
    """Yield one-free-position openings with an agreed displacement."""
    with (WORK / "gap" / "dev" / "forecasts").open("rb") as f:
        while chunk := f.read(GAP.size):
            i, _, size, d, _, site, n, _, votes, _ = GAP.unpack(chunk)
            if 5 <= size <= 12 and d >= 2:
                yield Alignment(i, size, d, site, n, votes)


def transfers() -> Iterator[Alignment]:
    """Yield confirmed changes in the whole-reply ballot."""
    transfer = WORK / "exchange" / "dev"
    with (
        (transfer / "whole").open("rb") as f,
        (transfer / "whole.proof").open("rb") as proofs,
    ):
        while chunk := f.read(MARKED.size):
            row = MARKED.unpack(chunk)
            if row[15] == 3:
                i, size, n, site, d, mask = row[:6]
                j, found, *before = PROOF.unpack(proofs.read(PROOF.size))
                if j != i:
                    raise ValueError("Proof order differs from record order")
                absent = any(not p and mask & (1 << k) for k, p in enumerate(before))
                if size <= 15:
                    yield Alignment(
                        i, size, d, site, n, row[14], mask, row[10], found, absent
                    )
        if proofs.read(1):
            raise ValueError("Unmatched proof row")


def excerpt(name: str, part: Paragraphs, row: int, end: int, size: int) -> list[str]:
    """Print tokenized fragments and revision credits, returning the words."""
    page = part.by_row(row)
    sequence = part.text(row).casefold().split()
    before = sequence[end - size : end]
    after = sequence[end : end + 6]
    print(
        name,
        row,
        end,
        page.title,
        page.revision_url,
        " ".join(before),
        " ".join(after),
        sep="\t",
    )
    return before + after


class Reader:
    """Look up only the paragraph and six-place outcomes for each candidate."""

    def __init__(self) -> None:
        """Use the stored unlabelled openings, one-free-position and literal voters."""
        self.source = Corpus("dev")
        index = self.source.root / "links" / "index"
        self.train = words(index / "text")
        self.starts = words(index / "starts")
        self.exposed = words(self.source.prose / "overlap" / "dev.rows")
        self.letters = (self.source.prose / "dev" / "letters").read_bytes()

    def target(self, a: Alignment) -> tuple[int, int]:
        """Translate the request number to a paragraph and first hidden position."""
        r = bisect_right(self.source.first, a.number) - 1
        return r, a.number + r + 3

    def label(self, a: Alignment) -> str:
        """Pick only the first qualifying case per outcome from the clear subset."""
        r, at = self.target(a)
        if any(self.exposed[2 * r : 2 * r + 2]):
            return ""
        truth = self.source.text[at : at + 6]
        if len(truth) < 6 or not all(truth):
            return ""
        start = a.site + 1
        donor = self.train[start : start + 6]
        if len(donor) < 6 or not all(donor):
            return ""
        x = self.source.text[at - a.distance]
        y = self.train[start - a.distance]
        if not self.letters[x] or not self.letters[y]:
            return ""
        if a.mask:
            return self.marked(a, x, donor, truth)
        return self.plain(a, at, donor, truth)

    @staticmethod
    def marked(
        a: Alignment, x: int, donor: memoryview[int], truth: memoryview[int]
    ) -> str:
        """Separate the different placements of a repeated Mass."""
        reply = tuple(x if a.mask & (1 << k) else z for k, z in enumerate(donor))
        if reply == tuple(truth):
            if a.six:
                return "familiar_six"
            if not a.frequency:
                return "unseen_x"
            return "new_distance" if a.absent else "new_six"
        if donor == truth:
            return "bad_return"
        return ""

    def plain(
        self, a: Alignment, at: int, donor: memoryview[int], truth: memoryview[int]
    ) -> str:
        """Use real words at each position and an interior differing position."""
        j = 8 * a.number
        before = self.source.one[j + 3] + 1
        if a.distance > self.source.one[j] or not all(
            self.letters[x] for x in self.source.text[at - a.length : at + 6]
        ):
            return ""
        old = self.train[before : before + 6]
        if old == donor or not all(old):
            return ""
        if donor == truth:
            return "gap_gain"
        return "gap_loss" if old == truth else ""

    def show(self, a: Alignment, dev: Paragraphs, train: Paragraphs) -> None:
        """Verify the alignment by re-reading source words, then print its provenance."""
        r, _ = self.target(a)
        w = self.source.one[8 * a.number]
        print(a, "W", w, "known X", a.frequency if a.mask else "-")
        recipient = excerpt(
            "recipient", dev, r, a.number - self.source.first[r] + 1, a.length
        )

        def fragment(label: str, site: int, width: int) -> Sequence[str]:
            row = bisect_right(self.starts, site) - 1
            return excerpt(label, train, row, site + 1 - self.starts[row], width)

        giver = fragment("donor", a.site, a.length)
        differing = [i for i in range(a.length) if recipient[i] != giver[i]]
        if differing != [a.length - a.distance]:
            raise ValueError("Wrong alignment or spelling")
        if a.mask:
            x, y = recipient[differing[0]], giver[differing[0]]
            reply = [x if word == y else word for word in giver[a.length :]]
            if sum(1 << j for j, z in enumerate(giver[a.length :]) if z == y) != a.mask:
                raise ValueError("Mask differs from repeated words")
            print("transferred", " ".join(reply), sep="\t")
        else:
            fragment("One", self.source.one[a.number * 8 + 3], w)


def main() -> None:
    """Recover single examples of successes and losses. These are illustrations."""
    reader = Reader()
    shown: set[str] = set()
    with Paragraphs("dev") as dev, Paragraphs("train") as train:
        for source in (gaps(), transfers()):
            for a in source:
                if (name := reader.label(a)) and name not in shown:
                    print(name)
                    reader.show(a, dev, train)
                    shown.add(name)
                if len(shown) == (7 if a.mask else 2):
                    break


if __name__ == "__main__":
    main()
