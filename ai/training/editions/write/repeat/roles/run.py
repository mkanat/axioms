"""Use the two positions as origins for the next word and its letters."""

from __future__ import annotations

import argparse
import subprocess
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.editions.write.repeat.cases import (
    DATA,
    TRANSFER,
    Prompt,
    cases,
    prompts,
)
from ai.training.editions.write.repeat.roles.matrix import (
    Place,
    lexical,
    train,
)
from ai.training.editions.write.repeat.roles.verify import (
    AUTHORS,
    HERE,
    OUTPUT,
    PROMPTS,
)
from ai.training.editions.write.repeat.run import ARMS as ORIGINAL
from ai.training.editions.write.repeat.run import Response, compile_program, select
from ai.training.editions.write.run import END

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.editions.write.repeat.cases import Case, Question
    from ai.training.editions.write.repeat.roles.matrix import (
        Matrix,
        Spelling,
    )
    from ai.training.editions.write.run import Direction, Seq

PILOT = "pilot"
NEW = "new"
AUTHORED = (PILOT, NEW)
SPLITS = (*AUTHORED, "dev", "test")
PRIOR = ("base", "memory", "carry", "word", "patch")
EXTRA = (
    "same",
    "other",
    "left",
    "right",
    "local",
    "adjacent",
    "direct",
    "analog",
    "pooled",
    "changed",
    "letters",
    "copy_tail",
)
ARMS = (*PRIOR, *EXTRA)


def inputs(split: str) -> Iterator[Prompt]:
    """Keep new instructions separate from the pilot."""
    if split == PILOT:
        yield from prompts()
    elif split == NEW:
        for author in AUTHORS:
            file = PROMPTS / f"{author}.tsv"
            for line in file.read_text(encoding="utf-8").splitlines():
                yield Prompt.parse(line)
    else:
        raise ValueError("Expected an authored split")


def subjects(d: Direction, split: str) -> Iterator[Case]:
    """Use the same unselected near openings for the natural passages."""
    if split in AUTHORED:
        for i, p in enumerate(inputs(split)):
            yield from p.cases(i)
    else:
        for t in cases(d, split):
            if t.kind == "near":
                yield t


def directions(split: str) -> list[Direction]:
    """Keep the two authorship studies on one pair only."""
    return [TRANSFER] if split in AUTHORED else select(split)


def compile_tools(out: Path = OUTPUT) -> tuple[Path, Path]:
    """Build the two C++20 writers with the same definitions of positions."""
    primary = compile_program(out)
    exe = out / "positions"
    with TemporaryDirectory(dir=out) as tmp:
        path = Path(tmp) / exe.name
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-Wall",
                "-Wextra",
                "-Werror",
                "-O3",
                HERE / "positions.cpp",
                "-o",
                path,
            ],
            check=True,
        )
        path.replace(exe)
    return primary, exe


class Plan(NamedTuple):
    """A request to finish the draft or a complete response."""

    prompt: str
    done: str


class Request(NamedTuple):
    """Everything the interventions can see before they decide."""

    q: Question
    prior: Response

    def finish(self, words: Seq, *, visible: bool = False) -> Plan:
        """Continue from a new Collection, optionally still visible for the first vote."""
        p = self.prior
        if p.current < 0:
            raise ValueError("No position to complete")
        source = " ".join(self.q.x)
        prefix = " ".join((*p.answer[0][: p.current], *words))
        consumed = 0 if visible else len(words)
        return Plan(
            f"{self.q.j + consumed} {p.current + consumed}\t{source}\t{prefix}\n", ""
        )

    def copy(self, words: Seq) -> Plan:
        """For comparison keep the source after the new Collection unchanged."""
        y = self.prior.answer[0][: self.prior.current]
        return Plan("", " ".join((*y, *words, *self.q.x[self.q.j + len(words) :], END)))


class Interventions:
    """Read the first rendering, two neighbors, and positions in a following word."""

    def __init__(self, table: Matrix) -> None:
        """Reuse identical letter decisions within one edition pair."""
        self.table = table
        self.forms = lru_cache(maxsize=2048)(table.spellings)

    def plans(self, request: Request) -> tuple[list[Plan], str]:
        """Emit all alternatives without reading the reference or the role label."""
        q, r = request
        choices = [Plan("", " ".join(r.answer[ORIGINAL.index(name)])) for name in PRIOR]
        x = (*q.x, END)
        b = r.answer[0]
        if r.earlier < 0 or r.current < 0:
            return choices + [choices[0]] * len(EXTRA), "-"
        other = self.table.other(x[q.j], b[r.earlier])
        if not other:
            return choices + [choices[0]] * len(EXTRA), "-"
        p = Place(x[q.j], b[r.earlier], b[r.current - 1], x[q.j + 1])
        z = self.table.pointer(p)
        left = self.table.pointer(p, "left").word
        right = self.table.pointer(p, "right").word
        forms = self.forms(p.x, z.word, p.right)
        saw = self.table.partners[p.x][p.earlier][other]
        fields = (
            *p,
            other,
            saw,
            *z,
            left,
            right,
            forms.unfiltered,
            forms.direct,
            *forms.analog,
            forms.pooled,
        )
        trace = "\t".join(map(str, fields))
        candidates = [p.earlier, other, left, right]
        choices.extend(
            self.follow(request, p, w, self.forms(p.x, w, p.right), "letters")
            for w in candidates
        )
        choices.append(request.finish((z.word,), visible=True))
        for mode in (
            "adjacent",
            "direct",
            "analog",
            "pooled",
            "changed",
            "letters",
            "copy_tail",
        ):
            choices.append(self.follow(request, p, z.word, forms, mode))
        return choices, trace

    @staticmethod
    def follow(request: Request, p: Place, z: str, f: Spelling, method: str) -> Plan:
        """Fill at most two positions, then resume ordinary writing."""
        if not lexical(p.right):
            if method == "copy_tail":
                return request.copy((z,))
            return request.finish((z,), visible=True)
        fallback = f.direct or f.analog.result
        if method == "changed" and (not fallback or fallback == p.right):
            return request.finish((z,), visible=True)
        options = {
            "adjacent": f.unfiltered,
            "direct": f.direct,
            "analog": f.analog.result,
            "pooled": f.direct or f.pooled,
            "changed": fallback,
            "letters": fallback,
            "copy_tail": fallback,
        }
        words = (z, options[method] or p.right)
        if method == "copy_tail":
            return request.copy(words)
        return request.finish(words)


def command(args: list[Path | str], data: str = "") -> str:
    """Fail if any of the alignment or writing steps fail."""
    return subprocess.run(
        args, input=data, encoding="utf-8", capture_output=True, check=True
    ).stdout


def generate(split: str, d: Direction, primary: Path, exe: Path) -> None:
    """Keep author names, verse addresses and evaluation labels out of writing."""
    source = d.folder / "train"
    folder = OUTPUT / f"{split}.{d.name}"
    folder.mkdir(parents=True, exist_ok=True)
    base = DATA / f"dev.{d.name}" / "lexical"
    questions = list(subjects(d, split))
    contents = "".join(t.q.message() for t in questions)
    (folder / "questions").write_text(contents, encoding="utf-8")
    old = command([primary, source, base], contents)
    (folder / "old").write_text(old, encoding="utf-8")
    needed = {t.q.x[t.q.j] for t in questions}
    study = Interventions(
        train(
            source.read_text(encoding="utf-8"), command([exe, source, "align"]), needed
        )
    )
    requests = []
    with (folder / "trace").open("w", encoding="utf-8") as trace:
        for t, line in zip(questions, old.splitlines(), strict=True):
            r = Response.parse(line, t)
            proposals, reason = study.plans(Request(t.q, r))
            if len(proposals) != len(ARMS):
                raise ValueError("Missing alternative")
            requests.append(proposals)
            print(reason, file=trace)
    todo = dict.fromkeys(p.prompt for group in requests for p in group if p.prompt)
    finished = command([exe, source, "finish"], "".join(todo))
    answers = dict(zip(todo, finished.splitlines(), strict=True))
    with (folder / "new").open("w", encoding="utf-8") as out:
        for group in requests:
            print(*(p.done or answers[p.prompt] for p in group), sep="\t", file=out)


def responses(d: Direction, split: str) -> Iterator[tuple[Case, Response]]:
    """Check all earlier words and the End boundary, retaining the true cursor."""
    folder = OUTPUT / f"{split}.{d.name}"
    with (
        (folder / "questions").open(encoding="utf-8") as questions,
        (folder / "old").open(encoding="utf-8") as original,
        (folder / "new").open(encoding="utf-8") as outputs,
    ):
        for t, question, line, row in zip(
            subjects(d, split), questions, original, outputs, strict=True
        ):
            if t.q.message() != question:
                raise ValueError("Different question")
            r = Response.parse(line, t)
            values = tuple(tuple(y.split()) for y in row.rstrip("\n").split("\t"))
            if len(values) != len(ARMS):
                raise ValueError("Wrong number of attempts")
            if any(
                values[i] != r.answer[ORIGINAL.index(k)] for i, k in enumerate(PRIOR)
            ):
                raise ValueError("Changed a control")
            for a in values:
                if a[-1] != END or END in a[:-1]:
                    raise ValueError("Missing or duplicate End")
                if r.current < 0:
                    if a != values[0]:
                        raise ValueError("Acted on an unavailable position")
                elif a[: r.current] != values[0][: r.current]:
                    raise ValueError("Changed the opening")
            yield t, r._replace(answer=values)


def run(parts: list[str]) -> None:
    """Run requested comparisons with separate evidence for each direction."""
    primary, exe = compile_tools()
    for split in parts:
        for d in directions(split):
            generate(split, d, primary, exe)
            print(split, d.name, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parts", nargs="+", choices=SPLITS)
    run(parser.parse_args().parts)
