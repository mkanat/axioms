"""Write a short description and locate the positions that changed."""

from __future__ import annotations

import argparse
import io
import subprocess
import sys
from contextlib import contextmanager, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.descriptions.lookup import Descriptions, Introductions
from ai.training.corpus.encyclopedia import tokenize
from ai.training.descriptions.write.breadth.selection import methods
from ai.training.descriptions.write.channel import Reader
from ai.training.descriptions.write.encode import HERE, encode, root
from ai.training.descriptions.write.moves import parse, splice
from ai.training.descriptions.write.run import command, request

if TYPE_CHECKING:
    from collections.abc import Generator

    from ai.training.descriptions.write.moves import Source

DEFAULTS = {
    "primary": ("shared", "repeated"),
    "breadth": ("selected_raw", "selected"),
    "again": ("initial", "repeat", "helper", "weak"),
    "direction": ("whole", "left", "right", "parallel"),
    "combine": ("selected", "repair", "joined", "formed", "exclusive"),
}


class Choice(NamedTuple):
    """Spelled answer, terminal decision and the supporting short-row ordinal."""

    donor: int
    state: str
    text: str


def rows(source: Path) -> list[tuple[str, str]]:
    """Take one paragraph and one description per line, separated by a tab."""
    pairs: list[tuple[str, str]] = []
    with source.open(encoding="utf-8") as f:
        for i, row in enumerate(f, 1):
            text, short = (tokenize(t) for t in row.rstrip("\n").split("\t"))
            if not text or not short:
                raise ValueError(f"Missing row in pair {i}")
            pairs.append((text, short))
    if not pairs:
        raise ValueError("Training needs a nonempty file")
    return pairs


@contextmanager
def prepared(
    training: Path | None, *, pilot: bool
) -> Generator[tuple[Path, list[tuple[str, str]]], None, None]:
    """Build a private local index if the caller supplies a file."""
    if training is None:
        yield root(pilot=pilot), []
        return
    with TemporaryDirectory() as temp:
        folder = Path(temp)
        idx = folder / "index"
        idx.mkdir()
        pairs = rows(training)
        with redirect_stdout(io.StringIO()):
            encode(idx, pairs)
        subprocess.run(
            [command("sites", folder), idx], stdout=subprocess.DEVNULL, check=True
        )
        yield folder, pairs


def read(
    base: Path, paragraph: str, prefix: str
) -> tuple[dict[str, Choice], dict[int, Source]]:
    """Collect answers and supporting pages without supplying any target data."""
    with TemporaryDirectory() as temporary:
        packet = subprocess.check_output(
            [command("make", base), base / "index", temporary, "query", "live", "1"],
            input=request(0, paragraph, prefix).casefold(),
            text=True,
            encoding="utf-8",
        )
        trace = Path(temporary) / "query.evidence.tsv"
        sources = {}
        for line in trace.read_text(encoding="utf-8").splitlines():
            s = parse(line)
            sources[s.page] = s
    results = {}
    for line in packet.splitlines():
        method, page, _, _, state, text = line.split("\t")
        results[method] = Choice(int(page), state, text)
    return results, sources


def additional(
    base: Path,
    paragraph: str,
    prefix: str,
    study: str,
) -> dict[str, Choice]:
    """Ask a follow-up the identical question without supplying any target row."""
    with Reader(base, study) as reader:
        response = reader.ask(tokenize(paragraph), tokenize(prefix))
    result = {name: Choice(*answer) for name, answer in response.proposals.items()}
    if study == "breadth":
        aliases = methods("prefix" if tokenize(prefix) else "blank")
        for name, rule in aliases.items():
            result[name] = result[rule]
    return result


def source_rows(page: int, custom: list[tuple[str, str]]) -> tuple[str, str]:
    """Lookup of English spellings for provenance happens after writing."""
    if custom:
        return custom[page]
    with Introductions("train") as p, Descriptions("train") as d:
        return p.text(page), d.text(page)


def explain(source: Source, paragraph: str, pair: tuple[str, str]) -> list[str]:
    """Display both ends of every candidate transfer in the winning donor."""
    visible = tokenize(paragraph).split()
    prior, short = pair
    out = [f"Training row {source.page} has description {short!r}."]
    span = " ".join(visible[source.visible : source.visible + source.width])
    out.append(
        f"Matched {span!r} at paragraph positions {source.visible} and {source.prior}."
    )
    for m in source.moves:
        y = " ".join(prior.split()[m.y : m.y + m.v])
        x = " ".join(visible[m.x : m.x + m.w])
        out.append(
            f"Move {x!r} from {m.x} in place of {y!r} at {m.d} in the short row. The training paragraph has {y!r} at {m.y}."
        )
    return out


def evidence(
    proposal: Choice,
    sources: dict[int, Source],
    custom: list[tuple[str, str]],
    paragraph: str,
    prefix: str,
) -> list[str]:
    """Check that a row really supplied the answer, including any given prefix."""
    page = proposal.donor
    if page in sources and sources[page].width == next(iter(sources.values())).width:
        pair = source_rows(page, custom)
        old = tuple(pair[1].casefold().split())
        new = tuple(tokenize(paragraph).casefold().split())
        full = tuple(tokenize(prefix).casefold().split() + proposal.text.split())
        if proposal.state == "end" and splice(old, new, sources[page].moves) == full:
            return explain(sources[page], paragraph, pair)
    return ["The repeated rule used the literal fallback."]


def main() -> None:
    """Use a prepared training index, an invented example or the user's own text."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paragraph")
    parser.add_argument("--prefix", default="")
    parser.add_argument("--study", choices=tuple(DEFAULTS), default="primary")
    parser.add_argument("--rule", action="append")
    parser.add_argument(
        "--trace", action="store_true", help="show the donor used by repeated"
    )
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "--training",
        type=Path,
        help="UTF-8 paragraph and description pairs separated by a tab",
    )
    group.add_argument(
        "--example", action="store_true", help="use the small invented English example"
    )
    group.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.study in {"direction", "again", "combine"} and tokenize(args.prefix):
        parser.error("Use a blank opening with this study")
    if args.study != "primary" and args.trace:
        parser.error("Use --trace with the primary repeated rule")
    training = HERE / "examples.tsv" if args.example else args.training
    with prepared(training, pilot=args.pilot) as (base, custom):
        sources: dict[int, Source] = {}
        if args.study == "primary":
            answers, sources = read(base, args.paragraph, args.prefix)
        else:
            answers = additional(base, args.paragraph, args.prefix, args.study)
        for rule in args.rule or DEFAULTS[args.study]:
            if rule not in answers:
                parser.error(f"Available here are {', '.join(answers)}")
            result = answers[rule]
            words = [w for w in (result.text, f"<{result.state}>") if w]
            print(rule, " ".join(words), sep="\t")
        if args.trace:
            for line in evidence(
                answers["repeated"], sources, custom, args.paragraph, args.prefix
            ):
                print(line, file=sys.stderr)


if __name__ == "__main__":
    main()
