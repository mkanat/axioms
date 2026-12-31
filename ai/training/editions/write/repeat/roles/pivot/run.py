"""Forecast the later words after changing one earlier word in the complete source."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING, NamedTuple

from ai.training.editions.write.repeat.cases import DATA as EARLIER
from ai.training.editions.write.repeat.cases import TRANSFER
from ai.training.editions.write.repeat.roles.matrix import Place, train
from ai.training.editions.write.repeat.roles.pivot.inputs import DATA, all_blocks
from ai.training.editions.write.repeat.roles.pivot.origins import METHODS, Origins
from ai.training.editions.write.repeat.roles.run import ARMS as PRIOR
from ai.training.editions.write.repeat.roles.run import (
    Interventions,
    Request,
    command,
    compile_tools,
)
from ai.training.editions.write.repeat.roles.twins.run import ARMS as OLD
from ai.training.editions.write.repeat.roles.twins.run import cases, replies
from ai.training.editions.write.repeat.run import Response
from ai.training.editions.write.run import END

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.editions.write.repeat.cases import Case
    from ai.training.editions.write.repeat.roles.run import Plan
    from ai.training.editions.write.run import Direction

PRIMARIES = ("base", "memory", "letters")
ARMS = (*PRIMARIES, *METHODS)
SPLITS = ("pilot", "change")


def requests(split: str) -> Iterator[tuple[Case, int]]:
    """Give all methods the source and opening, with an extra position for hint methods."""
    if split == "pilot":
        for t in cases("matched"):
            yield t, -1
        return
    for i, b in enumerate(all_blocks()):
        for j, p in enumerate(b.prompts()):
            for t in p.cases(6 * i + j):
                yield t, b.pivot()


class Rules(NamedTuple):
    """Two levels of comparison based on the earlier paired passages."""

    study: Interventions
    origins: Origins

    @classmethod
    def read(cls, d: Direction, needed: set[str], extra: Path) -> Rules:
        """Build the paired observations before any answer is available."""
        source = d.folder / "train"
        data = source.read_text(encoding="utf-8")
        cuts = command([extra, source, "align"])
        matrix = train(data, cuts, needed)
        return cls(Interventions(matrix), Origins.train(data, cuts, matrix))

    def predictions(self, r: Request, hint: int) -> tuple[list[str], str]:
        """Withhold an unavailable intervention when either occurrence was missed."""
        q, v = r
        if min(v.current, v.earlier) < 0:
            return [], "-"
        x, y = q.x[q.j], v.answer[0][v.earlier]
        z = self.study.table.other(x, y)
        row = self.origins.intervals.get(x)
        if not z or not row or y not in row.forms:
            return [], "-"
        words, c = self.origins.predict(q, v.answer[0][: v.current], (y, z), hint)
        return words, " ".join(map(str, c)) if c else "?"

    def plans(self, r: Request, hint: int) -> tuple[list[Plan], str]:
        """Return the ordinary continuation, prior controls and the new interventions."""
        q, v = r
        prev, _ = self.study.plans(r)
        result = [prev[PRIOR.index(k)] for k in PRIMARIES]
        words, explanation = self.predictions(r, hint)
        if not words:
            return result + [result[-1]] * len(METHODS), explanation
        right = q.x[q.j + 1] if q.j + 1 < len(q.x) else END
        p = Place(q.x[q.j], v.answer[0][v.earlier], v.answer[0][v.current - 1], right)
        for w in words:
            f = self.study.forms(p.x, w, right)
            result.append(self.study.follow(r, p, w, f, "letters"))
        return result, explanation


def generate(split: str) -> None:
    """Write both complete editions of each request independently."""
    folder = DATA / split
    folder.mkdir(parents=True, exist_ok=True)
    base, extra = compile_tools(DATA)
    source = TRANSFER.folder / "train"
    lexical = EARLIER / f"dev.{TRANSFER.name}" / "lexical"
    rows = list(requests(split))
    messages = "".join(t.q.message() for t, _ in rows)
    (folder / "requests").write_text(messages, encoding="utf-8")
    (folder / "marks").write_text("".join(f"{h}\n" for _, h in rows), encoding="utf-8")
    first = command([base, source, lexical], messages)
    (folder / "old").write_text(first, encoding="utf-8")
    rules = Rules.read(TRANSFER, {t.q.x[t.q.j] for t, _ in rows}, extra)
    groups = []
    with (folder / "cuts").open("w", encoding="utf-8") as trace:
        for (t, h), line in zip(rows, first.splitlines(), strict=True):
            plans, reason = rules.plans(Request(t.q, Response.parse(line, t)), h)
            groups.append(plans)
            print(reason, file=trace)
    todo = dict.fromkeys(u.prompt for plans in groups for u in plans if u.prompt)
    finished = command([extra, source, "finish"], "".join(todo))
    answers = dict(zip(todo, finished.splitlines(), strict=True))
    with (folder / "new").open("w", encoding="utf-8") as output:
        for plans in groups:
            print(*(p.done or answers[p.prompt] for p in plans), sep="\t", file=output)


def answered(split: str) -> Iterator[tuple[Case, Response, str]]:
    """Check the prefix in every issued answer, comparing controls against the prior ledger."""
    folder = DATA / split
    previous = iter(replies("matched")) if split == "pilot" else None
    files = ["requests", "marks", "old", "new", "cuts"]
    ledgers = [
        (folder / name).read_text(encoding="utf-8").splitlines() for name in files
    ]
    for (t, h), question, mark, line, new, cut in zip(
        requests(split), *ledgers, strict=True
    ):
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
        if previous is not None:
            s, baseline = next(previous)
            if s != t or any(
                baseline.answer[OLD.index(k)] != a[ARMS.index(k)]
                for k in (*PRIMARIES, "joined")
            ):
                raise ValueError("Previously issued response changed")
        yield t, v._replace(answer=a), cut
    if previous is not None and next(previous, None) is not None:
        raise ValueError("Early end of pilot")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=SPLITS)
    generate(parser.parse_args().split)
