"""Fill the positions between an opening and its given short description."""

from __future__ import annotations

import argparse
import hashlib
from collections import Counter, defaultdict
from contextlib import ExitStack
from functools import cached_property
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.expand import cards, inputs

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path
    from typing import TextIO

    from ai.training.descriptions.expand.inputs import Ids


BASES = ("broad", "closed", "width", "modal", "width_modal")


class Span(NamedTuple):
    """The exact Masses supplied between name and description and after it."""

    left: Ids
    right: int

    @property
    def family(self) -> Ids:
        """Forget only the last position before the description."""
        return (*self.left[:-1], self.right)


class Site(NamedTuple):
    """A supported cut, one vote per training article."""

    page: int
    name: int
    seat: Span
    topic: Ids


def read(path: Path) -> Iterator[Site]:
    """Decode the C++ observation file."""
    previous = -1
    with path.open(encoding="ascii") as src:
        for line in src:
            page, different, total, name, width, *words = map(int, line.split())
            if (
                page <= previous
                or not 2 <= different <= total
                or not 1 <= width <= 6
                or width + 2 > len(words)
            ):
                raise ValueError(f"Invalid observation for page {page}")
            yield Site(
                page,
                name,
                Span(tuple(words[:width]), words[width]),
                tuple(words[width + 1 :]),
            )
            previous = page


def hidden(word: str) -> bool:
    """Reserve entire initial spellings before collecting the frequency tables."""
    return hashlib.sha256(word.encode()).digest()[0] < 51


def parts(word: str) -> Iterator[tuple[str, int, str]]:
    """Compare written positions inside the Mass next to the undecided column."""
    for side, words in (("start", word), ("mirror", word[::-1]), ("aside", word[1:])):
        for width in range(1, min(4, len(words)) + 1):
            yield side, width, words[:width]


class Family:
    """Fill one position, fixing every other Mass between or after the inputs."""

    def __init__(self) -> None:
        """Keep separate word votes and letter evidence."""
        self.distinct: Counter[tuple[str, int, str]] = Counter()
        self.words: dict[int, Counter[Span]] = defaultdict(Counter)
        self.obs: dict[tuple[str, int, str], Counter[Span]] = defaultdict(Counter)

    def add(self, key: int, spelling: str, slot: Span) -> None:
        """Page votes for words, distinct word votes for letter alignments."""
        new = key not in self.words
        if not self.words[key][slot]:
            for part in parts(spelling):
                self.obs[part][slot] += 1
                self.distinct[part] += new
        self.words[key][slot] += 1

    def choose(
        self, key: int, spelling: str, slot: Span
    ) -> tuple[dict[str, Span], int, int]:
        """Take the widest supported placement before the differing slot."""
        known = self.words.get(key, Counter())
        choices = {"one_letter": slot, "start": slot, "mirror": slot, "aside": slot}
        length = 0
        for side, n, part in parts(spelling):
            group = self.obs.get((side, n, part))
            if not group or self.distinct[(side, n, part)] < 3:
                continue
            pick = group.most_common(1)[0][0]
            choices[side] = pick
            if side == "start":
                length = n
                if n == 1:
                    choices["one_letter"] = pick
        direct = known.most_common(1)[0][0] if known.total() >= 2 else None
        choices["word"] = direct or slot
        choices["both"] = direct or choices["start"]
        return choices, length, known.total()


class Endings:
    """Use the final positions of the description to choose the full connector."""

    def __init__(self) -> None:
        """Collect full and shortened descriptions."""
        self.right: dict[Ids, Counter[Span]] = defaultdict(Counter)
        self.family: dict[Ids, Family] = defaultdict(Family)
        self.pages: Counter[Span] = Counter()
        self.first: dict[Span, int] = {}

    def add(self, site: Site, spelling: str) -> None:
        """Observe each suffix of one to four words."""
        proposal = site.seat
        self.pages[proposal] += 1
        self.first.setdefault(proposal, site.page)
        for k in range(1, min(len(site.topic), 4) + 1):
            self.right[site.topic[-k:]][proposal] += 1
        self.family[proposal.family].add(site.topic[0], spelling, proposal)

    @cached_property
    def common(self) -> tuple[Span, int]:
        """Record the most frequent connector after finishing the observations."""
        return self.pages.most_common(1)[0][0], self.pages.total()

    def choose(self, d: Ids, spelling: str) -> tuple[dict[str, Span], Ids]:
        """Combine alignments at the right and left edges, then look back once."""
        fallback, count = self.common
        depth = 0
        group = self.pages
        for k in range(1, min(len(d), 4) + 1):
            votes = self.right.get(d[-k:])
            if not votes or votes.total() < 3:
                break
            depth = k
            group = votes
        right = group.most_common(1)[0][0]
        left, length, known = self.family[right.family].choose(d[0], spelling, right)
        choices = {"common": fallback, "suffix": right, **left}
        for label, base in (("return", left["both"]), ("return_control", right)):
            if not depth:
                choices[label] = base
                continue
            # A new neighboring Mass might resolve an earlier tie.
            previous = Counter(
                {
                    c: n
                    for c, n in group.items()
                    if c.right == base.right
                    and len(c.left) == len(base.left)
                    and c.left[-1] == base.left[-1]
                }
            )
            choices[label] = (
                previous.most_common(1)[0][0] if previous.total() >= 3 else base
            )
        return choices, (depth, group.total() if depth else count, length, known)


def train(
    root: Path, words: list[str], source: str, widths: set[int], *, mask: bool
) -> dict[int, Endings]:
    """Apply the width controls separately to the preselected boundaries."""
    suffix = "_masked" if mask else ""
    filename = source if source in {"broad", "closed"} else "broad"
    path = root / (filename + suffix)
    length = 0
    if "modal" in source:
        sample = read(root / ("closed" + suffix))
        length = Counter(len(row.seat.left) for row in sample).most_common(1)[0][0]
    out: dict[int, Endings] = defaultdict(Endings)
    for row in read(path):
        if length and len(row.seat.left) != length:
            continue
        k = row.name if "width" in source else 0
        if k and k not in widths:
            continue
        head = words[row.topic[0]]
        if mask and hidden(head):
            raise ValueError("Unmasked spelling")
        out[k].add(row, head)
    if not out or (0 not in out and set(out) != widths):
        raise ValueError("No supported sites at one or more name widths")
    return out


def issue(tables: dict[int, Endings], words: list[str], dest: Path, label: str) -> None:
    """Write replies and all chosen training origins before opening evaluation rows."""
    folder = dest / label
    folder.mkdir(exist_ok=True)
    with (folder / "slots.tsv").open("w", encoding="utf-8") as out:
        for width, table in sorted(tables.items()):
            for item, count in table.pages.most_common():
                print(
                    width,
                    " ".join(words[i] for i in item.left),
                    words[item.right],
                    count,
                    table.first[item],
                    sep="\t",
                    file=out,
                )
    addresses = cards.keys(dest)
    with (
        ExitStack() as stack,
        (folder / "support.tsv").open("w", encoding="ascii") as log,
    ):
        writers: dict[str, TextIO] = {}
        for i, d, n in cards.requests(dest / "input"):
            data = tables[0 if 0 in tables else len(n)]
            replies, support = data.choose(d, words[d[0]])
            if not writers:
                writers = {
                    key: stack.enter_context(
                        (folder / (key + ".tsv")).open("w", encoding="utf-8")
                    )
                    for key in replies
                }
                print(
                    "page",
                    "depth",
                    "votes",
                    "letters",
                    "known",
                    "held",
                    *writers,
                    sep="\t",
                    file=log,
                )
            page = addresses[i][0]
            print(
                page,
                *support,
                int(hidden(words[d[0]])),
                *(data.first[c] for c in replies.values()),
                sep="\t",
                file=log,
            )
            for key, c in replies.items():
                tokens = tuple(words[j] for j in (*c.left, *d, c.right))
                writers[key].write(cards.Answer(page, len(n), "end", tokens).render())


def main() -> None:
    """Supply a two-word opening or an independently authored name."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=("dev", "test", "invented"))
    parser.add_argument("source", choices=BASES)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--mask", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.part != "dev":
        parser.error("Pilot uses only development")
    root = inputs.work(pilot=args.pilot)
    dest = root / args.part
    if args.part != "invented":
        dest /= "2"
    words = cards.vocabulary(inputs.index(pilot=args.pilot), dest)
    widths = {len(q.prefix) for q in cards.requests(dest / "input")}
    data = train(root, words, args.source, widths, mask=args.mask)
    for n, t in data.items():
        print(
            args.source,
            n,
            t.pages.total(),
            "articles",
            len(t.pages),
            "distinct patterns",
            flush=True,
        )
    issue(data, words, dest, args.source + ("_masked" if args.mask else ""))


if __name__ == "__main__":
    main()
