"""Write continuations or introductions from the paired rows, optionally on a tiny example."""

from __future__ import annotations

import argparse
import contextlib
import io
import subprocess
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.encyclopedia import tokenize
from ai.training.descriptions.expand import (
    cards,
    draft,
    inputs,
    ledger,
    longer,
    run,
    seat,
    walk,
)
from ai.training.descriptions.expand.occupied import learn
from ai.training.descriptions.write import encode
from ai.training.descriptions.write import run as reverse

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.descriptions.expand.inputs import Words

DEFAULTS = (
    ("Mira Penn", "engraver from the south", True),
    ("Mira Penn", "an engraver from the south", True),
    ("Cedar Vale is a village near the", "village near the indigo river", False),
    (
        "Cedar Vale is a village near the indigo river . The",
        "village near the indigo river",
        False,
    ),
)


class Example(NamedTuple):
    """Indicate whether the entire supplied opening is a name."""

    row: inputs.Request
    name: bool


def example(i: int, text: str, short: str, *, name: bool) -> Example:
    """Use exactly the tokenization of the corpus."""
    d = tuple(tokenize(short).casefold().split())
    p = tuple(tokenize(text).casefold().split())
    if not d or (name and not p):
        raise ValueError(
            "Give at least one description word and a nonempty name when requested"
        )
    return Example(inputs.Request(str(i), d, p), name)


def tiny(root: Path) -> Path:
    """Create a disposable paired corpus from the included original examples."""
    index = root / "index"
    index.mkdir()
    rows = []
    for line in (inputs.HERE / "small.tsv").read_text(encoding="utf-8").splitlines():
        d, p = line.split("\t")
        rows.append((tokenize(p), tokenize(d)))
    encode.encode(index, rows)
    subprocess.run(
        [reverse.command("sites", root), index], check=True, stdout=subprocess.DEVNULL
    )
    omit = root / "omit"
    omit.write_bytes(b"")
    subprocess.run(
        [run.build("seams", root), index, root / "closed", root / "broad", omit],
        check=True,
        stdout=subprocess.DEVNULL,
    )
    return index


def small_table(root: Path, words: list[str]) -> dict[tuple[int, str], learn.Table]:
    """Count distinct first Masses in the small example using the same admission check."""
    votes: Counter[tuple[int, str, Words]] = Counter()
    heads: dict[tuple[int, str, Words], set[int]] = defaultdict(set)
    first = {}
    for site in seat.read(root / "broad"):
        key = site.name, words[site.seat.right], tuple(words[v] for v in site.seat.left)
        first.setdefault(key, site.page)
        votes[key] += 1
        heads[key].add(site.topic[0])
    data: dict[tuple[int, str], learn.Table] = defaultdict(dict)
    for group, n in votes.items():
        width, r, c = group
        if len(heads[group]) >= 3:
            data[(width, r)][c] = learn.Evidence(n, first[group])
    return data


def sections(
    query: cards.Prompt,
    row: ledger.Decisions,
    words: list[str],
    training: longer.Rebuild,
    limit: int,
) -> Iterator[str]:
    """Display three single-witness paths through the remaining positions."""
    for rule in ("plain", "aligned", "reciprocal"):
        choice = row.proposals[rule]
        if choice.donor == ledger.MISSING:
            yield f"  {rule}  [pass]"
            continue
        evidence = draft.Trace(*choice[:13])
        article = training.material(query.description, evidence)
        tokens = article[choice.cut : choice.cut + limit]
        end = "End" if len(tokens) < limit else "limit"
        ids = f"article {choice.donor} after {choice.cut}"
        yield f"  {rule}  {' '.join(words[w] for w in tokens)}  [{end}, {ids}]"


def statements(
    given: inputs.Request,
    q: cards.Prompt,
    words: list[str],
    tables: dict[int, seat.Endings],
    places: dict[tuple[int, str], learn.Table],
) -> Iterator[str]:
    """Ask for an explicit name boundary only if the training rows support it."""
    n = len(q.prefix)
    if n not in tables:
        yield "  [No supported connector at this name length]"
        return
    elected, _ = tables[n].choose(q.description, given.description[0])
    c = elected["both"]
    right = words[c.right]
    graph = learn.Occupants(places.get((n, right), {}))
    links = graph.propose(tuple(words[w] for w in c.left), given.description)
    for key in ("both", "occupied"):
        full = (*given.opening, *links[key], *given.description, right)
        yield f"  {key}  {' '.join(full)}"


def display(
    examples: list[Example],
    folder: Path,
    *,
    small: bool,
    limit: int,
    again: bool = False,
) -> Iterator[str]:
    """Keep all input, output and helper programs in a temporary folder."""
    root = folder if small else inputs.WORK
    with contextlib.redirect_stdout(io.StringIO()):
        index = tiny(folder) if small else inputs.index()
        inputs.save(index / "words", [sample.row for sample in examples], folder)
    subprocess.run(
        [
            run.build("write", folder),
            index,
            folder / "input",
            folder / "out",
            "kept",
            "1024",
        ],
        check=True,
        stdout=subprocess.DEVNULL,
    )
    repeated = walk.compose(index, folder) if again else None
    words = cards.vocabulary(index, folder)
    indexer = longer.Rebuild(index)
    widths = {len(e.row.opening) for e in examples if e.name}
    places = (small_table(root, words) if small else learn.read()) if widths else {}
    widths.intersection_update(
        n for (n, _), data in places.items() if any(len(c) == 2 for c in data)
    )
    tables = (
        seat.train(root, words, "width_modal", widths, mask=False) if widths else {}
    )
    prompts = cards.requests(folder / "input")
    proposals = ledger.read(folder / "out")
    for (given, explicit), q, decisions in zip(
        examples, prompts, proposals, strict=True
    ):
        yield f"Description  {' '.join(given.description)}"
        opening = " ".join(given.opening) or "[Start]"
        yield f"Opening      {opening}"
        if explicit:
            yield from statements(given, q, words, tables, places)
        yield from sections(q, decisions, words, indexer, limit)
        if repeated is not None:
            section = next(repeated)
            indexer.check(section, q, decisions)
            yield from walk.steps(section, q, words, indexer, limit)
        yield ""
    if repeated is not None and next(repeated, None):
        raise ValueError("Unused repeated question")


def main() -> None:
    """Run the frozen writers on one question or on the four included examples."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--small", action="store_true", help="Use the included fictional examples"
    )
    parser.add_argument("--description")
    parser.add_argument(
        "--again",
        action="store_true",
        help="Also show a new decision every six positions",
    )
    opening = parser.add_mutually_exclusive_group()
    opening.add_argument("--name")
    opening.add_argument("--opening")
    parser.add_argument("--limit", type=int, choices=(6, 12, 24, 36), default=12)
    args = parser.parse_args()
    if args.description is None:
        if args.opening is not None or args.name is not None:
            parser.error("Give a description with the opening")
        examples = [example(i, a, b, name=c) for i, (a, b, c) in enumerate(DEFAULTS)]
    else:
        examples = [
            example(
                0,
                args.name or args.opening or "",
                args.description,
                name=args.name is not None,
            )
        ]
    if not args.small and not (inputs.index() / "words").exists():
        parser.error("Prepare the shared training index or use --small")
    inputs.WORK.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=inputs.WORK) as name:
        for line in display(
            examples, Path(name), small=args.small, limit=args.limit, again=args.again
        ):
            print(line)


if __name__ == "__main__":
    main()
