"""Choose two separated Masses shared across the supplied and requested rows."""

from __future__ import annotations

import argparse
from collections import Counter
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.checks.exposure import Seen
from ai.training.descriptions.checks.ledger import read_pages
from ai.training.descriptions.checks.move.probes import LIMIT, fresh, order
from ai.training.descriptions.checks.requests import Request, file_digest, location

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from ai.training.descriptions.checks.exposure import Words
    from ai.training.descriptions.checks.ledger import Page

JOINT = ("AB", "Ab", "aB", "ab")
MODES = ("XZ", "AZ", "aZ", "XB", "Xb", *JOINT, "BA", "ba", "ZX")


def positions(page: Page) -> Iterator[tuple[int, int, int, int]]:
    """Order X before Z in the short row, allowing either order in the paragraph."""
    para, label = page.paragraph, page.label
    if len(label) < 3 or not para:
        return
    a, b = Counter(para), Counter(label)
    common = [
        (j, para.index(w))
        for j, w in enumerate(label)
        if len(w) >= 8 and w.isalpha() and a[w] == b[w] == 1
    ]
    for (j, x), (k, z) in combinations(common, 2):
        if k - j > 1 and abs(x - z) > 1:
            yield j, k, x, z


class Two(NamedTuple):
    """An ordered pair of sites, each with three fresh spellings."""

    article: int
    j: int
    k: int
    x: int
    z: int
    a: str
    a1: str
    a2: str
    b: str
    b1: str
    b2: str

    def substitutions(self, mode: str, source: Words) -> tuple[Words, Words]:
        """Let lowercase letters denote an inserted Collection of two new words."""
        current = {
            "X": (source[self.x],),
            "Z": (source[self.z],),
            "A": (self.a,),
            "a": (self.a1, self.a2),
            "B": (self.b,),
            "b": (self.b1, self.b2),
        }
        if mode not in MODES:
            raise ValueError("Unknown condition")
        return current[mode[0]], current[mode[1]]

    def prompt(self, mode: str, source: Words) -> Words:
        """Apply both changes at their original paragraph coordinates."""
        first, second = self.substitutions(mode, source)
        out = list(source)
        for pos, replacement in sorted(
            ((self.x, first), (self.z, second)), reverse=True
        ):
            out[pos : pos + 1] = replacement
        return tuple(out)


def plan(pages: Sequence[Page], training: Seen) -> tuple[int, list[Two]]:
    """Pick a pair per article and reject any previously encountered new spelling."""
    eligible = []
    for p in pages:
        chosen = min(
            positions(p),
            key=lambda v, i=p.ordinal: order("two-sites", i, *v),
            default=None,
        )
        if chosen is not None:
            eligible.append((order("two-pages", p.ordinal), p, chosen))

    def known(word: str) -> bool:
        return bool(
            training.prose.identify(word) or training.description.identify(word)
        )

    out = []
    for _, p, (j, k, x, z) in sorted(eligible)[:LIMIT]:
        a = fresh(p, len(p.label[j]), known, domain="first-letters")
        b = fresh(
            p,
            len(p.label[k]),
            lambda w, blocked=a: w in blocked or known(w),
            domain="second-letters",
        )
        if len(set(a + b)) != 6:
            raise ValueError("Repeated new word")
        out.append(Two(p.ordinal, j, k, x, z, *a, *b))
    return len(eligible), out


def delivery(items: Sequence[Two]) -> list[tuple[int, str]]:
    """Permute prompts from all conditions together with unrelated ordinals."""
    return sorted(
        ((i, mode) for i in range(len(items)) for mode in MODES),
        key=lambda t: order("two-deliver", items[t[0]].article, t[1]),
    )


def release(
    base: Path, split: str, pages: Sequence[Page], items: Sequence[Two]
) -> None:
    """Deliver only the changed paragraphs to the writer."""
    base.mkdir(exist_ok=True, parents=True)
    keys = base / f"{split}.questions.tsv"
    inputs = base / f"{split}.inputs.tsv"
    with TemporaryDirectory(dir=base) as tmp:
        directory = Path(tmp)
        with (directory / "keys").open("w", encoding="ascii") as f:
            for q in items:
                print(*q, sep="\t", file=f)
        with (directory / "inputs").open("w", encoding="utf-8") as f:
            for n, (i, mode) in enumerate(delivery(items)):
                case = items[i]
                text = case.prompt(mode, pages[case.article].paragraph)
                f.write(Request(n, " ".join(text), ()).line())
        (directory / "keys").replace(keys)
        (directory / "inputs").replace(inputs)
    inputs.with_suffix(".sha256").write_text(
        "".join(f"{file_digest(path)}  {path}\n" for path in (inputs, keys)),
        encoding="utf-8",
    )


def run(split: str, *, pilot: bool) -> None:
    """Build the same panel for all widths and both orders."""
    base = location(split, pilot=pilot) / "move" / "two"
    pages = list(read_pages(split, pilot=pilot))
    n, chosen = plan(pages, Seen(pilot=pilot))
    release(base, split, pages, chosen)
    print(
        n,
        "eligible,",
        len(chosen),
        "selected,",
        sum(q.x > q.z for q in chosen),
        "reversed",
    )


if __name__ == "__main__":
    cmd = argparse.ArgumentParser(description=__doc__)
    cmd.add_argument("split", choices=("dev", "test"))
    cmd.add_argument("--pilot", action="store_true")
    args = cmd.parse_args()
    run(args.split, pilot=args.pilot)
