"""Compare repeated literal placements at the same and at longer signed suffixes."""

from __future__ import annotations

import argparse
import json
from typing import TYPE_CHECKING, NamedTuple

from ai.training.parallel.articles.forecast import (
    check,
    folded,
    forecasts,
)
from ai.training.parallel.articles.history.run import panels
from ai.training.parallel.articles.literal.run import DEST, NAMES
from ai.training.parallel.articles.origins import OUT, prompts
from ai.training.parallel.articles.positions import count, query, read, verify

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.parallel.align import Row
    from ai.training.parallel.articles.forecast import (
        Answers,
        Forecast,
    )
    from ai.training.parallel.articles.history.run import Panel
    from ai.training.parallel.articles.origins import Prompt
    from ai.training.parallel.articles.positions import Cells, Key


class Direct(NamedTuple):
    """One line from the independent literal calculation and initial widths."""

    row: int
    cut: int
    local: int
    width: int
    answers: Answers

    @classmethod
    def read(cls, a: str, b: str) -> Direct:
        """Reject unmatched or incomplete rows from the two controls."""
        r, c, *results = a.removesuffix("\n").split("\t")
        row, cut, local, width = map(int, b.split())
        if (
            (int(r), int(c)) != (row, cut)
            or not 0 <= local <= 3
            or not local <= width <= 12
        ):
            raise ValueError("Literal metadata mismatch")
        answers = {
            name: tuple(words.split())
            for name, words in zip(NAMES, results, strict=True)
        }
        for terms in answers.values():
            if local:
                check(terms)
            elif terms:
                raise ValueError("Unexpected prediction for a missing alignment")
        return cls(row, cut, local, width, answers)


def direct(split: str) -> Iterator[Direct]:
    """Read only the external continuations and their initial alignments."""
    with (
        (DEST / f"{split}.tsv").open(encoding="utf-8") as results,
        (DEST / f"{split}.widths.tsv").open(encoding="utf-8") as widths,
    ):
        if results.readline().split() != [
            "row",
            "cut",
            *NAMES,
        ] or widths.readline().split() != ["row", "cut", "local", "extended"]:
            raise ValueError("Literal header mismatch")
        for a, b in zip(results, widths, strict=True):
            yield Direct.read(a, b)


class Contest(NamedTuple):
    """Allow outside evidence only after local proposals have been recorded."""

    prompt: Prompt
    forecast: Forecast
    panel: Panel
    literal: Direct

    def key(self, width: int, words: Row) -> Key:
        """Look at an exact suffix and all predicted symbols including End."""
        return query((), self.prompt.start[-width:] + words)

    def eligible(self) -> dict[Row, Key]:
        """Count proposals from donors with the longest suffix, ignoring case."""
        return {
            folded(x): self.key(self.forecast.suffix, x) for x in self.panel.eligible
        }

    def needed(self) -> Iterator[Key]:
        """Retain literal support at the selected and strictly longer widths."""
        yield from self.eligible().values()
        if self.literal.width > self.forecast.suffix:
            for name in ("whole12", "greedy12"):
                yield self.key(self.literal.width, self.literal.answers[name])
            yield self.key(self.literal.width, self.forecast.answers["agreement"])

    def among(self, table: Cells) -> Answers:
        """To change the decision, require one supported alternative and no incumbent support."""
        answer = self.forecast.answers["agreement"]
        options = self.eligible()
        old = table[options[folded(answer)]]
        selected = {"attested": answer, "once": answer}
        if not old:
            for name, minimum in (("attested", 2), ("once", 1)):
                possible = [x for x, key in options.items() if table[key] >= minimum]
                if len(possible) == 1:
                    selected[name] = possible[0]
        return selected

    def longer(self, table: Cells) -> Answers:
        """Switch sources only if a longer literal alignment earns priority."""
        agreement = self.forecast.answers["agreement"]
        second = self.forecast.answers["two"]
        result = {"length": agreement, "confirmed": agreement, "together": second}
        size = self.literal.width
        if size > self.forecast.suffix:
            whole = self.literal.answers["whole12"]
            result["length"] = whole
            if (
                whole == self.literal.answers["greedy12"]
                and table[self.key(size, whole)] >= 2
                and not table[self.key(size, agreement)]
            ):
                result["confirmed"] = whole
                result["together"] = whole
        return result


def contests(split: str) -> Iterator[Contest]:
    """Ensure every source is in exactly the same request order."""
    for q, f, p, d in zip(
        prompts(split), forecasts(split), panels(split), direct(split), strict=True
    ):
        if (
            q.key() != (f.row, f.cut)
            or q.key() != (p.row, p.cut)
            or q.key() != (d.row, d.cut)
        ):
            raise ValueError("Opening mismatch")
        yield Contest(q, f, p, d)


def result(split: str) -> None:
    """Record all final continuations without access to author text."""
    folder = OUT / f"{split}.admit"
    count(folder, (key for trial in contests(split) for key in trial.needed()))
    verify(folder)
    table = read(folder)
    with (OUT / f"{split}.admitted").open("w", encoding="utf-8") as f:
        for trial in contests(split):
            additions = trial.among(table) | trial.longer(table)
            row = (*trial.prompt.key(), additions)
            f.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")


def ready(split: str) -> Iterator[tuple[Contest, Answers]]:
    """Return immutable predictions from all the independent sources for scoring."""
    with (OUT / f"{split}.admitted").open(encoding="utf-8") as f:
        for trial, line in zip(contests(split), f, strict=True):
            r, c, answers = json.loads(line)
            if trial.prompt.key() != (r, c):
                raise ValueError("Unmatched external proposal")
            additions = {name: tuple(words) for name, words in answers.items()}
            for value in additions.values():
                check(value)
            yield trial, trial.forecast.answers | trial.literal.answers | additions


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--split", choices=["dev", "test"], default="dev")
    result(cli.parse_args().split)
