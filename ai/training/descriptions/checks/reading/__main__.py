"""Draw, deliver and replay the preregistered anonymous readings."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.checks.ledger import read_pages
from ai.training.descriptions.checks.reading.draw import (
    PANELS,
    draw,
    exchange,
)
from ai.training.descriptions.checks.reading.inputs import (
    DATA,
    HERE,
    HOUSE,
    fingerprint,
    read,
    selected_novel,
    sources,
)
from ai.training.descriptions.checks.reading.judgments import collect, combine, recover
from ai.training.descriptions.checks.reading.packets import (
    assign,
    materials,
    seal,
)
from ai.training.descriptions.checks.reading.score import tables
from ai.training.descriptions.checks.reading.trace import check
from ai.training.descriptions.checks.reading.validate import validate

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.descriptions.checks.reading.draw import (
        Page,
        Selection,
    )
    from ai.training.descriptions.checks.reading.packets import (
        Ticket,
    )


class Study(NamedTuple):
    """All material reproducible before opening a judgment file."""

    pages: list[Page]
    selection: list[Selection]
    groups: list[list[Ticket]]

    def manifest(self, work: Path, *, check: bool) -> str:
        """Issue or check all reader files before accessing the responses."""
        cards = materials(self.selection, self.pages, self.groups)
        return seal(work, cards, check=check)

    def score(
        self, data: str, clear: set[int] | None = None, selected: set[int] | None = None
    ) -> dict[str, str]:
        """Validate all results and keep the complete anonymous answer sheet."""
        judgments = recover(self.groups, data)
        trials = combine(self.pages, self.groups, judgments)
        return tables(trials, self.groups, judgments, clear, selected)


def prepare(split: str) -> Study:
    """Make all selections by the fixed separate orders."""
    rows = list(read(split))
    selected, pools, used = draw(split, rows, PANELS)
    pages = check(split, exchange(split, rows, selected, used))
    return Study(pages, pools, assign(split, pages))


def run(split: str, stage: str) -> None:
    """Keep article text in the local workspace throughout."""
    folder = HOUSE / split
    inputs = sources(split)
    inputs += fingerprint(DATA.parent / "links" / f"{split}.pages")
    inputs += fingerprint(DATA.parent / "prose" / "overlap" / f"{split}.rows")
    seal(folder, [("inputs.sha256", inputs)], check=stage != "issue")
    study = prepare(split)
    manifest = study.manifest(folder, check=stage != "issue")
    for s in study.selection:
        print(s)
    print("packets", len(study.groups), "judgments", sum(map(len, study.groups)))
    if stage == "issue":
        seal(folder, [("packets.sha256", manifest)], check=False)
        return
    seal(folder, [("packets.sha256", manifest)], check=True)
    archive = HERE / "results" if split == "test" else folder / "results"
    if stage == "record":
        if not validate(folder, range(len(study.groups)), identity=False):
            raise ValueError("Incomplete or changed ratings")
        ratings = collect(study.groups, folder)
    else:
        ratings = (archive / "ratings.tsv").read_text(encoding="utf-8")
    clear = {p.ordinal for p in read_pages(split) if p.shared == "clear"}
    selected = selected_novel(
        split, (p.article for p in study.pages if p.panel == "ordinary")
    )
    reports = study.score(ratings, clear, selected)
    files = {
        "packets.sha256": manifest,
        "inputs.sha256": inputs,
        "pools.tsv": (folder / "pools.tsv").read_text(encoding="utf-8"),
        "ratings.tsv": ratings,
        **reports,
    }
    seal(archive, files.items(), check=stage == "replay")
    print(reports["methods.tsv"], end="")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("stage", choices=("issue", "record", "replay"))
    args = parser.parse_args()
    run(args.split, args.stage)
