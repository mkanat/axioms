"""Inspect termination and repeated writing after mistakes on full ASV to BSB rows."""

from __future__ import annotations

import argparse
import csv
import subprocess
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.editions.write.checks.audit import OUT
from ai.training.editions.write.checks.live import PAIR, build
from ai.training.editions.write.checks.restart import END, WIDTH, attempt, openings

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.editions.write.checks.restart import Reply, Text

HERE = OUT / "rolling"
ORIGINAL = OUT.parent / PAIR


def prompts(split: str) -> Iterator[str]:
    """Yield each source with a blank opening, then with six visible positions."""
    with (ORIGINAL / f"{split}.start.requests").open(encoding="utf-8") as raw:
        yield from raw
    with (ORIGINAL / f"{split}.requests").open(encoding="utf-8") as old:
        for line in old:
            if len(line.split("\t")[1].split()) == WIDTH:
                yield line


def generate(split: str) -> None:
    """Run only from the training rows and the two lengths of opening."""
    HERE.mkdir(parents=True, exist_ok=True)
    path = HERE / f"{split}.requests"
    with path.open("w", encoding="utf-8") as out:
        out.writelines(prompts(split))
    with (
        TemporaryDirectory(dir=HERE) as scratch,
        path.open(encoding="utf-8") as inputs,
        (HERE / f"{split}.tsv").open("w", encoding="utf-8") as outputs,
    ):
        program = build(Path(scratch))
        subprocess.run(
            [program, ORIGINAL / "train", "--whole"],
            stdin=inputs,
            stdout=outputs,
            check=True,
        )


def ending(words: Text) -> Text:
    """Detect a final repeated block with ≥3 complete copies spanning ≥12 tokens."""
    for width in range(1, len(words) // 3 + 1):
        copies = max(3, (12 + width - 1) // width)
        size = width * copies
        if size <= len(words) and words[-size:] == words[-width:] * copies:
            return words[-size:]
    return ()


def contains(words: Text, part: Text) -> bool:
    """Find the ordered Collection anywhere in the row."""
    n = len(part)
    return any(words[i : i + n] == part for i in range(len(words) - n + 1))


@dataclass
class Stats:
    """Describe actual endings and separate plateaus at the length limit."""

    count: int = 0
    exact: int = 0
    same: int = 0
    positions: int = 0
    short: int = 0
    long: int = 0
    limit: int = 0
    repeat: int = 0
    added: int = 0
    both: int = 0

    def add(self, result: Text, row: Opening) -> None:
        """Count positions excluding End and compare to the length still required."""
        stop = result[-1] == END
        words = result[:-1] if stop else result
        if (
            END in words
            or len(result) > row.cap
            or (not stop and len(result) != row.cap)
        ):
            raise ValueError("Incomplete or internally stopped text")
        n = len(row.wanted) - 1
        repeated = ending(words)
        self.count += 1
        self.exact += result == row.wanted
        self.same += result == row.path[row.cut].output
        self.positions += len(words)
        self.short += len(words) < n
        self.long += len(words) > n
        self.limit += not stop
        self.repeat += bool(repeated)
        self.added += bool(repeated) and not (
            contains(row.source, repeated) or contains(row.target, repeated)
        )
        self.both += bool(repeated) and not stop


@dataclass
class Opening:
    """Hold one source, reference, requested opening and adjacent forecasts."""

    source: Text
    target: Text
    cut: int
    path: dict[int, Reply]

    @property
    def cap(self) -> int:
        """Use the same common bound as in whole-utterance writing."""
        return WIDTH * (len(self.source) + 1)

    @property
    def wanted(self) -> Text:
        """Keep the terminal symbol for exact recovery."""
        return self.target[self.cut :]

    def check(self, prompt: str, actual: dict[str, str]) -> dict[str, Text]:
        """Compare every direct forecast to what adjacent requests establish."""
        if (
            prompt
            != " ".join(self.source) + "\t" + " ".join(self.target[: self.cut]) + "\n"
        ):
            raise ValueError("Different source or opening")
        texts = {k: tuple(v.split()) for k, v in actual.items()}
        regular = self.path[self.cut].output
        if texts["normal"] != regular[:WIDTH]:
            raise ValueError("Strong replay changed")
        expected = attempt(
            self.path, self.target, self.cut, whole=True, budget=self.cap
        )
        for name, hit in (("each", expected.each), ("units", expected.units)):
            full = texts[name + "_full"]
            if (full == self.wanted) != hit or full[:WIDTH] != texts[name]:
                raise ValueError("Whole restart disagrees with replay")
        if len(self.wanted) > WIDTH:
            scores = attempt(
                self.path, self.target, self.cut, whole=False, budget=self.cap
            )
            for name, hit in scores._asdict().items():
                if hit != (texts[name] == self.wanted[:WIDTH]):
                    raise ValueError("Six positions disagree with replay")
        return {
            "strong": regular,
            "each": texts["each_full"],
            "units": texts["units_full"],
            "reference": self.wanted,
        }


def cases(split: str) -> Iterator[Opening]:
    """Preserve the generating order and include all available short rows."""
    for q in (0, WIDTH):
        for _, x, y, path in openings(split, PAIR):
            if q in path:
                yield Opening(tuple(x.split()), y, q, path)


def score(split: str) -> None:
    """Reunite generated and reference rows only for assessment."""
    stats: dict[tuple[int, str], Stats] = {}
    with (
        (HERE / f"{split}.requests").open(encoding="utf-8") as source,
        (HERE / f"{split}.tsv").open(encoding="utf-8") as written,
    ):
        replies = csv.DictReader(written, delimiter="\t", quoting=csv.QUOTE_NONE)
        for row, prompt, answer in zip(cases(split), source, replies, strict=True):
            for method, text in row.check(prompt, answer).items():
                stats.setdefault((row.cut, method), Stats()).add(text, row)
    print("split cut method", *vars(Stats()))
    for (cut, name), result in stats.items():
        print(split, cut, name, *vars(result).values())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--write", action="store_true")
    opts = parser.parse_args()
    if opts.write:
        generate(opts.split)
    score(opts.split)
