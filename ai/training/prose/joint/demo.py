"""Run the actual readers on a few editable, invented English paragraphs."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.prose.joint.recur.show import captions, words
from ai.training.prose.joint.run import WORK, program
from ai.training.prose.literal.catalog import prepare
from ai.training.prose.live.local import local
from ai.training.prose.live.names import Names

if TYPE_CHECKING:
    from collections.abc import Sequence


SOURCES = (
    "The village of Amber is named after Amber Creek in the hills.",
    "The village of Cedar is named after Cedar Creek in the hills.",
    "\n".join(
        f"This bridge is named after {word} Lake in the valley."
        for word in ("Oak", "Elm", "Ash")
    ),
)
PROMPTS = (
    "The village of Linden is named after",
    "The village of Orchid is named after",
    "The village near Linden is named after",
)


def examples(base: Path) -> list[Path]:
    """Treat every text as a separate article, the last with three paragraphs."""
    files = []
    for i, value in enumerate(SOURCES, 1):
        print("Document", i)
        print(value)
        file = base / f"document-{i}.txt"
        file.write_text(value + "\n", encoding="utf-8")
        files.append(file)
    return files


def display(names: Names, row: str) -> None:
    """Distinguish copying a fixed reply from a new choice after its first return."""
    data = [int(i) for i in row.split()]
    width, witnesses, length, donors = data[:4]
    print(f"Exact ending of {width} at {witnesses} sites", words(names, data[4:10]))
    if length:
        print(f"One change in {length} at {donors} sites", words(names, data[10:16]))
    else:
        print("No qualifying change. Keep the literal reply.")
    if len(data) == 16:
        print("No transfer confirmed.")
        return
    if len(data) != 51:
        raise ValueError("Incomplete ballot")
    x, y, d, extra, count = data[16:21]
    print(
        f"At {count} sites the Mass at distance {d} returns at +{extra}. "
        f"Use {names.spelling(x)!r} where the first donor used {names.spelling(y)!r}."
    )
    print("Transferred reply", words(names, data[21:27]))
    print("Append", words(names, data[21 : 21 + extra]), "and ask again.")
    width, free, nfree, linked, repeats, nlinked = data[27:33]
    print(f"New literal width {width}. Transfer gives", words(names, data[33:39]))
    print(f"Last free in {free} at {nfree} sites", words(names, data[39:45]))
    print(
        f"Link {repeats} occurrences in {linked} at {nlinked} sites",
        words(names, data[45:51]),
    )


def run(base: Path, files: Sequence[Path], prompts: Sequence[str]) -> None:
    """Build training-only tables and ask each prompt independently."""
    local(files, base)
    prepare(base, 1024, 1, check=False)
    names = Names(base)
    queries = captions(names, prompts)
    reply = subprocess.check_output(
        [program("demo"), base], input="\n".join(queries) + "\n", text=True
    )
    for prompt, answer in zip(queries, reply.splitlines(), strict=True):
        print("\n" + names.show([int(x) for x in prompt.split()]), "|")
        display(names, answer)


def main() -> None:
    """Use the constructed examples unless given ordinary training files."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--training", type=Path, action="append")
    parser.add_argument("prompt", nargs="*")
    args = parser.parse_args()
    WORK.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=WORK) as temp:
        base = Path(temp)
        run(base, args.training or examples(base), args.prompt or PROMPTS)


if __name__ == "__main__":
    main()
