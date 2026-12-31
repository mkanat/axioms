"""Write independently when the same immediate words can serve different purposes."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING, NamedTuple

from ai.training.editions.write.repeat.cases import DATA as EARLIER
from ai.training.editions.write.repeat.cases import TRANSFER
from ai.training.editions.write.repeat.roles.matrix import Place, train
from ai.training.editions.write.repeat.roles.run import ARMS as PRIOR
from ai.training.editions.write.repeat.roles.run import (
    NEW,
    Interventions,
    Request,
    command,
    compile_tools,
    inputs,
)
from ai.training.editions.write.repeat.roles.twins.columns import (
    METHODS,
    Table,
    visible,
)
from ai.training.editions.write.repeat.roles.twins.verify import AUTHORS, DATA, pairs
from ai.training.editions.write.repeat.roles.verify import OUTPUT
from ai.training.editions.write.repeat.run import Response
from ai.training.editions.write.run import END

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.editions.write.repeat.cases import Case, Prompt
    from ai.training.editions.write.repeat.roles.run import Plan
    from ai.training.editions.write.repeat.roles.twins.columns import (
        Winner,
    )

CONTROLS = ("base", "memory", "same", "other", "letters")
ARMS = (*CONTROLS, *METHODS)
SPLITS = ("pilot", "matched")


def prompts(split: str) -> Iterator[Prompt]:
    """Run the original 288 unpaired items first as an exploratory check."""
    if split == "pilot":
        yield from inputs(NEW)
        return
    for author in AUTHORS:
        for a, b in pairs(author):
            yield a
            yield b


def cases(split: str) -> Iterator[Case]:
    """Vary number within role, and supply either an early or a full opening."""
    for i, p in enumerate(prompts(split)):
        yield from p.cases(i)


class Programs(NamedTuple):
    """Share the old writer and two fixed rounds of alignment."""

    base: Path
    extra: Path
    study: Interventions
    table: Table

    @classmethod
    def setup(cls, questions: list[Case], base: Path, extra: Path) -> Programs:
        """Index only the forms called for by observed changes already in openings."""
        source = TRANSFER.folder / "train"
        pairs = {(t.q.x[t.q.j], t.q.prefix[t.q.prior]) for t in questions}
        data = source.read_text(encoding="utf-8")
        cuts = command([extra, source, "align"])
        matrix = train(data, cuts, {x for x, _ in pairs})
        choices = {(x, matrix.other(x, y)) for x, y in pairs}
        if any(not z for _, z in choices):
            raise ValueError("Undiscovered alternate")
        links = sorted(
            (x, y, z)
            for x, c in matrix.partners.items()
            for y in c
            if (z := matrix.other(x, y)) and y < z
        )
        table = Table({(x, w) for x, y, z in links for w in (y, z)})
        table.enter(data.splitlines(), cuts.splitlines())
        with (DATA / "aligned.tsv").open("w", encoding="utf-8") as f:
            for record in table.align(links):
                print(*record, sep="\t", file=f)
        return cls(base, extra, Interventions(matrix), table)

    def proposals(self, request: Request) -> tuple[list[Plan], list[Winner]]:
        """Expose the actual earlier output, ending before the current decision."""
        q, r = request
        old, _ = self.study.plans(request)
        result = [old[PRIOR.index(name)] for name in CONTROLS]
        if r.current < 0:
            return result + [result[0]] * len(METHODS), []
        x = (*q.x, END)
        b = r.answer[0][: r.current]
        p = Place(x[q.j], b[r.earlier], b[-1], x[q.j + 1])
        entries = visible(x, b, q.j, len(b))
        pair = (p.earlier, self.study.table.other(p.x, p.earlier))
        observations = []
        for method in METHODS:
            w = self.table.decide(method, p.x, pair, entries)
            observations.append(w)
            f = self.study.forms(p.x, w.word, p.right)
            result.append(self.study.follow(request, p, w.word, f, "letters"))
        return result, observations

    def generate(self, split: str, questions: list[Case]) -> None:
        """Write every prompt independently and reuse exactly identical restarts."""
        folder = DATA / split
        folder.mkdir(parents=True, exist_ok=True)
        source = TRANSFER.folder / "train"
        lex = EARLIER / f"dev.{TRANSFER.name}" / "lexical"
        text = "".join(t.q.message() for t in questions)
        base = command([self.base, source, lex], text)
        (folder / "questions").write_text(text, encoding="utf-8")
        (folder / "old").write_text(base, encoding="utf-8")
        jobs = []
        with (folder / "trace").open("w", encoding="utf-8") as trace:
            for t, line in zip(questions, base.splitlines(), strict=True):
                plans, observations = self.proposals(
                    Request(t.q, Response.parse(line, t))
                )
                jobs.append(plans)
                print(
                    *(" ".join(map(str, c)) for c in observations), sep="\t", file=trace
                )
        unique = dict.fromkeys(z.prompt for plans in jobs for z in plans if z.prompt)
        final = command([self.extra, source, "finish"], "".join(unique))
        answers = dict(zip(unique, final.splitlines(), strict=True))
        with (folder / "new").open("w", encoding="utf-8") as f:
            for group in jobs:
                print(*(z.done or answers[z.prompt] for z in group), sep="\t", file=f)


def check_pilot() -> None:
    """Reconcile all pilot controls with the earlier sealed ledgers."""
    folder = OUTPUT / f"{NEW}.{TRANSFER.name}"
    for name in ("questions", "old"):
        if (folder / name).read_bytes() != (DATA / "pilot" / name).read_bytes():
            raise ValueError("Old request or draft changed")
    with (
        (folder / "new").open(encoding="utf-8") as original,
        (DATA / "pilot" / "new").open(encoding="utf-8") as replay,
    ):
        for x, y in zip(original, replay, strict=True):
            old = x.rstrip("\n").split("\t")
            current = y.rstrip("\n").split("\t")
            if [old[PRIOR.index(k)] for k in CONTROLS] != current[: len(CONTROLS)]:
                raise ValueError("Original controls disagree")


def replies(split: str) -> Iterator[tuple[Case, Response]]:
    """Pair each output with its own request and retain earlier errors."""
    if split == "pilot":
        check_pilot()
    folder = DATA / split
    with (
        (folder / "questions").open(encoding="utf-8") as questions,
        (folder / "old").open(encoding="utf-8") as old,
        (folder / "new").open(encoding="utf-8") as updated,
    ):
        for t, p, line, out in zip(cases(split), questions, old, updated, strict=True):
            if t.q.message() != p:
                raise ValueError("Question mismatch")
            r = Response.parse(line, t)
            answers = tuple(tuple(v.split()) for v in out.rstrip("\n").split("\t"))
            if len(answers) != len(ARMS) or answers[0] != r.answer[0]:
                raise ValueError("Missing or misaligned responses")
            for y in answers:
                if y[-1] != END or END in y[:-1]:
                    raise ValueError("Unfinished forecast")
                if r.current < 0:
                    if y != answers[0]:
                        raise ValueError("Intervention on an unavailable position")
                elif y[: r.current] != answers[0][: r.current]:
                    raise ValueError("Premature change")
            yield t, r._replace(answer=answers)


def run(split: str) -> None:
    """Write using the same two training editions and the same spelling rules."""
    tasks = list(cases(split))
    programs = Programs.setup(tasks, *compile_tools(DATA))
    programs.generate(split, tasks)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=SPLITS)
    run(parser.parse_args().split)
