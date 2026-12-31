"""Check whether reassignment affected the earlier panel of unusual proposals."""

from __future__ import annotations

from collections import Counter, defaultdict

from ai.training.initials.controls import marked
from ai.training.initials.inventory import omissions
from ai.training.initials.novel import labels
from ai.training.initials.reading.packet import choose
from ai.training.initials.realign.paths import WORK
from ai.training.initials.realign.writing import WRITERS, Generated, restore
from ai.training.initials.score import records
from ai.training.initials.write import EMPTY


def run() -> None:
    """Use only the previous reader study's selected coordinates and original letters."""
    n, panel = choose(records("test"), labels()[1])
    wanted = {(str(t.example.row), str(t.example.column)): t for t in panel}
    counts: dict[str, Counter[str]] = defaultdict(Counter)
    tables = restore()
    omit = omissions()
    with (WORK / "test.writing").open(encoding="utf-8") as file:
        next(file)
        for line in file:
            r, c, _, _, *values = line.removesuffix("\n").split("\t")
            row = wanted.pop((r, c), None)
            if row is None:
                continue
            shape = marked(row.example.prior, omit)
            near = tables["near"][shape].text
            for w, text in zip(WRITERS, values, strict=True):
                v = Generated.parse(text)
                count = counts[w]
                if v.pair_checked:
                    count["retained"] += 1
                    count["same_spelling"] += v.text == row.outputs["revised"]
                    count["same_mask"] += tables[w].get(shape, EMPTY).text == near
    if wanted:
        raise ValueError("Missing original proposal")
    print("original proposals", n, "selected articles", len(panel))
    print("method still_projected same_spelling same_assignment")
    for name, v in counts.items():
        print(name, v["retained"], v["same_spelling"], v["same_mask"])


if __name__ == "__main__":
    run()
