"""Split a unit or join two by supplying an observed change of interval."""

from __future__ import annotations

import argparse
import hashlib
from itertools import chain
from typing import TYPE_CHECKING

from ai.training.simple.shapes.align import Move
from ai.training.simple.shapes.ballot import Bank, Site
from ai.training.simple.shapes.extend import sites
from ai.training.simple.shapes.observe import load
from ai.training.simple.shapes.rows import (
    ARTICLES,
    HERE,
    SIMPLE,
    TASKS,
    WORK,
    articles,
    projects,
    supplied,
)

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

    from ai.training.simple.shapes.ballot import Candidates
    from ai.training.simple.shapes.observe import Material
    from ai.training.simple.shapes.rows import Query, Words

ROLES = (
    "keep",
    "middle",
    "frequent",
    "longest",
    "prior",
    "later",
    "neighbors",
    "mirror",
    "fixed",
    "mark",
    "across",
    "joint",
    "both",
    "group",
    "reverse",
    "cycle",
    "extend",
    "new",
    "extend_both",
    "repeated",
    "substantial",
    "independent",
    "safe",
    "guarded",
    "more_repeated",
    "more_substantial",
    "more_independent",
    "more_safe",
    "more_guarded",
)
type Answers = dict[str, Move | None]


def visible(move: Move | None, text: Words) -> Words:
    """Leave the supplied row as it stands on abstention."""
    return text if move is None else move.apply(text)


def middle(text: Words, end: str, *, split: bool) -> Move:
    """Insert a mark at the halfway position or remove the observed mark."""
    i = len(text) // 2 if split else text.index(end)
    return Move(i, i, (end,)) if split else Move(i, i + 1, ())


def nominate(c: Candidates, text: Words, method: str) -> Move | None:
    """Use the longest observed interval if there is no agreement outside it."""
    ordered = c.ordered(method)
    return ordered[0] if ordered else c.longest(len(text))


def reversible(text: Words, options: list[Move], back: Bank) -> Move | None:
    """Check for an exact inverse when applying the opposite decision to the new row."""
    for move in options[:4]:
        proposal = move.apply(text)
        if visible(back.pick(proposal), proposal) == text:
            return move
    return None


def limits(row: Words, c: Candidates, data: Material, prefix: str = "") -> Answers:
    """Compare article, width and explicit spelling restrictions on the same proposals."""

    def vocabulary(text: Words) -> set[str]:
        return {w for w in text if w.isalpha() and w not in data.frequent}

    old = vocabulary(row)
    out: Answers = {
        prefix + label: None
        for label in ("repeated", "substantial", "independent", "safe", "guarded")
    }
    for m in reversed(c.ordered()):
        vote = c.votes[m]
        if vote.total >= 2:
            out[prefix + "repeated"] = m
            if vote.both:
                out[prefix + "independent"] = m
        if vote.both and vote.best[1] >= 4:
            out[prefix + "substantial"] = m
        if old == vocabulary(m.apply(row)):
            out[prefix + "safe"] = m
            if vote.total >= 2 and vote.both:
                out[prefix + "guarded"] = m
    return out


def project(row: Words, first: Bank, back: Bank, data: Material) -> Answers:
    """Write from observed pairs. The decision can use the complete supplied side."""
    c = first.compare(row)
    options = c.ordered()
    chosen = options[0] if options else c.longest(len(row))
    answers: Answers = {
        "keep": None,
        "middle": middle(row, first.end, split=first.split),
        "frequent": c.frequent(len(row)),
        "longest": c.longest(len(row)),
        "joint": chosen,
        "mirror": nominate(first.compare(row, mirror=True), row, "joint"),
    }
    for method in ("prior", "later", "neighbors", "across"):
        answers[method] = nominate(c, row, method)
    answers["both"] = next((m for m in options if c.votes[m].both), None)
    answers["group"] = next((m for m in options if len(c.votes[m].both) >= 2), None)
    answers["cycle"] = reversible(row, options, back)
    answers["reverse"] = answers["cycle"] or chosen
    answers["fixed"] = first.fallback(row, chosen) if chosen is not None else None
    insert = (first.end,) if first.split else ()
    answers["mark"] = (
        Move(chosen.first, chosen.stop, insert) if chosen is not None else None
    )
    answers.update(limits(row, c, data))
    return answers


def direct(data: Material, *, split: bool) -> Iterator[Site]:
    """Use the unambiguous paired observations."""
    for row in data.rows:
        yield Site.from_row(row, split=split)


class Writer:
    """Keep direct exchanges separate from further observations made by realignment."""

    def __init__(self, data: Material, folder: Path, *, split: bool) -> None:
        """Make every comparison use the same boundary mark and positions."""
        end = data.end
        additional = tuple(sites(folder / "extended.tsv", split=split))
        originals = tuple(direct(data, split=split))
        self.data = data
        self.end = end
        self.split = split
        self.initial = Bank(originals, end, split=split)
        self.back = Bank(direct(data, split=not split), end, split=not split)
        self.extension = Bank(chain(originals, additional), end, split=split)
        self.additional = Bank(additional, end, split=split)

    def write(self, text: Words) -> Answers:
        """Ask every writer for a specific edit, before comparing any outcomes."""
        if text.count(self.end) != int(not self.split):
            raise ValueError("Invalid supplied boundary")
        answers = project(text, self.initial, self.back, self.data)
        extra = self.extension.compare(text)
        answers["extend"] = nominate(extra, text, "joint")
        answers["new"] = self.additional.pick(text)
        answers["extend_both"] = next(
            (m for m in extra.ordered() if extra.votes[m].both), None
        )
        answers.update(limits(text, extra, self.data, "more_"))
        if set(answers) != set(ROLES):
            raise ValueError("Incomplete comparison")
        for move in answers.values():
            if move is not None and move.apply(text).count(self.end) != int(self.split):
                raise ValueError(f"Unsuccessful movement {move}")
        return answers


def compact(m: Move | None) -> str:
    """Use a dash to distinguish abstention from an empty insertion."""
    return "-" if m is None else " ".join((str(m.first), str(m.stop), *m.insert))


def movement(printed: str) -> Move | None:
    """Recover the exact cut and any proposed words."""
    if printed == "-":
        return None
    first, stop, *words = printed.split()
    return Move(int(first), int(stop), tuple(words))


def inputs(part: str, task: str, end: str) -> Iterator[Query]:
    """Open only the supplied side, independently of the presence of a reference."""
    if part == "prompts":
        split = task == "split"
        return supplied(projects(HERE / "prompts", split=split), end, split=split)
    return articles(SIMPLE, part, task, end)


def publish(writer: Writer, questions: Iterable[Query], path: Path) -> str:
    """Write one decision per request in source order."""
    with path.open("w", encoding="utf-8") as f:
        print("page", "text", *ROLES, sep="\t", file=f)
        for key, text in questions:
            answers = writer.write(text)
            print(
                key,
                " ".join(text),
                *(compact(answers[k]) for k in ROLES),
                sep="\t",
                file=f,
            )
    with path.open("rb") as binary:
        return hashlib.file_digest(binary, "sha256").hexdigest()


def run(part: str) -> None:
    """Save both sets of decisions before evaluating the relationship between them."""
    data = load()
    folder = WORK / part
    folder.mkdir(parents=True, exist_ok=True)
    records: list[str] = []
    for split in (True, False):
        writer = Writer(data, WORK, split=split)
        tasks = TASKS[:2] if part == "prompts" else TASKS
        for task in tasks:
            if task.startswith("split") != split:
                continue
            out = folder / f"{task}.answers.tsv"
            result = publish(writer, inputs(part, task, writer.end), out)
            line = f"{result}  {out}"
            print(line, flush=True)
            records.append(line)
    (folder / "outputs.sha256").write_text("\n".join(records) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=(*ARTICLES, "prompts"))
    run(parser.parse_args().part)
