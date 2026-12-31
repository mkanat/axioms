"""Join sealed forecasts to the same numbered openings for evaluation."""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

from ai.training.editions.write.run import END, WIDE

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.editions.write.run import Direction, Seq

FIELDS = ("cut", "copied", "origin_a", "origin_b", "chosen", "steps", "changes")
METHODS = (
    "equal",
    "align",
    "target",
    "pivot",
    "placed",
    "raw",
    "one",
    "source",
    "single",
    "strong",
    "first",
    "once",
    "direct",
    "column",
    "loose",
    "paired",
    "copy",
    "seed",
    "pass",
    "origin",
    "training",
    "static",
    "both",
    "old",
    "initial",
    "limited",
)
TAIL = ("strong_first", "strong_steps", "strong_changes", "ledger")
COLUMNS = FIELDS + METHODS + TAIL
MAIN = METHODS.index("strong")


class Record(NamedTuple):
    """A site, its prompt, one observed continuation and all candidate outputs."""

    row: int
    x: Seq
    y: Seq
    q: int
    fields: list[str]
    answers: tuple[Seq, ...]

    @property
    def prefix(self) -> Seq:
        """Supply only the opening of the second rendering."""
        return self.y[: self.q]

    @property
    def actual(self) -> Seq:
        """Include End when comparing a full ending."""
        return (*self.y[self.q :], END)

    @property
    def strong(self) -> Seq:
        """Read the specified continuation even when it is very short."""
        return self.answers[MAIN]

    def answer(self, name: str) -> Seq:
        """Read any arm of the comparison."""
        return self.answers[METHODS.index(name)]


def read_line(example: tuple[int, Seq, Seq, int], output: str, prompt: str) -> Record:
    """Recheck every request against the English files."""
    i, x, y, k = example
    if prompt != " ".join(x) + "\t" + " ".join(y[:k]) + "\n":
        raise ValueError("Request mismatch")
    d = output.removesuffix("\n").split("\t")
    if len(d) != len(COLUMNS) or int(d[0]) != k:
        raise ValueError("Prediction mismatch")
    answers = tuple(tuple(s.split()) for s in d[len(FIELDS) : -len(TAIL)])
    if not answers[MAIN]:
        raise ValueError("The main writer should emit words or End")
    return Record(i, x, y, k, d, answers)


def trials(direction: Direction, split: str) -> Iterator[Record]:
    """Pair every row once and require the same number of records."""
    folder = direction.folder
    with (
        (folder / f"{split}.requests").open(encoding="utf-8") as prompts,
        (folder / f"{split}.tsv").open(encoding="utf-8") as output,
    ):
        if tuple(next(output).split()) != COLUMNS:
            raise ValueError("Prediction fields changed")
        for example, line, prompt in zip(
            direction.requests(split), output, prompts, strict=True
        ):
            yield read_line(example, line, prompt)


def new_words(answer: Seq, x: Seq, prefix: Seq) -> set[str]:
    """Count distinct new lexical Masses. A changed spelling can qualify."""
    return {w for w in answer if w[0].isalnum() and w not in x and w not in prefix}


def six(answer: Seq) -> bool:
    """Check there are six actual positions, excluding End."""
    return len(answer) >= WIDE and answer[WIDE - 1] != END
