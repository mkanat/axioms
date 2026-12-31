"""Continue from the first disjoint repeat disagreement in each article."""

from __future__ import annotations

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.prose.combined.run import stamp
from ai.training.prose.free.echo.force.live import METHODS, generate
from ai.training.prose.free.echo.force.read import sample
from ai.training.prose.free.echo.force.run import checked
from ai.training.prose.free.echo.witness import Training
from ai.training.prose.free.questions import Surface
from ai.training.prose.live.engine import Reader, numbers
from ai.training.prose.run import home

if TYPE_CHECKING:
    from typing import TextIO

    from ai.training.prose.free.echo.force.live import Path as Draft
    from ai.training.prose.free.echo.force.read import Request
    from ai.training.prose.live.names import Words


def pad(x: Words) -> Words:
    """Convert a live three-position answer to the on-disk spelling convention."""
    return x + (0,) * (3 - len(x)) if x else (2**32 - 1,) * 3


def record(
    item: Request,
    replies: dict[str, Draft],
    text: Surface,
    drafts: TextIO,
    steps: TextIO,
) -> None:
    """Require every first decision to agree with the original batch comparison."""
    q, d, base, changed = item
    for k in METHODS:
        draft = replies[k]
        first = draft.steps[0]
        if pad(text.original(first.before[:3])) != base:
            raise ValueError(("Initial ordinary reply", q, k))
        expected = base if k in {"three", "six"} else changed
        if pad(text.original(first.after[:3])) != expected:
            raise ValueError(("Initial intervention", q, k))
        if k not in {"three", "six"} and (d != first.d or not first.exact):
            raise ValueError(("Initial displacement", q, k))
        print(
            q.n,
            k,
            draft.result.stop,
            numbers(text.original(draft.result.words)),
            file=drafts,
            sep="\t",
        )
        for s in draft.steps:
            print(
                q.n,
                k,
                s.offset,
                s.via,
                s.d,
                int(s.generated),
                int(s.exact),
                numbers(text.original(s.before)),
                numbers(text.original(s.after)),
                file=steps,
                sep="\t",
            )


def issue(split: str, *, pilot: bool) -> None:
    """Use only original first decisions and article order to choose the panel."""
    folder = checked(split, pilot=pilot)
    source = home(pilot=pilot) / "prose" / split
    requests = list(sample(source, folder / "trials"))
    print(len(requests), "first changes", flush=True)
    with TemporaryDirectory(dir=folder) as temp, Reader(pilot=pilot) as r:
        stage = Path(temp)
        text = Surface(source, r.names)
        t = Training(r)
        with (
            (stage / "drafts.tsv").open("w", encoding="ascii") as drafts,
            (stage / "steps.tsv").open("w", encoding="ascii") as steps,
        ):
            for i, item in enumerate(requests, 1):
                choices = generate(r, t, text.show(item.q))
                record(item, choices, text, drafts, steps)
                if i % 500 == 0 or i == len(requests):
                    print(i, "completed", flush=True)
        issued = [(stage / p).replace(folder / p) for p in ("drafts.tsv", "steps.tsv")]
        stamp([folder / "issued.sha256", *issued], stage / "drafts.sha256")
        (stage / "drafts.sha256").replace(folder / "drafts.sha256")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    issue(args.split, pilot=args.pilot)
