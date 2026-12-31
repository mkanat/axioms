"""Describe the changed readings after scoring, splitting by actual marked returns."""

from __future__ import annotations

from collections import defaultdict

from ai.training.recurrence.reopen.reading.packets import HERE, pick, replay, sample
from ai.training.recurrence.reopen.verify import trails


def run() -> None:
    """Distinguish a first-call return from later movement or keeping literal spelling."""
    selected = pick("test")
    rows = sample("test")
    grades = replay(rows, (HERE / "ratings.tsv").read_text(encoding="ascii"))
    near = {t.row: t for t in trails("test") if t.arm == 5}
    groups: dict[str, list[list[bool]]] = defaultdict(list)
    for r, t in zip(sorted(selected), rows, strict=True):
        if t.group != selected[r][0]:
            raise ValueError("Wrong reading panel")
        if t.group == "changed":
            a, b = near[r].steps[:2]
            name = (
                "first"
                if a.offset < 6
                else "second_only"
                if b.offset < 6
                else "neither"
            )
            accepted = [grades[d].accepts() for d in t.displays if d]
            if len(accepted) != 4:
                raise ValueError("Changed comparison requires all displays")
            groups[name].append(accepted)
            if t.long and t.displays[-1] not in t.displays[:-1]:
                groups["all_differ_from_author"].append(accepted)
    print(
        "subset n Whole Prefer Near Author Near+Whole Near-Whole Near+Prefer Near-Prefer"
    )
    for name, items in groups.items():
        changes = [[int(t[2]) - int(t[i]) for t in items] for i in (0, 1)]
        print(
            name,
            len(items),
            *(sum(x) for x in zip(*items, strict=True)),
            *(d.count(j) for d in changes for j in (1, -1)),
        )


if __name__ == "__main__":
    run()
