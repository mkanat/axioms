"""Write each ordering independently and compare with the earlier issued procedures."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ai.training.editions.write.repeat.cases import DATA as EARLIER
from ai.training.editions.write.repeat.cases import TRANSFER
from ai.training.editions.write.repeat.roles.matrix import Place
from ai.training.editions.write.repeat.roles.pivot.order.align import (
    METHODS,
    predict,
    rarity,
)
from ai.training.editions.write.repeat.roles.pivot.order.requests import DATA, items
from ai.training.editions.write.repeat.roles.pivot.run import ARMS as PRIOR
from ai.training.editions.write.repeat.roles.pivot.run import Rules
from ai.training.editions.write.repeat.roles.run import Request, command, compile_tools
from ai.training.editions.write.repeat.run import Response
from ai.training.editions.write.run import END

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.editions.write.repeat.cases import Case
    from ai.training.editions.write.repeat.roles.run import Plan

CONTROLS = (
    "base",
    "letters",
    "joined",
    "wider",
    "scan",
    "distinct",
    "opposite",
    "hint_distinct",
)
ARMS = (*CONTROLS, *METHODS)


def questions() -> Iterator[tuple[Case, int]]:
    """Generate one sentence with one opening and no proposed roles."""
    for i, item in enumerate(items()):
        for t in item.p.cases(i):
            yield t, item.last


def plans(
    rules: Rules, r: Request, rare: int, hint: int
) -> tuple[list[Plan], list[int]]:
    """Read the marked position only for the separate marked method."""
    q, v = r
    old, _ = rules.plans(r, hint)
    result = [old[PRIOR.index(k)] for k in CONTROLS]
    if min(v.earlier, v.current) < 0:
        return result + [result[0]] * len(METHODS), [-1] * len(METHODS)
    form = q.x[q.j]
    sources = rules.origins.intervals[form]
    given = v.answer[0]
    place = Place(form, given[v.earlier], given[v.current - 1], q.x[q.j + 1])
    other = rules.study.table.other(form, place.earlier)
    marks = []
    for decision, where in predict(q, sources, rare):
        w = other if decision == sources.forms[other] else place.earlier
        f = rules.study.forms(form, w, place.right)
        result.append(rules.study.follow(r, place, w, f, "letters"))
        marks.append(where)
    return result, marks


def write() -> None:
    """Fit no extra rules to the new examples."""
    folder = DATA / "issued"
    folder.mkdir(parents=True, exist_ok=True)
    base, extra = compile_tools(DATA)
    source = TRANSFER.folder / "train"
    lexical = EARLIER / f"dev.{TRANSFER.name}" / "lexical"
    rows = list(questions())
    messages = "".join(t.q.message() for t, _ in rows)
    (folder / "requests").write_text(messages, encoding="utf-8")
    (folder / "marks").write_text("".join(f"{h}\n" for _, h in rows), encoding="utf-8")
    first = command([base, source, lexical], messages)
    (folder / "old").write_text(first, encoding="utf-8")
    rules = Rules.read(TRANSFER, {t.q.x[t.q.j] for t, _ in rows}, extra)
    rare = rarity(rules.origins.intervals[rows[0][0].q.x[0]])
    groups = []
    with (folder / "cuts").open("w", encoding="utf-8") as trace:
        for (t, h), line in zip(rows, first.splitlines(), strict=True):
            jobs, where = plans(rules, Request(t.q, Response.parse(line, t)), rare, h)
            groups.append(jobs)
            print(*where, file=trace)
    todo = dict.fromkeys(u.prompt for jobs in groups for u in jobs if u.prompt)
    finished = command([extra, source, "finish"], "".join(todo))
    answers = dict(zip(todo, finished.splitlines(), strict=True))
    with (folder / "new").open("w", encoding="utf-8") as output:
        for jobs in groups:
            print(*(p.done or answers[p.prompt] for p in jobs), sep="\t", file=output)


def answered() -> Iterator[tuple[Case, Response, dict[str, int]]]:
    """Verify openings, boundaries and supplied addresses."""
    folder = DATA / "issued"
    files = ["requests", "marks", "old", "new", "cuts"]
    logs = [(folder / name).read_text(encoding="utf-8").splitlines() for name in files]
    for (t, h), question, mark, line, new, cut in zip(questions(), *logs, strict=True):
        if t.q.message() != question + "\n" or h != int(mark):
            raise ValueError("Different request")
        v = Response.parse(line, t)
        a = tuple(tuple(y.split()) for y in new.split("\t"))
        if len(a) != len(ARMS) or a[0] != v.answer[0]:
            raise ValueError("Missing answer or changed control")
        for text in a:
            if text[-1] != END or END in text[:-1]:
                raise ValueError("Incorrect boundary")
            if (v.current < 0 and text != a[0]) or text[: v.current] != a[0][
                : v.current
            ]:
                raise ValueError("Prematurely changed wording")
        yield (
            t,
            v._replace(answer=a),
            dict(zip(METHODS, map(int, cut.split()), strict=True)),
        )


if __name__ == "__main__":
    write()
