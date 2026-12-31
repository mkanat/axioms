"""Prepare isolated blind readings and bind the grades to the exact displays."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.prose.free.reading.ratings import archive, recover
from ai.training.prose.free.reading.run import hashes, status
from ai.training.prose.run import home
from ai.training.prose.scale.write.ledger import root
from ai.training.prose.scale.write.reading.design import design
from ai.training.prose.scale.write.reading.score import score

if TYPE_CHECKING:
    from ai.training.prose.scale.write.reading.design import Study

HERE = Path(__file__).parent


def assignment(s: Study) -> dict[str, str]:
    """Keep common opaque packet IDs and two separate assignment keys."""
    return {
        "manifest.tsv": hashes(s.main) + hashes(s.repeat),
        "first.tsv": s.main.assignment(),
        "second.tsv": s.repeat.assignment(),
        "choices.tsv": s.metadata(),
    }


def prepare(folder: Path, s: Study, *, issue: bool) -> None:
    """Publish the reader packets or verify them without looking at marks."""
    specs = assignment(s)
    packets = {
        f"packets/{p.name}.tsv": p.text() for p in (*s.main.packets, *s.repeat.packets)
    }
    if len(packets) != len(s.main.packets) + len(s.repeat.packets):
        raise ValueError("Overlapping reader names")
    if issue:
        (folder / "answers").mkdir(parents=True, exist_ok=True)
        (folder / "packets").mkdir(parents=True, exist_ok=True)
    for name, data in (specs | packets).items():
        dest = folder / name
        if issue and not dest.exists():
            dest.write_text(data, encoding="utf-8")
        if dest.read_bytes() != data.encode():
            raise ValueError(("Different assignment", name))
    print(s.main.digest(), s.repeat.digest(), len(packets), "packets")
    for p in s.main.panels:
        print(*p[:4], len(p.cases))


def run(mode: str, action: str) -> None:
    """Retain no corpus extracts in published grades."""
    pilot = mode == "pilot"
    split = "dev" if pilot else mode
    base = home(pilot=pilot)
    folder = root(base, split) / "reading"
    if action == "status":
        status(folder)
        return
    s = design(base, split, pilot=pilot)
    if action == "prepare":
        prepare(folder, s, issue=True)
        return
    if action == "collect":
        prepare(folder, s, issue=False)
        for title, book in (("main", s.main), ("repeat", s.repeat)):
            data = archive(book, folder / "answers")
            path = folder / f"{title}.tsv"
            if path.exists() and path.read_text(encoding="ascii") != data:
                raise ValueError(("Changed readings", title))
            path.write_text(data, encoding="ascii")
        source = folder
    elif action == "score":
        source = HERE
    else:
        raise ValueError(action)
    first = recover(s.main, (source / "main.tsv").read_text(encoding="ascii"))
    second = recover(s.repeat, (source / "repeat.tsv").read_text(encoding="ascii"))
    score(folder / "tables", s, first, second)
    print(len(first.judgments), "displays,", len(second.judgments), "reread")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("pilot", "test"))
    parser.add_argument("action", choices=("prepare", "status", "collect", "score"))
    opts = parser.parse_args()
    if opts.mode == "pilot" and opts.action not in {"prepare", "status"}:
        parser.error("Never assign pilot rows for reading")
    run(opts.mode, opts.action)
