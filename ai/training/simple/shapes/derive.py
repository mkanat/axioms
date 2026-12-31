"""Issue additional constructions using only submitted source-side questions."""

from __future__ import annotations

import hashlib
from typing import TYPE_CHECKING, Protocol

from ai.training.simple.shapes.rows import TASKS, WORK
from ai.training.simple.shapes.sheet import check
from ai.training.simple.shapes.write import ROLES, compact, inputs, movement

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.simple.shapes.rows import Query, Words
    from ai.training.simple.shapes.write import Answers


class Derivation(Protocol):
    """Use only the source and prior decisions about that same source."""

    def __call__(self, text: Words, old: Answers, *, split: bool) -> Answers:
        """Supply every alternative in the same direction."""
        ...


def proposals(part: str, task: str, end: str) -> Iterator[tuple[Query, Answers]]:
    """Require one unaltered proposal per method on the current source side only."""
    with (WORK / part / f"{task}.answers.tsv").open(encoding="utf-8") as old:
        if old.readline().rstrip("\n").split("\t") != ["page", "text", *ROLES]:
            raise ValueError("Different original methods")
        for q, row in zip(inputs(part, task, end), old, strict=True):
            key, text, *answers = row.rstrip("\n").split("\t")
            if key != q.key or tuple(text.split()) != q.text:
                raise ValueError(f"Unexpected submitted source {key}")
            yield q, dict(zip(ROLES, map(movement, answers), strict=True))


class Ledger:
    """Keep adapted and original writers in separate tables."""

    def __init__(self, name: str, roles: tuple[str, ...], end: str) -> None:
        """Register ordered method names once."""
        self.name = name
        self.roles = roles
        self.end = end

    def publish(self, part: str, task: str, issue: Derivation, path: Path) -> str:
        """Apply a fixed procedure to each source without seeing any requested result."""
        split = task.startswith("split")
        with path.open("w", encoding="utf-8") as out:
            print("page", "text", *self.roles, sep="\t", file=out)
            for query, old in proposals(part, task, self.end):
                answers = issue(query.text, old, split=split)
                if set(answers) != set(self.roles):
                    raise ValueError("Missing method")
                for m in answers.values():
                    if m is not None and m.apply(query.text).count(self.end) != int(
                        split
                    ):
                        raise ValueError(f"Invalid output at {query.key}")
                print(
                    query.key,
                    " ".join(query.text),
                    *(compact(answers[k]) for k in self.roles),
                    sep="\t",
                    file=out,
                )
        with path.open("rb") as binary:
            return hashlib.file_digest(binary, "sha256").hexdigest()

    def record(self, part: str, issue: Derivation) -> None:
        """Verify earlier ledgers by digest before adding this set of responses."""
        tasks = TASKS[:2] if part == "prompts" else TASKS
        base = WORK / part
        check(base / "outputs.sha256", [base / f"{t}.answers.tsv" for t in tasks])
        out = base / self.name
        out.mkdir(parents=True, exist_ok=True)
        issued = []
        for task in tasks:
            path = out / f"{task}.answers.tsv"
            digest = self.publish(part, task, issue, path)
            line = f"{digest}  {path}"
            print(line, flush=True)
            issued.append(line)
        (out / "outputs.sha256").write_text("\n".join(issued) + "\n", encoding="utf-8")
