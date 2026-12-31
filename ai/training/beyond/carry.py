"""Separate a required Mass from the ranking used when naming it."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from functools import lru_cache
from typing import TYPE_CHECKING

from ai.training.beyond.audit import audit
from ai.training.beyond.judge import batches
from ai.training.beyond.run import Attempt, Frame, Sentence, Writer
from ai.training.beyond.score import ratings, register, rows
from ai.training.beyond.study import OUT, Record, record
from ai.training.completion.evaluate import key

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.beyond.judge import Grouped
    from ai.training.beyond.run import Window
    from ai.training.beyond.score import Rows, Scores

RULES = ("move", "echo", "align", "repeat")
ARMS = (*RULES, *("blank-" + rule for rule in RULES))
FOLDER = OUT / "carry"


def source() -> Iterator[tuple[str, Record, Record]]:
    """Use only the original 135 attempts, including their missing outputs."""
    for panel in ("one", "two", "test"):
        groups = rows(panel)
        for a, b in zip(groups["move"], groups["repeat"], strict=True):
            if (a.case, a.x, a.y, a.first) != (b.case, b.x, b.y, b.first):
                raise ValueError("Mismatched previous sentence")
            yield panel, a, b


def first(writer: Writer, row: Record) -> Sentence:
    """Recover the existing first addition and its four witness positions."""
    body = tuple(writer.table.encode(row.first.split()[:-1]))
    sites = tuple(map(int, row.sites.split("/")[0].split(",")))
    return Sentence(body, sites[:2], sites[2:])


def extend(writer: Writer, row: Record, window: Window, arm: str) -> Record:
    """Vary naming, ranking and prior alignment independently."""
    table = writer.table
    one = first(writer, row)
    previous = one.words[one.words.index(writer.comma) + 2 :]
    prior = tuple(table.encode(row.prompt.split()[:-1]))
    rule = arm.removeprefix("blank-")
    named = rule in {"echo", "repeat"}
    frame = Frame(
        previous if rule == arm else (0,),
        writer.distinctive(prior + one.words),
        {writer.book(p) for p in one.sites},
        mobile=True,
        align_first=rule in {"align", "repeat"},
    )
    second = writer.join(window, frame, named=named)
    attempt = Attempt(table.ids[row.x], window.x, one, second)
    outcome = record(
        writer, row.case, row.prompt, "repeat" if named else "move", attempt
    )
    return outcome._replace(method=arm)


def write() -> None:
    """Reconstruct both published arms byte-for-byte alongside new choices."""
    writer = Writer.open()
    context = lru_cache(maxsize=4)(writer.context)
    FOLDER.mkdir(parents=True, exist_ok=True)
    with (FOLDER / "ledger.tsv").open("w", encoding="utf-8") as output:
        for panel, a, b in source():
            if a.first and (not a.second or not a.y):
                raise ValueError("Move is missing its first witnesses or origin")
            for arm in ARMS:
                row = (
                    extend(writer, a, context(writer.table.ids[a.y]), arm)
                    if a.first
                    else a._replace(method=arm)
                )
                if (arm == "move" and row != a) or (arm == "repeat" and row != b):
                    raise ValueError(f"Failed to reproduce {panel} {row.case} {arm}")
                print(*row._replace(case=panel + "/" + row.case), sep="\t", file=output)
            output.flush()
            print(panel, a.case, flush=True)


def read() -> Rows:
    """Check the common first sentence and original outputs in the ledger."""
    result: Rows = defaultdict(list)
    lines = iter((FOLDER / "ledger.tsv").read_text(encoding="utf-8").splitlines())
    for panel, a, b in source():
        for arm in ARMS:
            row = Record(*next(lines).split("\t"))
            case = panel + "/" + a.case
            if (row.case, row.method, row.x, row.y, row.first) != (
                case,
                arm,
                a.x,
                a.y,
                a.first,
            ):
                raise ValueError("Different prior sentence or origin")
            if arm in {"move", "repeat"} and row._replace(case=a.case) != (
                a if arm == "move" else b
            ):
                raise ValueError("Earlier result changed")
            if row.second and (row.y in row.second.split()) != (
                arm.removeprefix("blank-") in {"echo", "repeat"}
            ):
                raise ValueError("Naming mismatch")
            result[arm].append(row)
    if next(lines, None) is not None or len(result["move"]) != 135:
        raise ValueError("Unexpected ledger size")
    return result


def display(row: Record) -> str:
    """Hide the opening, origin and rule."""
    return f"{row.first}\t{row.second}" if row.second else ""


def reading(records: Rows, *, blind: bool) -> Scores:
    """Send at most one version of a first sentence to each reader."""
    grouped: Grouped = defaultdict(dict)
    for items in records.values():
        for r in items:
            register(grouped[r.first], display(r))
    tasks = batches(grouped, n=max(map(len, grouped.values())))
    if blind:
        print("Batches", list(map(len, tasks)))
        for j, batch in enumerate(tasks):
            (FOLDER / f"task{j}.tsv").write_text(
                "".join(f"{k}\t{batch[k]}\n" for k in sorted(batch)), encoding="utf-8"
            )
        return {}
    return ratings(
        "carry", {tag: text for batch in tasks for tag, text in batch.items()}
    )


def outcome(row: Record, grades: Scores) -> str:
    """Require agreement separately for each digit. Leave failures empty."""
    if not row.second:
        return ""
    a, b = grades[key(display(row))]
    return "".join("1" if u == v == "1" else "0" for u, v in zip(a, b, strict=True))


def matched(left: list[Record], right: list[Record], grades: Scores) -> Counter[str]:
    """Count additions and losses among common completions, first arm relative to second."""
    counts: Counter[str] = Counter()
    for a, b in zip(left, right, strict=True):
        if not a.second or not b.second:
            continue
        if a.case != b.case or a.first != b.first:
            raise ValueError("Mismatched opening")
        p, q = outcome(a, grades), outcome(b, grades)
        counts["n"] += 1
        counts["same"] += a.second == b.second
        counts["gained"] += p[2] > q[2]
        counts["lost"] += p[2] < q[2]
        counts["both"] += p[2] == q[2] == "1"
        counts["readable gained"] += p[1] > q[1]
        counts["readable lost"] += p[1] < q[1]
    return counts


def same_column(row: Record) -> bool:
    """Check where the visible new origin sits relative to B and C starts."""
    previous = row.first.split(" , ", 1)[1].split()[1:-1]
    current = row.second.split(" , ", 1)[0].split()
    return row.y in current and previous.index(row.y) == current.index(row.y)


def report(records: Rows, grades: Scores) -> None:
    """Preserve attempted denominators and compare single changes separately."""
    unique: set[str] = set()
    representatives: set[str] = set()
    for r in records["move"]:
        if r.first and r.first not in unique:
            representatives.add(r.case)
            unique.add(r.first)
    for arm, items in records.items():
        counts: Counter[str] = Counter()
        for r in items:
            code = outcome(r, grades)
            if not code:
                continue
            counts["made"] += 1
            counts["S1"] += code[0] == "1"
            counts["S2"] += code[1] == "1"
            counts["both"] += code[:2] == "11"
            counts["connected"] += code[2] == "1"
            counts["same y column"] += same_column(r)
            counts[r.case.split("/")[0]] += code[2] == "1"
            counts["distinct first"] += code[2] == "1" and r.case in representatives
        print(arm, dict(counts))
    print("distinct S1", len(unique))
    for arm in RULES:
        print(
            arm,
            "vs blank",
            dict(matched(records[arm], records["blank-" + arm], grades)),
        )
    for prefix in ("", "blank-"):
        for a, b in (
            ("echo", "move"),
            ("repeat", "align"),
            ("repeat", "echo"),
            ("align", "move"),
            ("repeat", "move"),
        ):
            x, y = prefix + a, prefix + b
            print(x, "vs", y, dict(matched(records[x], records[y], grades)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("write", "blind", "score", "audit"))
    action = parser.parse_args().action
    if action == "write":
        write()
    elif action == "audit":
        audit(Writer.open(), read())
    else:
        selected = read()
        grades = reading(selected, blind=action == "blind")
        if action == "score":
            report(selected, grades)
