"""Write and save complete drafts before examining possible continuations."""

from __future__ import annotations

import argparse
import time
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.combined.run import stamp
from ai.training.prose.free.continue_text import advance, writers
from ai.training.prose.free.questions import Surface
from ai.training.prose.free.sample import GROUPS, read
from ai.training.prose.live.engine import Reader
from ai.training.prose.live.write import Length, write
from ai.training.prose.run import home

if TYPE_CHECKING:
    from typing import TextIO

    from ai.training.prose.free.continue_text import Writer
    from ai.training.prose.free.questions import Prompt
    from ai.training.prose.live.write import Draft


class Outputs(NamedTuple):
    """Written positions in one file. Explanations in another."""

    words: TextIO
    steps: TextIO

    def record(self, n: int, d: Draft, surface: Surface) -> None:
        """Keep the full proposed tokens and distinguish how many were used."""
        continuation = " ".join(map(str, surface.original(d.words)))
        print(n, d.stop, continuation, sep="\t", file=self.words)
        offset = 0
        for step in d.steps:
            choice = step.decision
            e = step.evidence.one
            print(
                n,
                offset,
                choice.via,
                choice.origin,
                e.width,
                e.sites,
                e.pages,
                len(step.taken),
                " ".join(map(str, surface.original(choice.reply))),
                sep="\t",
                file=self.steps,
            )
            offset += len(step.taken)


def single(reader: Reader, prompt: Prompt, w: Writer) -> Draft:
    """Run a writer in isolation to verify that sharing changes no decision."""
    older = () if w.omit_previous else prompt.earlier
    return write(
        reader, prompt.prefix, w.rule, earlier=older, length=Length(36, w.stride)
    )


def run_panel(
    reader: Reader, surface: Surface, folder: Path, methods: list[Writer]
) -> None:
    """Publish all streams from a temporary directory after all decisions."""
    sample = list(read(folder / "openings.tsv"))
    start = time.monotonic()
    with TemporaryDirectory(dir=folder) as tmp:
        stage = Path(tmp)
        with ExitStack() as stack:

            def open_output(key: str) -> TextIO:
                return stack.enter_context(
                    (stage / f"{key}.tsv").open("w", encoding="ascii")
                )

            files = {
                w.name: Outputs(open_output(w.name), open_output(w.name + ".steps"))
                for w in methods
            }
            for i, o in enumerate(sample):
                q = surface.show(o)
                drafts = advance(reader, q, methods)
                for w in methods:
                    d = drafts[w.name]
                    if i % 251 == 0 and single(reader, q, w) != d:
                        raise ValueError(("Failed replay", o.n, w.name))
                    files[w.name].record(o.n, d, surface)
                if (i + 1) % 250 == 0 or i + 1 == len(sample):
                    print(
                        folder.name,
                        i + 1,
                        len(sample),
                        round(time.monotonic() - start, 1),
                        "s",
                        flush=True,
                    )
        issued = [p.replace(folder / p.name) for p in sorted(stage.glob("*.tsv"))]
        stamp([folder / "openings.tsv", *issued], stage / "issued.sha256")
        (stage / "issued.sha256").replace(folder / "issued.sha256")


def run(split: str, panels: list[str], *, pilot: bool) -> None:
    """Open the same reader as for a user prompt. Start every panel from its questions."""
    base = home(pilot=pilot)
    methods = writers(pilot=pilot)
    with Reader(pilot=pilot) as reader:
        surface = Surface(base / "prose" / split, reader.names)
        for group in panels:
            run_panel(reader, surface, base / "prose" / "free" / split / group, methods)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--panel", choices=GROUPS, action="append")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("Use dev only for pilot")
    run(args.split, args.panel or list(GROUPS), pilot=args.pilot)
