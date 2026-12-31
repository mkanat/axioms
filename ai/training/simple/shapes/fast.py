"""Issue the same proposals as the Python writer, with a compiled ballot."""

from __future__ import annotations

import argparse
import hashlib
import subprocess
from itertools import islice
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.simple.shapes.align import Move
from ai.training.simple.shapes.extend import sites
from ai.training.simple.shapes.observe import load
from ai.training.simple.shapes.rows import ARTICLES, HERE, TASKS, WORK
from ai.training.simple.shapes.write import (
    ROLES,
    Writer,
    compact,
    direct,
    inputs,
    movement,
)

if TYPE_CHECKING:
    from collections.abc import Iterable, Sequence
    from typing import TextIO

    from ai.training.simple.shapes.ballot import Site
    from ai.training.simple.shapes.observe import Material
    from ai.training.simple.shapes.rows import Query, Words


class Inventory:
    """Use ascending Mass IDs so spelling order breaks ties identically."""

    def __init__(self, work: Path) -> None:
        """Recover observed Masses without the reserved answers."""
        with (work / "counts.tsv").open(encoding="utf-8") as f:
            self.masses = ["", *sorted(line.split("\t", 1)[0] for line in f)]
        self.ids = {word: i for i, word in enumerate(self.masses)}

    def encode(self, text: Words) -> str:
        """Assign each distinct unfamiliar Mass a fresh local number."""
        unseen: dict[str, int] = {}
        out = [str(len(text))]
        for w in text:
            if w in self.ids:
                out.append(str(self.ids[w]))
            else:
                fresh = 2 * (len(self.ids) + len(unseen)) + int(w.isalpha())
                out.append(str(unseen.setdefault(w, fresh)))
        return " ".join(out)

    def claims(
        self, out: TextIO, left: Iterable[Site], right: Iterable[Site], tag: int
    ) -> None:
        """Send the flanks of each observation in both directions."""
        for a, b in zip(left, right, strict=True):
            if (a.before, a.after) != (b.after, b.before):
                raise ValueError("Different directions")
            fields = a.left, a.right, b.left, b.right, a.before, a.after
            print(tag, a.page, b.page, *(self.encode(f) for f in fields), file=out)

    def prepare(self, data: Material, work: Path, source: Path) -> None:
        """Encode all placements from the direct and extended alignments once."""
        extra = work / "extended.tsv"
        with source.open("w", encoding="ascii") as out:
            print(self.ids[data.end], len(self.masses) - 1, file=out)
            for word in self.masses[1:]:
                print(int(word.isalpha()), int(data.distinctive((word,))), file=out)
            self.claims(out, direct(data, split=True), direct(data, split=False), 0)
            self.claims(out, sites(extra, split=True), sites(extra, split=False), 1)

    def decode(self, s: str) -> Move | None:
        """Convert a proposed change to the case-folded literal words."""
        m = movement(s)
        if m is None:
            return None
        return Move(m.first, m.stop, tuple(self.masses[int(w)] for w in m.insert))

    def publish(
        self,
        table: Path,
        queries: Sequence[Query],
        path: Path,
        check: Writer | None = None,
    ) -> str:
        """Require all and only these questions in source order before publication."""
        with table.open(encoding="ascii") as f, path.open("w", encoding="utf-8") as out:
            print("page", "text", *ROLES, sep="\t", file=out)
            for i, (q, line) in enumerate(zip(queries, f, strict=True)):
                k, *responses = line.rstrip("\n").split("\t")
                if k != str(i) or len(responses) != len(ROLES):
                    raise ValueError("Mismatched prompts")
                proposals = [self.decode(r) for r in responses]
                if check is not None:
                    ref = check.write(q.text)
                    for name, m in zip(ROLES, proposals, strict=True):
                        if m != ref[name]:
                            raise ValueError((k, name, m, ref[name]))
                print(
                    q.key,
                    " ".join(q.text),
                    *map(compact, proposals),
                    sep="\t",
                    file=out,
                )
        with path.open("rb") as stream:
            return hashlib.file_digest(stream, "sha256").hexdigest()


def compile_writer(tmp: Path) -> Path:
    """Build the standalone program. No author files are arguments to it."""
    program = tmp / "issue"
    subprocess.run(
        [
            "g++",
            "-std=c++20",
            "-Wall",
            "-Wextra",
            "-Werror",
            "-O3",
            HERE / "issue.cpp",
            "-o",
            program,
        ],
        check=True,
    )
    return program


def write_lines(questions: Iterable[Query], inventory: Inventory, path: Path) -> None:
    """Make the available positions explicit for each query."""
    with path.open("w", encoding="ascii") as f:
        for i, q in enumerate(questions):
            print(i, inventory.encode(q.text), file=f)


def run(part: str, verify: int = 0) -> None:
    """Publish a full set of outputs or conduct a pilot comparison without publishing."""
    folder = WORK / part
    folder.mkdir(parents=True, exist_ok=True)
    data = load()
    inventory = Inventory(WORK)
    with TemporaryDirectory(dir=WORK) as job:
        tmp = Path(job)
        source = tmp / "catalog"
        inventory.prepare(data, WORK, source)
        program = compile_writer(tmp)
        raw = tmp / "received"
        stream = tmp / "visible"
        issued = []
        for task in TASKS[:2] if part == "prompts" else TASKS:
            split = task.startswith("split")
            lines = inputs(part, task, data.end)
            queries = list(islice(lines, verify)) if verify else list(lines)
            write_lines(queries, inventory, stream)
            subprocess.run(
                [program, source, "split" if split else "join", stream, raw], check=True
            )
            check = Writer(data, WORK, split=split) if verify else None
            out = tmp / f"{task}.answers.tsv"
            fingerprint = inventory.publish(raw, queries, out, check)
            if verify:
                print(task, len(queries), "verified", flush=True)
                del check
            else:
                out = out.replace(folder / out.name)
                print(out, fingerprint, flush=True)
                issued.append(f"{fingerprint}  {out}")
        if not verify:
            (folder / "outputs.sha256").write_text(
                "\n".join(issued) + "\n", encoding="utf-8"
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=(*ARTICLES, "prompts"))
    parser.add_argument(
        "--verify",
        type=int,
        default=0,
        help="verify the first N against the direct writer without publishing",
    )
    args = parser.parse_args()
    run(args.part, args.verify)
