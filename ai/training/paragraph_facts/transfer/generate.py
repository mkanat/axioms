"""Continue one article subject in a naturally recurring two-event sentence."""

from __future__ import annotations

import argparse
import json
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import Articles
from ai.training.corpus.encyclopedia import tokenize
from ai.training.paragraph_facts.learn import roster
from ai.training.paragraph_facts.run import FORMS, lookup, replacements
from ai.training.paragraph_facts.transfer.clauses import leaders
from ai.training.paragraph_facts.transfer.discover import FOLDER, rules, subjects
from ai.training.paragraph_facts.transfer.extend import (
    TARGET,
    Completion,
    Discovery,
    predict,
)
from ai.training.paragraph_facts.write import Name, Offer

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.paragraph_facts.write import Link, Rules

PANELS = ("title", "baseball")
SENTENCES = (
    "both",
    TARGET,
    "clause_next_strict",
    "clause1_expand",
    "prompt_next_expand",
    "lead_" + TARGET,
)


def panel(kind: str) -> dict[str, str]:
    """Read only subject strings from the register or the earlier panel."""
    if kind == "title":
        return roster(kind)
    if kind == "baseball":
        return subjects()
    raise ValueError("Unknown panel")


def path(kind: str) -> Path:
    """Keep cities and years entirely separate from the external keys."""
    return FOLDER / f"write-{kind}.jsonl"


class Frame(NamedTuple):
    """One two-event sentence and the links obtained from its first cue."""

    text: str
    first: Link
    second: Link

    @classmethod
    def load(cls, observed: Rules) -> Frame:
        """Require the same event links with and without a named city request."""
        shape = leaders()["01"][0]
        opening = shape.partition("{name0}")[0]
        clue = tokenize(opening.replace("{subject}", "")).split()
        a = observed.link(clue)
        if not a:
            raise ValueError("First position not established")
        b = observed.link([a.opposite])
        if not b or b.cue.side == a.cue.side:
            raise ValueError("Second position not established")
        for link, form in zip((a, b), FORMS[:2], strict=True):
            if observed.link(tokenize(form.format("")).split()) != link:
                raise ValueError("The longer opening gives different positions")
        return cls(shape, a, b)


class Response(NamedTuple):
    """Generate a prefix up to the first missing piece of information."""

    text: str
    complete: bool


def write(
    shape: str, title: str, answers: tuple[Completion, Completion], method: str
) -> Response:
    """Use a whole name or year at each aligned occurrence."""
    a, b = answers
    replacements = {
        "{subject}": tokenize(title),
        "{name0}": a.name(method),
        "{name1}": b.name(method),
        "{year0}": a.year(method),
        "{year1}": b.year(method),
    }
    pieces: list[str] = []
    for token in shape.split():
        item = replacements.get(token, token)
        if not item:
            return Response(" ".join(pieces), complete=False)
        pieces.append(item)
    return Response(" ".join(pieces), complete=True)


class Record(NamedTuple):
    """One person and all the independently selected continuations."""

    code: str
    title: str
    page: str
    alternative: str
    pair: tuple[Completion, Completion]
    written: dict[str, Response]


def generate(people: dict[str, str], frame: Frame) -> Iterator[Record]:
    """Hold the person, opening and body evidence fixed within each comparison."""
    books = Articles("train")
    memory = Discovery.load()
    pages = lookup(books, people)
    others = replacements(pages) if len(pages) > 1 else {}
    print(len(pages), "matched of", len(people), flush=True)
    for code, title in people.items():
        page = pages.get(code)
        swapped = pages.get(others.get(code, ""))
        rows = tuple(books.paragraphs(page)) if page else ()
        alt = tuple(books.paragraphs(swapped)) if swapped else ()
        a = predict(rows, alt, frame.first, memory)
        b = predict(rows, alt, frame.second, memory)
        written = {key: write(frame.text, title, (a, b), key) for key in SENTENCES}
        yield Record(
            code,
            title,
            page.page if page else "",
            swapped.page if swapped else "",
            (a, b),
            written,
        )


def completion(
    dates: dict[str, str],
    items: dict[
        str, tuple[tuple[str, int, int, int, int, str], int | None, int | None] | None
    ],
) -> Completion:
    """Restore a stored continuation, preserving every occurrence's coordinates."""
    choices = {
        m: Offer(Name(*item[0]), item[1], item[2]) if item else None
        for m, item in items.items()
    }
    return Completion(dates, choices)


def predictions(kind: str) -> Iterator[Record]:
    """Recheck question identity and that generated text used exactly the saved slots."""
    shape = leaders()["01"][0]
    with path(kind).open(encoding="utf-8") as stream:
        for (code, title), line in zip(panel(kind).items(), stream, strict=True):
            k, t, p, alt, (a, b), texts = json.loads(line)
            if (code, title) != (k, t):
                raise ValueError("Unexpected question")
            pair = completion(*a), completion(*b)
            written = {m: Response(*v) for m, v in texts.items()}
            if written != {m: write(shape, title, pair, m) for m in SENTENCES}:
                raise ValueError("Changed continuation")
            yield Record(code, title, p, alt, pair, written)


def main() -> None:
    """Run one supplied subject or the entire panel without reading any answer keys."""
    parser = argparse.ArgumentParser(description=__doc__)
    command = parser.add_mutually_exclusive_group(required=True)
    command.add_argument("--panel", choices=PANELS)
    command.add_argument("--title")
    args = parser.parse_args()
    frame = Frame.load(rules())
    print(frame)
    if args.title:
        rec = next(generate({"example": args.title}, frame))
        print("page", rec.page or "absent")
        for method, out in rec.written.items():
            print(method, out)
            for x in rec.pair:
                print(x.choices.get(method))
    else:
        with path(args.panel).open("w", encoding="utf-8") as target:
            for i, record in enumerate(generate(panel(args.panel), frame), 1):
                print(
                    json.dumps(record, ensure_ascii=False, separators=(",", ":")),
                    file=target,
                )
                if i % 1000 == 0:
                    print(i, flush=True)


if __name__ == "__main__":
    main()
