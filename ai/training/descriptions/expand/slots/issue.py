"""Issue four-way choices on visible prompts before comparing any withheld positions."""

from __future__ import annotations

import argparse
import csv
import subprocess
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.encyclopedia import tokenize
from ai.training.descriptions.expand import cards, inputs, run, seat
from ai.training.descriptions.expand.occupied import learn
from ai.training.descriptions.expand.slots import votes

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.descriptions.expand.inputs import Words

ROOT = inputs.WORK / "slots"
PAPERS = tuple(
    inputs.HERE / "prompts" / ("missing_" + s + ".tsv") for s in ("one", "two")
)
PARTS = ("dev", "test", "missing")


class Symbols(NamedTuple):
    """Keep the spellings of the two inferred columns."""

    first: Words
    second: Words
    last: str

    def encode(self, c: Words) -> int:
        """Encode an entire admissible connector or mark an outside choice."""
        if len(c) == 1 and c[0] in self.first:
            return 3 * self.first.index(c[0])
        if len(c) == 2 and c[0] in self.first and c[1] in self.second:
            return 3 * self.first.index(c[0]) + self.second.index(c[1]) + 1
        return -1

    def decode(self, c: int) -> Words:
        """Spell out a proposed combination without inserting any other words."""
        if not 0 <= c < 12:
            raise ValueError("Outside the four by three table")
        i, j = divmod(c, 3)
        return (self.first[i], self.second[j - 1]) if j else (self.first[i],)

    def actual(self, words: Words) -> Words:
        """Check the first Mass and the presence of either selected next Mass."""
        if not words or words[0] not in self.first:
            return ()
        return words[:2] if len(words) >= 2 and words[1] in self.second else words[:1]


def candidates(path: Path = learn.OBS) -> Symbols:
    """Discover the restricted question in the table of training placements."""
    pairs: Counter[Words] = Counter()
    former: Counter[str] = Counter()
    following: Counter[str] = Counter()
    final: Counter[str] = Counter()
    with path.open(encoding="utf-8") as f:
        for line in f:
            k, phrase, right, _, size, _ = line.rstrip("\n").split("\t")
            c = tuple(phrase.split())
            if int(k) == 2 and len(c) == 2:
                n = int(size)
                pairs[c] += n
                former[c[0]] += n
                following[c[1]] += n
                final[right] += n
    tails = tuple(w for w, _ in following.most_common(2))
    fronts = tuple(
        w for w, _ in former.most_common() if all(pairs[(w, t)] >= 100 for t in tails)
    )
    if len(fronts) != 4 or len(tails) != 2 or len(final) != 1:
        raise ValueError("Training no longer yields the declared four-way question")
    return Symbols(fronts, tails, final.most_common(1)[0][0])


def hidden() -> Iterator[inputs.Request]:
    """Retain only the name, compact description and request code."""
    for file in PAPERS:
        with file.open(encoding="utf-8") as f:
            for line in f:
                key, title, d = line.split("\t", maxsplit=3)[:3]
                yield inputs.Request(
                    key,
                    tuple(tokenize(d).casefold().split()),
                    tuple(tokenize(title).casefold().split()),
                )


def prepare(folder: Path) -> None:
    """Include the earlier unrestricted statement method as a diagnostic."""
    index = inputs.index()
    data = list(hidden())
    if len(data) != 80 or len({r.key for r in data}) != len(data):
        raise ValueError("Incomplete panel")
    inputs.save(index / "words", data, folder)
    words = cards.vocabulary(index, folder)
    tables = seat.train(
        inputs.WORK, words, "width_modal", {len(r.opening) for r in data}, mask=False
    )
    seat.issue(tables, words, folder, "width_modal")


def observe(folder: Path, questions: Path, s: Symbols) -> None:
    """Count the requested alignments once in the training rows."""
    binary = run.build("slots/observe", inputs.WORK)
    index = inputs.index()
    wanted = (*s.first, *s.second)
    with (index / "words").open(encoding="utf-8") as f:
        numbers = {
            w: i for i, line in enumerate(f) if (w := line.rstrip("\n")) in wanted
        }
    with TemporaryDirectory(dir=folder) as name:
        temp = Path(name)
        ids = temp / "ids"
        ids.write_text(" ".join(str(numbers[w]) for w in wanted), encoding="ascii")
        path = temp / "records"
        subprocess.run([binary, index, ids, questions, path], check=True)
        path.replace(folder / "observed")


def issue(folder: Path, source: Path, s: Symbols) -> None:
    """Record one two-position answer per available method."""
    with (
        (folder / "observed").open("rb") as f,
        (folder / "elected.tsv").open("w", encoding="ascii", newline="") as out,
    ):
        grid = votes.Grid(votes.header(f))
        grid.report(folder / "geometry.tsv", s.first)
        writer = csv.writer(out, delimiter="\t", lineterminator="\n")
        for i, (row, q) in enumerate(
            zip(votes.records(f), cards.requests(source), strict=True)
        ):
            if i != row.number or i != q.number:
                raise ValueError("Misaligned observation")
            choices = votes.choose(grid, row)
            if not i:
                writer.writerow(("index", *choices))
            writer.writerow((i, *(3 * a + b for a, b in choices.values())))


def main() -> None:
    """Create the proposal ledgers separately for each presentation."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=PARTS)
    args = parser.parse_args()
    dest = ROOT / args.part
    dest.mkdir(exist_ok=True, parents=True)
    source = inputs.WORK / args.part / "2"
    if args.part == "missing":
        prepare(dest)
        source = dest
    s = candidates()
    print(s, flush=True)
    observe(dest, source / "input", s)
    issue(dest, source / "input", s)


if __name__ == "__main__":
    main()
