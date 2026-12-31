"""Write one trace per prompt, before opening any of the reader decisions."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.beyond.run import Writer
from ai.training.completion.evaluate import key
from ai.training.completion.index import ROOT
from ai.training.insertion.run import METHODS, Trace, generate

if TYPE_CHECKING:
    from ai.training.insertion.run import Result

HERE = Path(__file__).parent
OUT = ROOT / "insertion"


def prompts(panel: str = "test") -> list[str]:
    """Reject changed lengths, repeated prompts or a difference near the end."""
    files = [HERE / "one.tsv", HERE / "two.tsv"]
    if panel == "dev":
        files = [HERE.parent / "interiors" / "pairs.tsv"]
    result: list[str] = []
    for path in files:
        rows = path.read_text(encoding="utf-8").splitlines()
        if len(rows) != (40 if panel == "dev" else 24):
            raise ValueError(f"Missing rows from {path}")
        for row in rows:
            a, b = row.split("\t")
            x, y = a.casefold().split(), b.casefold().split()
            changed = [j for j, (u, v) in enumerate(zip(x, y, strict=True)) if u != v]
            if (
                len(changed) != 1
                or changed[0] >= len(x) - 4
                or not 8 <= len(x) <= 16
                or not all(w.isalpha() for w in x + y)
            ):
                raise ValueError(f"Unexpected form in {path}")
            result.extend((a, b))
    if len({s.casefold() for s in result}) != len(result):
        raise ValueError("Repeated prompt")
    return result


def shift(i: int, group: int) -> int:
    """Rotate eleven pairs ahead within the author's prompts and shuffle sides."""
    first = i // group * group
    flip = int(key(f"flip/{i // 2}"), 16) % 2
    return first + ((i + 22) % group ^ flip)


def batch(panel: str, part: int, step: int) -> None:
    """Write a reproducible subset of the paired study using the shared index."""
    lines = prompts(panel)
    group = 40 if panel == "dev" else 48
    if step < 1 or not 0 <= part < step:
        raise ValueError("Choose a part from zero through step minus one")
    path = OUT / panel
    path.mkdir(exist_ok=True, parents=True)
    w = Writer.open()
    for i, prompt in enumerate(lines):
        if (i // 2) % step != part:
            continue
        other = lines[shift(i, group)]
        traces, counts = generate(w, prompt, other)
        data = {
            "prompt": key(prompt),
            "control": key(other),
            "counts": counts,
            "traces": traces,
        }
        (path / f"{i:02d}.json").write_text(
            json.dumps(data, sort_keys=True) + "\n", encoding="utf-8"
        )
        print(i, counts, len(traces), flush=True)


def trials(panel: str = "test") -> list[tuple[str, Result]]:
    """Read the outputs in the order the authors submitted their openings."""
    lines = prompts(panel)
    group = 40 if panel == "dev" else 48
    rows: list[tuple[str, Result]] = []
    for i, text in enumerate(lines):
        record = (OUT / panel / f"{i:02d}.json").read_text(encoding="utf-8")
        values = json.loads(record)
        if values["prompt"] != key(text) or values["control"] != key(
            lines[shift(i, group)]
        ):
            raise ValueError(f"Changed opening or displaced evidence at {i}")
        traces = {label: Trace(*fields) for label, fields in values["traces"].items()}
        if traces.keys() - set(METHODS):
            raise ValueError("Unknown method")
        rows.append((text, traces))
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel", choices=("dev", "test"))
    parser.add_argument("--part", type=int, default=0)
    parser.add_argument("--step", type=int, default=1)
    args = parser.parse_args()
    batch(args.panel, args.part, args.step)
