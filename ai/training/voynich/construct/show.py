"""Try a construction and inspect the training witnesses without downloading English."""

from __future__ import annotations

import argparse
from itertools import islice, pairwise
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.continuation.matrix import Matrix as Continuation
from ai.training.ordering.run import audit
from ai.training.voynich.grammar import pieces

from .data import END, PANELS, SOURCE, START, WORK, Text, cuts, divide, lines, windows
from .divisions import Grammar, Inventory, strongest
from .existing_order import Projection, solver
from .joins import Grid, propose, triples
from .score import frozen

if TYPE_CHECKING:
    from .data import Line, Lists, Ranking, Records


class Reader:
    """An explanation can only cite training loci."""

    def __init__(self, records: Records) -> None:
        """Build observations before accepting any question."""
        self.records = records
        self.text = Text(lines(records))
        self.forms = Grid(self.text.forms)
        self.where: dict[Line, str] = {}
        for rec in records:
            for k in (1, 2):
                for span in windows(rec.line, k):
                    self.where.setdefault(span, rec.name)

    def quote(self, seq: Line) -> str:
        """Show the first actual instance of an interval."""
        return f"{' '.join(seq)} ({self.where[seq]})"

    def spelling(self, w: str, ranked: Ranking) -> None:
        """Show one concrete rectangle for a maximal cut."""
        if w in self.text.words:
            print(self.quote((w,)), self.text.words[w], "occurrences")
            return
        rank = next((i for i, (_, s) in enumerate(ranked, 1) if w == s), None)
        print(
            w,
            "unobserved, strict rank",
            rank or "outside list",
            "all positions",
            self.text.fits_word(w),
            "local triples",
            self.text.fits_triples(w),
        )
        options = [
            (self.forms.witness(x, y), x, y)
            for x, y in cuts(w)
            if len(self.forms.next.get(x, ())) >= 2
            and len(self.forms.prev.get(y, ())) >= 2
        ]
        if not options:
            return
        links, left, right = max(options, key=lambda item: len(item[0]))
        if rank and len(links) != ranked[rank - 1][0]:
            raise ValueError("Derivation disagrees with the frozen list")
        if links:
            a, b = links[0]
            print(f"  {left} + {right} from {len(links)} different inner joins")
            print(f"  {left}+{b}, {a}+{b}, {a}+{right}")
            print(" ", *(self.quote((s,)) for s in (left + b, a + b, a + right)))

    def phrase(self, row: Line, lists: Lists, phrases: Lists) -> None:
        """Recover a construction applying the same operation to words."""
        for x, y in pairwise(row):
            if (x, y) in self.text.pairs:
                print(self.quote((x, y)), self.text.pairs[(x, y)], "occurrences")
                continue
            rank = next(
                (i for i, (_, s) in enumerate(lists["both"], 1) if s == f"{x} {y}"),
                None,
            )
            links = Grid(self.text.pairs).witness(x, y)
            print(
                x,
                y,
                "unobserved, pair rank",
                rank or "outside list",
                len(links),
                "inner joins",
            )
            if links:
                a, b = next(
                    (
                        (a, b)
                        for a, b in links
                        if a.isalpha() and b.isalpha() and len({a, b, x, y}) == 4
                    ),
                    links[0],
                )
                print(" ", *(self.quote(edge) for edge in ((x, b), (a, b), (a, y))))
        if row in self.text.triples:
            print("Triple already observed")
            return
        key = f"{sum(edge not in self.text.pairs for edge in pairwise(row))}-overlap"
        rank = next(
            (i for i, (_, s) in enumerate(phrases[key], 1) if s == " ".join(row)), None
        )
        print("Triple", key, "rank", rank or "outside list")

    def boundary(self, x: str, y: str) -> str:
        """Identify a witness for the signs used on opposite sides of a gap."""
        column = Projection(self.text.rows).roles.two
        key = column.key(x, y)
        total = column.seen[key]
        if not total:
            return "unobserved boundary"
        for rec in self.records:
            for a, b in pairwise((START, *rec.line, END)):
                if column.key(a, b) == key:
                    return f"{key[0]} | {key[1]} occurs {total} times, including {a} {b} ({rec.name})"
        raise ValueError("Missing boundary witness")

    def split(self, s: str, ranked: Ranking, budget: int, count: int | None) -> Line:
        """Score all divisions of the supplied signs. Print a representative of any tie."""
        lexicon = Inventory(set(self.text.words) | {w for _, w in ranked[:budget]})
        paths = Grammar(self.text).solve(lexicon.graph(pieces(s)), "any")
        print(s)
        print(
            f"{sum(p.total for p in paths.values()):,} divisions at {len(paths)} lengths"
        )
        if count is None:
            best = strongest(paths)
        elif count in paths:
            best = paths[count]
        else:
            print(f"No division into {count} words")
            return ()
        if not best.tied:
            print("No division")
            return ()
        print(
            "Unique best division"
            if best.tied == 1
            else f"{best.tied} top divisions, showing one"
        )
        print(" ".join(best.sample))
        for w in dict.fromkeys(best.sample):
            if w not in self.text.words:
                self.spelling(w, ranked)
        return best.sample


def order(training: Text, bag: Line) -> None:
    """Use order masks from the English solver and the projected positions."""
    bag = tuple(sorted(bag))
    if not 2 <= len(bag) <= 8:
        raise ValueError("Supply two through eight space-delimited words")
    _, observed = audit(training.rows, {bag})
    space = solver(len(bag))
    mask = Projection(training.rows).compare(space, bag, observed)["parts2"]
    for line in islice(space.display(bag, mask), 5):
        print(" ".join(line))
    n = space.credit(bag, bag, mask)[2]
    print("Unique best order" if n == 1 else f"{n} top orders, showing at most five")


def continuation(training: Text, prefix: Line) -> None:
    """Reuse continuation.matrix on a complete prefix of any length."""
    matrix = Continuation(training.rows)
    options = matrix.choices(prefix)
    if not options:
        print("No observed placement for the last word")
        return
    for name, possible in options.items():
        print(
            name,
            len(possible),
            "choice" if len(possible) == 1 else "choices",
            *(w or "End" for w in possible[:10]),
        )
    first = options["repeated"][0]
    distance = matrix.distances(prefix, first)["origins"]
    words = matrix.bounded(prefix, first, distance)["pair"]
    print("One continuation", *(words or ("End",)))


def main() -> None:
    """Supply a held-out locator or give a question directly."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=SOURCE)
    parser.add_argument("--panel", choices=PANELS, default="s3")
    parser.add_argument("--work", type=Path, default=WORK)
    parser.add_argument("--budget", type=int, choices=(0, 1000, 10000), default=10000)
    parser.add_argument(
        "--count", type=int, help="give an exact number of words for division"
    )
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--locus", help="erase the spaces at this held-out locus")
    mode.add_argument("--divide", help="an EVA string with no spaces")
    mode.add_argument("--word")
    mode.add_argument("--triple", nargs=3)
    mode.add_argument("--boundary", nargs=2)
    mode.add_argument("--order", nargs="+")
    mode.add_argument("--prefix", nargs="+")
    args = parser.parse_args()
    train, held = divide(args.source, args.panel)
    reader = Reader(train)
    print("Panel", args.panel, "with", len(train), "training loci")
    if args.order:
        order(reader.text, tuple(args.order))
    elif args.prefix:
        continuation(reader.text, tuple(args.prefix))
    elif args.boundary:
        print(reader.boundary(*args.boundary))
    else:
        construct(args, reader, held, parser)


def construct(
    args: argparse.Namespace,
    reader: Reader,
    held: Records,
    parser: argparse.ArgumentParser,
) -> None:
    """Use the frozen constructions, or regenerate just the requested level."""
    found = (args.work / f"{args.panel}.tsv").exists()
    saved = frozen(args.work, args.panel) if found else {}
    if args.triple:
        links = saved.get("pair") or propose(
            reader.text, Grid(reader.text.pairs), spelling=False
        )
        phrases = saved.get("triple") or triples(reader.text, links["both"])
        reader.phrase(tuple(args.triple), links, phrases)
        return
    words = saved.get("word") or propose(reader.text, reader.forms, spelling=True)
    ranked = words["strict"]
    if args.word:
        reader.spelling(args.word, ranked)
        return
    target = next(
        (r for r in held if r.name.split(",")[0] == args.locus or r.name == args.locus),
        None,
    )
    if args.locus and not target:
        parser.error("Choose a held-out locus of this panel")
    s = "".join(target.line) if target else args.divide
    if not s or any(c.isspace() for c in s):
        parser.error("Use a nonempty EVA string with no word spaces")
    output = reader.split(s, ranked, args.budget, args.count)
    if target:
        print("Transcription", target.name, " ".join(target.line))
        print("Displayed division agrees", output == target.line)


if __name__ == "__main__":
    main()
