"""Change the position, spelling and width of a shared Mass one question at a time."""

from __future__ import annotations

import argparse
import hashlib
from collections import Counter
from pathlib import Path
from string import ascii_lowercase
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.checks.exposure import Seen
from ai.training.descriptions.checks.ledger import read_pages
from ai.training.descriptions.checks.requests import Request, file_digest, location

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator, Sequence

    from ai.training.descriptions.checks.exposure import Words
    from ai.training.descriptions.checks.ledger import Page

LIMIT = 4096
CONDITIONS = ("original", "one", "other_one", "two", "other_two", "swap")


def order(*args: int | str) -> bytes:
    """Separate stable orderings for eligibility, choice, spelling and delivery."""
    value = "|".join(map(str, args))
    return hashlib.sha256(("paired-positions-v1|" + value).encode()).digest()


def candidates(p: Page) -> Iterator[tuple[int, int]]:
    """Find two similar opportunities before seeing any writer's answer."""
    if not p.paired() or len(p.label) < 2:
        return
    paragraph = p.paragraph
    counts = Counter(paragraph)
    labels = Counter(p.label)
    for x, w in enumerate(paragraph):
        if not (len(w) >= 8 and w.isalpha() and counts[w] == 1 and labels[w] == 1):
            continue
        for z in range(max(x - 10, 0), min(x + 11, len(paragraph))):
            alt = paragraph[z]
            if (
                abs(z - x) >= 2
                and len(w) == len(alt)
                and alt.isalpha()
                and counts[alt] == 1
                and alt not in labels
            ):
                yield x, z


def fresh(
    p: Page, width: int, known: Callable[[str], bool], *, domain: str = "letters"
) -> Words:
    """Use exactly the same letters as one Mass and two consecutive Masses."""
    for i in range(100_000):
        data = hashlib.shake_256(order(domain, p.ordinal, i)).digest(width)
        q = "".join(ascii_lowercase[x % 26] for x in data)
        a, b = q[: width // 2], q[width // 2 :]
        terms = (q, a, b)
        if a != b and not any(
            w in p.paragraph or w in p.label or known(w) for w in terms
        ):
            return terms
    raise ValueError("Could not find new Masses")


class Question(NamedTuple):
    """Only the scorer can see which changed Mass the original label used."""

    article: int
    x: int
    z: int
    j: int
    joined: str
    left: str
    right: str
    frequency_x: int
    frequency_z: int

    def replacement(self, mode: str, source: Words) -> Words:
        """Name the Collection whose movement is in question."""
        if mode == "original":
            return (source[self.x],)
        if mode == "swap":
            return (source[self.z],)
        if mode in {"one", "other_one"}:
            return (self.joined,)
        if mode in {"two", "other_two"}:
            return self.left, self.right
        raise ValueError("Unexpected intervention")

    def prompt(self, mode: str, source: Words) -> Words:
        """Produce a change at a known position while keeping other words fixed."""
        seq = self.replacement(mode, source)
        if mode == "swap":
            out = list(source)
            out[self.x], out[self.z] = out[self.z], out[self.x]
            return tuple(out)
        i = self.z if mode.startswith("other_") else self.x
        return source[:i] + seq + source[i + 1 :]


def plan(pages: Sequence[Page], seen: Seen) -> tuple[int, list[Question]]:
    """Select exactly one pair per page by a content-independent rank."""

    def known(w: str) -> bool:
        return bool(seen.description.identify(w) or seen.prose.identify(w))

    def frequency(w: str) -> int:
        i = seen.prose.identify(w)
        counts = seen.prose.counts
        return counts[i + 1] - counts[i]

    eligible = []
    for p in pages:
        item = min(
            candidates(p),
            key=lambda t, key=p.ordinal: order("positions", key, *t),
            default=None,
        )
        if item is not None:
            eligible.append((order("pages", p.ordinal), p, item))
    out = []
    for _, p, (x, z) in sorted(eligible)[:LIMIT]:
        a, b = p.paragraph[x], p.paragraph[z]
        q, u, v = fresh(p, len(a), known)
        out.append(
            Question(
                p.ordinal, x, z, p.label.index(a), q, u, v, frequency(a), frequency(b)
            )
        )
    return len(eligible), out


def delivery(rows: Sequence[Question]) -> list[tuple[str, int]]:
    """Reassign unrelated opaque ordinals across all six requests on each page."""
    return sorted(
        ((name, i) for i in range(len(rows)) for name in CONDITIONS),
        key=lambda t: order("requests", t[0], rows[t[1]].article),
    )


def materialize(
    base: Path, split: str, pages: Sequence[Page], rows: Sequence[Question]
) -> None:
    """Keep prompts and scoring keys separate. Check their correspondence on replay."""
    base.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=base) as d:
        folder = Path(d)
        names = [f"{split}.{key}.tsv" for key in ("questions", "inputs")]
        keys, questions = (folder / name for name in names)
        with keys.open("w", encoding="utf-8") as f:
            print(*Question._fields, sep="\t", file=f)
            for item in rows:
                print(*item, sep="\t", file=f)
        with questions.open("w", encoding="utf-8") as f:
            for n, (action, i) in enumerate(delivery(rows)):
                r = rows[i]
                prompt = r.prompt(action, pages[r.article].paragraph)
                f.write(Request(n, " ".join(prompt), ()).line())
        for name in names:
            (folder / name).replace(base / name)
        marks = "".join(
            f"{file_digest(base / name)}  {base / name}\n" for name in names
        )
        (base / f"{split}.inputs.sha256").write_text(marks, encoding="utf-8")


def run(split: str, *, pilot: bool) -> None:
    """Prepare the questions only after all original responses have been sealed."""
    folder = location(split, pilot=pilot) / "move"
    data = list(read_pages(split, pilot=pilot))
    n, items = plan(data, Seen(pilot=pilot))
    materialize(folder, split, data, items)
    print(
        n,
        "eligible,",
        len(items),
        "selected,",
        len(items) * len(CONDITIONS),
        "requests",
    )


if __name__ == "__main__":
    command = argparse.ArgumentParser(description=__doc__)
    command.add_argument("split", choices=("dev", "test"))
    command.add_argument("--pilot", action="store_true")
    args = command.parse_args()
    run(args.split, pilot=args.pilot)
