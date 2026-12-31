"""Write literal and return proposals for user-supplied text without the B,C index."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.corpus.encyclopedia import tokenize
from ai.training.recurrence.ledger import numbers, records
from ai.training.recurrence.openings import Vocab
from ai.training.recurrence.suffix.open.score import parse
from ai.training.recurrence.suffix.open.write import OUTPUT, request
from ai.training.recurrence.suffix.write import INDEX
from ai.training.recurrence.suffix.write import predict as literal
from ai.training.recurrence.survey import compile_program, prepare

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.training.recurrence.ledger import Record, Seq


def decisions(
    lines: Sequence[Seq], v: Vocab, whole: Sequence[Record]
) -> dict[int, Record]:
    """Look for eligible returns in a batch of tokenized prefixes."""
    OUTPUT.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=OUTPUT) as tmp:
        folder = Path(tmp)
        count = 0
        with (folder / "live.requests").open("w", encoding="ascii") as f:
            for line, d in zip(lines, whole, strict=True):
                data = request(v, line, d)
                if data:
                    print(*data, file=f)
                    count += 1
        if not count:
            return {}
        prepare(INDEX, folder)
        exe = compile_program("suffix/open/write")
        subprocess.run(
            [exe, INDEX, folder, folder / "live"], check=True, capture_output=True
        )
        result = {int(d["row"]): d for d in records(folder / "live.tsv")}
        if len(result) != count:
            raise ValueError("Missing decision")
        return result


def show(text: Sequence[str]) -> None:
    """Explain each choice using only the training index and visible prefix."""
    v = Vocab(INDEX)
    lines = [tuple(v.encode(tokenize(raw))) for raw in text]
    whole = literal(lines)
    expanded = decisions(lines, v, whole)
    for i, (raw, d) in enumerate(zip(text, whole, strict=True)):
        print(raw)
        base = numbers(d["whole"])
        print("Matched", d["width"], "final positions on", d["pages"], "pages")
        for name in ("whole", "one", "own"):
            choice = (
                parse(expanded[i][name]) if name != "whole" and i in expanded else None
            )
            answer = choice.marker.proposal if choice else base
            print(name, *[v.words[x] or "[End]" for x in answer] or ["[abstain]"])
            if choice:
                print(
                    "  Opening width",
                    choice.marker.width,
                    "at offset",
                    choice.marker.step,
                    "with",
                    choice.original[1],
                    "votes",
                    "(tie)" if choice.tied else "(unique winner)",
                )
            elif name != "whole":
                print("  Uses Whole")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("text", nargs="+")
    show(parser.parse_args().text)
