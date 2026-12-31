"""Examine a full repetition and each single change of origin on an arbitrary opening."""

from __future__ import annotations

import argparse
import sys
from typing import TYPE_CHECKING

from ai.training.interval_end.after.evidence import Memory
from ai.training.interval_end.observations import Columns
from ai.training.interval_end.open.cycles.proof import ACTIONS, RULES, Runner, turn
from ai.training.interval_end.open.write import LIMIT, Writer, tokenize

if TYPE_CHECKING:
    from ai.training.interval_end.open.cycles.proof import Column, Path, Tokens


def show(words: list[str], tokens: Tokens) -> str:
    """Render observed tokens with explicit labels for an unknown Mass and End."""
    return " ".join(
        (words[t] or "<End>") if t >= 0 else "?" if t == -1 else "<no witness>"
        for t in tokens
    )


def describe(words: list[str], path: Path) -> str:
    """List the observations issued up to the decision and name any proved recurrence."""
    issued = show(words, path.issued)
    if path.period:
        return f"{issued}   [repeats {show(words, path.issued[-path.period :])}]"
    return issued if path.status() != "open" else issued + "   [unresolved]"


def support(words: list[str], cell: Column) -> str:
    """Identify both a supported column and an unsuccessful alignment."""
    if not cell.total:
        return "no observations"
    selected = show(words, (cell.token,))
    enough = "supported" if cell.supported else "insufficient"
    return f"{selected} in {cell.hits}/{cell.total}, {cell.ends} Ends, {enough}"


def compare(r: Runner, prompt: str) -> None:
    """Inspect the same writing process and evidence as in the experiment."""
    table = r.writer.c.table
    given = tuple(table.encode(tokenize(prompt)[-LIMIT - 1 :]))
    if not given:
        return
    print(">", prompt.strip())
    words = table.words
    joint = r.run(given)
    print("Local", describe(words, r.run(given, RULES.index("local"))))
    print("Joint", describe(words, joint))
    if not joint.period:
        return
    first = turn(given, joint)
    j, c, a = first
    print("First turn after", j, "emissions", "[" + show(words, c) + "]")
    proposals = r.repair(given, joint, first)
    shifted = (*c[1:], c[0])
    origins = (c, (a, *c) if a else (), (c[-1], *c), shifted, (*c, c[0]))
    for method, origin in zip(ACTIONS, origins, strict=True):
        if method in {"shift", "after"} and proposals["cycle"].path != joint:
            print(method, "same as Cycle, no additional position reached")
            continue
        changed = proposals[method]
        print(method, "[" + show(words, origin) + "]", support(words, changed.column))
        print(
            "   ",
            describe(words, changed.path) if changed.path != joint else "same as Joint",
        )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("prompt", nargs="?")
    args = cli.parse_args()
    runner = Runner(Writer(Memory(Columns())))
    for source in [args.prompt] if args.prompt else sys.stdin:
        compare(runner, source)
