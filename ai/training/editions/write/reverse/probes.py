"""Check the actual issued changes on the previously judged modern probes."""

from __future__ import annotations

import subprocess
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.editions.write.reading import (
    VOTES,
    adjudicate,
    items,
    packets,
    tasks,
    votes,
)
from ai.training.editions.write.reverse.drafts import (
    DATA,
    Back,
    Draft,
    Stamp,
    compile_program,
)
from ai.training.editions.write.run import END
from ai.training.editions.write.start import TRANSFERS, prompts

if TYPE_CHECKING:
    from ai.training.editions.write.reading import Task

SELECT = {("elm15", "river"), ("elm19", "office"), ("oak13", "screen")}


class Test(NamedTuple):
    """A complete displayed text with the source intervals used by its continuation."""

    key: str
    task: Task
    item: Draft
    unanimous: bool
    partial: bool


def sample() -> list[Test]:
    """Keep the actual prefix and exclude any exchange that straddled the cut."""
    questions = list(tasks())
    labels = adjudicate(list(packets(list(items(questions)))), votes(VOTES))
    keys = [r[0] for r in prompts()]
    proposed = []
    for q in questions:
        if q.group not in {"modern", "older"}:
            continue
        t = q.t
        source = (*t.x, END)
        written = t.prefix + t.strong
        changes = []
        partial = False
        for token in t.fields[-1].split():
            if int(token.split(",")[2]):
                partial = True
                continue
            step = Stamp.parse(source, written, token)
            if step.x != step.y:
                changes.append(step)
        draft = Draft(source, written, tuple(changes))
        same = all(labels[(q.key, "strong", k)][1] == "1" for k in ("a", "b"))
        proposed.append(Test(keys[t.row], q, draft, same, partial))
    return proposed


def flags(exe: Path, group: list[Test], training: Path) -> list[list[Back]]:
    """Withhold the author's desired continuation and all judgments."""
    reply = subprocess.run(
        [exe, training],
        input="".join(q.item.message() + "\n" for q in group),
        text=True,
        capture_output=True,
        check=True,
    )
    rows = []
    for q, line in zip(group, reply.stdout.splitlines(), strict=True):
        reversals = []
        for c, code in zip(q.item.changes, line.split(), strict=True):
            parts = tuple(map(int, code.split(",")))
            if parts[:4] != c.coordinates:
                raise ValueError("Index mismatch")
            reversals.append(Back(*parts[4:]))
        rows.append(reversals)
    return rows


def examine(q: Test, back: list[Back], values: Counter[str]) -> None:
    """Count drafts with complete new lexical changes and their masked judgments."""
    values["n"] += 1
    if q.partial:
        values["partial"] += 1
    new = []
    for c, b in zip(q.item.changes, back, strict=True):
        if len(c.x) == 1 and (q.key, c.x[0]) in SELECT:
            print(
                q.key,
                q.task.t.q,
                " ".join(c.x),
                "→",
                " ".join(c.y),
                c.n,
                c.sites,
                c.depth,
                "back",
                b.full,
                b.n,
                b.sites,
                b.depth,
                "same",
                int(q.unanimous),
            )
        if any(
            w[0].isalnum() and w not in q.item.source and w not in q.task.t.prefix
            for w in c.y
        ):
            new.append(b.full)
    if new and not q.partial:
        arm = "returned" if all(new) else "other"
        values[arm] += 1
        values[arm + "_same"] += q.unanimous


def run() -> None:
    """Use the original ASV to BSB and BSB to ASV data independently."""
    questions = sample()
    table: dict[tuple[str, int], Counter[str]] = defaultdict(Counter)
    with TemporaryDirectory(dir=DATA) as tmp:
        exe = compile_program(Path(tmp))
        for d, name in zip(TRANSFERS, ("modern", "older"), strict=True):
            group = [q for q in questions if q.task.group == name]
            observed = flags(exe, group, d.folder / "train")
            for q, back in zip(group, observed, strict=True):
                examine(q, back, table[(name, q.task.t.q)])
    columns = ("n", "partial", "returned", "returned_same", "other", "other_same")
    print("group", "given", *columns)
    for k, counts in table.items():
        print(*k, *(counts[n] for n in columns))


if __name__ == "__main__":
    run()
