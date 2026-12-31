"""Score joint placement, order and width at two separated positions."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.checks.ledger import Answer, read, read_pages
from ai.training.descriptions.checks.move.score import methods
from ai.training.descriptions.checks.move.two import JOINT, MODES, Two, delivery
from ai.training.descriptions.checks.requests import location, verify
from ai.training.descriptions.checks.score import publish
from ai.training.descriptions.write.breadth.selection import methods as selected
from ai.training.descriptions.write.encode import root

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path

    from ai.training.descriptions.checks.exposure import Words
    from ai.training.descriptions.checks.ledger import Page
    from ai.training.descriptions.checks.move.score import Results
    from ai.training.descriptions.checks.score import Row

FIXED = ("shared", "repeated", "wider")


class Event(NamedTuple):
    """An exact second placement may require a shift relative to the old row."""

    first: bool
    second: bool
    both: bool
    former_second: bool
    either_order: bool
    ordered: bool
    reverse_order: bool
    exact: bool


def witness(needle: Words, row: Words) -> list[int]:
    """Find all candidate positions including anticipated split words."""
    n = len(needle)
    return [i for i in range(len(row) - n + 1) if row[i : i + n] == needle]


def observe(q: Two, p: Page, mode: str, a: Answer) -> Event:
    """Ask whether the two new words travel together and share the intended order."""
    x, z = q.substitutions(mode, p.paragraph)
    y = p.label
    if (y[q.j], y[q.k]) != (p.paragraph[q.x], p.paragraph[q.z]):
        raise ValueError("Lost correspondence between source positions")
    target = y[: q.j] + x + y[q.j + 1 : q.k] + z + y[q.k + 1 :]
    left = witness(x, a.words)
    right = witness(z, a.words)
    u = q.j in left
    v = q.k + len(x) - 1 in right
    found = bool(left and right)
    exact = a.matches(target)
    if exact and not (u and v):
        raise ValueError("Exact row without both placements")
    return Event(
        u,
        v,
        u and v,
        q.k in right,
        found,
        found and left[0] < right[-1],
        found and right[0] < left[-1],
        exact,
    )


def composition(events: dict[str, Event], mode: str) -> dict[str, int]:
    """Compare the very same two changes separately and jointly within each page."""
    alone_a, alone_b = events[mode[0] + "Z"], events["X" + mode[1]]
    single_at = alone_a.first and alone_b.second
    single_exact = alone_a.exact and alone_b.exact
    joint = events[mode]
    return {
        "singles_at": single_at,
        "joint_at": joint.both,
        "both_at": single_at and joint.both,
        "singles_exact": single_exact,
        "joint_exact": joint.exact,
        "both_exact": single_exact and joint.exact,
        "only_separate": single_exact and not joint.exact,
        "only_together": joint.exact and not single_exact,
    }


def linked(events: dict[str, Event]) -> dict[str, int]:
    """Retain outcomes on the joint set of all widths and inventory-preserving swaps."""
    return {
        "four_at": all(events[key].both for key in JOINT),
        "four_exact": all(events[key].exact for key in JOINT),
        "cross_at": events["AB"].both and events["BA"].both,
        "cross_exact": events["AB"].exact and events["BA"].exact,
        "split_cross_at": events["ab"].both and events["ba"].both,
        "split_cross_exact": events["ab"].exact and events["ba"].exact,
        "ordered_every_width": all(events[key].ordered for key in JOINT),
        "all_fresh_exact": all(
            v.exact for k, v in events.items() if k not in {"XZ", "ZX"}
        ),
        "all_exact": all(v.exact for v in events.values()),
    }


def items(path: Path) -> list[Two]:
    """Read paired positions without disclosing them to the writer."""
    out = []
    with path.open(encoding="ascii") as f:
        for line in f:
            ids = line.split()
            article, j, k, x, z = map(int, ids[:5])
            out.append(Two(article, j, k, x, z, *ids[5:]))
    if len({q.article for q in out}) != len(out):
        raise ValueError("Duplicate article")
    return out


def answers(
    source: Path, dest: Path, split: str, pages: Sequence[Page], tests: Sequence[Two]
) -> dict[str, list[Results]]:
    """Require all original decisions to repeat after shuffling and renumbering."""
    sealed = methods(source, split)
    if sealed != methods(dest, split):
        raise ValueError("Missing modified deliveries")
    out = {}
    for key, method in {**{k: k for k in FIXED}, **selected("blank")}.items():
        name = f"{split}.{method}.blank.tsv"
        if name not in sealed:
            raise ValueError("Missing method")
        old = list(read(source / name, pages))
        cells: list[Results] = [{} for _ in tests]
        with (dest / name).open(encoding="utf-8") as f:
            for j, ((i, action), line) in enumerate(
                zip(delivery(tests), f, strict=True)
            ):
                cells[i][action] = Answer.parse(line, j, 0)
        for case, values in zip(tests, cells, strict=True):
            if set(values) != set(MODES) or values["XZ"] != old[case.article]:
                raise ValueError(("Missing or changed originals", key, case.article))
        out[key] = cells
    return out


def summarize(
    tests: Sequence[Two],
    pages: Sequence[Page],
    data: dict[str, list[Results]],
    base: Path,
    split: str,
) -> None:
    """Report all pages and the two possible directions of ordering separately."""
    common = {
        i
        for i, q in enumerate(tests)
        if all(data[w][i]["XZ"].matches(pages[q.article].label) for w in FIXED)
    }
    reports: dict[str, list[Row]] = defaultdict(list)
    for writer, rows in data.items():
        counts: dict[tuple[str, str, str], Counter[str]] = defaultdict(Counter)
        for i, (case, replies) in enumerate(zip(tests, rows, strict=True)):
            p = pages[case.article]
            groups = ["all", "reversed" if case.x > case.z else "same"]
            if i in common:
                groups.append("common")
            events = {m: observe(case, p, m, a) for m, a in replies.items()}
            for group in groups:
                for mode, event in events.items():
                    run = counts[("positions", group, mode)]
                    run["n"] += 1
                    run.update(event._asdict())
                for mode in JOINT:
                    run = counts[("composed", group, mode)]
                    run["n"] += 1
                    run.update(composition(events, mode))
                run = counts[("linked", group, "joint")]
                run["n"] += 1
                run.update(linked(events))
        for (panel, group, mode), stats in sorted(counts.items()):
            reports[panel].append(
                {"writer": writer, "group": group, "mode": mode, **stats}
            )
    for panel, report in reports.items():
        publish(base / f"{split}.{panel}.tsv", report)
    print(
        len(tests),
        "pages,",
        len(common),
        "common initial successes,",
        len(data),
        "writers",
    )


def run(split: str, *, pilot: bool) -> None:
    """Pair the twelve conditions and score every held-out intervention."""
    base = location(split, pilot=pilot) / "move" / "two"
    keys = base / f"{split}.questions.tsv"
    verify(base / f"{split}.inputs.sha256", keys, base / f"{split}.inputs.tsv")
    tests = items(keys)
    pages = list(read_pages(split, pilot=pilot))
    data = answers(root(pilot=pilot) / "breadth", base / "breadth", split, pages, tests)
    summarize(tests, pages, data, base, split)


if __name__ == "__main__":
    cmd = argparse.ArgumentParser(description=__doc__)
    cmd.add_argument("split", choices=("dev", "test"))
    cmd.add_argument("--pilot", action="store_true")
    args = cmd.parse_args()
    run(args.split, pilot=args.pilot)
