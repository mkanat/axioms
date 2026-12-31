"""Prepare independent readings of complete sentences and of endings in isolation."""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from typing import TYPE_CHECKING

from ai.training.completion.evaluate import key
from ai.training.insertion.run import Trace
from ai.training.insertion.study import HERE, OUT, trials

if TYPE_CHECKING:
    from ai.training.insertion.run import Result

BLIND = OUT / "blind"
TASKS = {"whole": "012", "match": "AB?", "strict": "01"}
type Group = tuple[tuple[str, Result], tuple[str, Result]]
type Ratings = dict[str, tuple[str, str]]


def versions() -> list[tuple[str, Result]]:
    """Keep the original and screened answers in the follow-up reading."""
    result: list[tuple[str, Result]] = []
    for i, (p, records) in enumerate(trials()):
        row = json.loads((OUT / f"repeat-{i:02d}.json").read_text(encoding="utf-8"))
        if row["prompt"] != key(p):
            raise ValueError("Different prompt")
        pair: Result = {}
        if "inside" in records:
            pair["inside"] = records["inside"]
        if row["traces"]:
            pair["screened"] = Trace(*row["traces"])
        result.append((p, pair))
    return result


def groups(*, again: bool = False) -> list[Group]:
    """Pair the independently generated openings only after construction."""
    data = versions() if again else trials()
    return list(zip(data[::2], data[1::2], strict=True))


def question(a: str, b: str, ending: str) -> str:
    """Give a single ending the same key regardless of who produced it."""
    return "\t".join((*sorted((a, b)), ending))


def status(group: Group, method: str) -> str:
    """Exclude missing, identical and literal answers before judging assignment."""
    (p, a), (q, b) = group
    if method not in a or method not in b:
        return "missing"
    first, second = a[method].ending, b[method].ending
    if first == second:
        return "same"
    changed = {
        word
        for x, y in zip(p.casefold().split(), q.casefold().split(), strict=True)
        if x != y
        for word in (x, y)
    }
    if not changed.isdisjoint(first.split() + second.split()):
        return "literal"
    return "eligible"


def items(task: str, *, again: bool = False) -> list[set[str]]:
    """Show no more than one version of a pair in a reader's panel."""
    previous = ratings("whole", again=again) if task == "strict" else {}
    result: list[set[str]] = []
    others: list[tuple[int, str]] = []
    approved: set[str] = set()
    for i, group in enumerate(groups(again=again)):
        rows: set[str] = set()
        for (p, records), (q, _) in (group, group[::-1]):
            for m, trace in records.items():
                sentence = f"{p} {trace.ending}"
                if task == "whole":
                    rows.add(sentence)
                elif task == "match":
                    if status(group, m) == "eligible":
                        rows.add(question(p, q, trace.ending))
                elif previous[key(sentence)] == ("2", "2"):
                    approved.add(sentence)
                    rows.add(sentence)
                    rows.add(f"{q} {trace.ending}")
                else:
                    others.append((i, sentence))
        result.append(rows)
    remaining = len(approved)
    for i, text in sorted(set(others), key=lambda pair: key("again/" + pair[1])):
        if not remaining:
            break
        if text not in result[i]:
            result[i].add(text)
            remaining -= 1
    return result


def reverse(task: str, judge: str, label: str) -> bool:
    """For matching, give one reader the opposite prompt order from the other."""
    return task == "match" and int(key("flip/" + label), 16) % 2 == int(judge == "b")


def panels(task: str, judge: str, *, again: bool = False) -> dict[str, list[str]]:
    """Shuffle exact displays and distribute repeated openings across readers."""
    sets = items(task, again=again)
    n = max(map(len, sets))
    result: dict[str, list[str]] = defaultdict(list)
    for i, subset in enumerate(sets):
        order = sorted(range(n), key=lambda j: key(f"panel/{judge}/{i}/{j}"))
        rows = sorted(subset, key=lambda s: key(f"task/{judge}/{s}"))
        for j, row in zip(order, rows, strict=False):
            label = key(row)
            shown = row
            if reverse(task, judge, label):
                p, q, ending = row.split("\t")
                shown = f"{q}\t{p}\t{ending}"
            prefix = "again-" if again else ""
            name = f"{prefix}{task}-{judge}-{j:02d}"
            result[name].append(f"{label}\t{shown}")
    for name, lines in result.items():
        lines.sort(key=lambda line: key(f"order/{name}/{line}"))
    return dict(sorted(result.items()))


def display(task: str, *, again: bool = False) -> None:
    """Save the label-free test material separately from the construction ledger."""
    BLIND.mkdir(exist_ok=True, parents=True)
    for judge in ("a", "b"):
        files = panels(task, judge, again=again)
        for name, lines in files.items():
            (BLIND / f"{name}.tsv").write_text(
                "\n".join(lines) + "\n", encoding="utf-8"
            )
        print(task, judge, len(files), sum(map(len, files.values())))


def check(grade: str, task: str) -> str:
    """Require exactly one symbol from the promised set of labels."""
    if len(grade) != 1 or grade not in TASKS[task]:
        raise ValueError(f"Unexpected {task} label {grade!r}")
    return grade


def collect(task: str, *, again: bool = False) -> None:
    """Check each reader file and save the two judgments in canonical order."""
    columns: list[dict[str, str]] = []
    for judge in ("a", "b"):
        marked: dict[str, str] = {}
        for name, lines in panels(task, judge, again=again).items():
            expected = {row.split("\t")[0] for row in lines}
            data = (BLIND / f"{name}.ratings").read_text(encoding="utf-8")
            for row in data.splitlines():
                label, answer = row.split("\t")
                if label in marked:
                    raise ValueError(f"Repeated {label}")
                expected.remove(label)
                grade = check(answer, task)
                if reverse(task, judge, label):
                    grade = {"A": "B", "B": "A", "?": "?"}[grade]
                marked[label] = grade
            if expected:
                raise ValueError(f"Missing {name} ratings {expected}")
        columns.append(marked)
    a, b = columns
    if a.keys() != b.keys():
        raise ValueError("Different reader coverage")
    rows = [f"{label}\t{a[label]}\t{b[label]}\n" for label in sorted(a)]
    prefix = "again-" if again else ""
    (HERE / f"{prefix}{task}.tsv").write_text("".join(rows), encoding="utf-8")


def ratings(task: str, *, again: bool = False) -> Ratings:
    """Require the stored ratings to correspond exactly to regenerated displays."""
    expected = {key(text) for group in items(task, again=again) for text in group}
    prefix = "again-" if again else ""
    data = (HERE / f"{prefix}{task}.tsv").read_text(encoding="utf-8")
    marked = {}
    for row in data.splitlines():
        label, a, b = row.split("\t")
        expected.remove(label)
        marked[label] = check(a, task), check(b, task)
    if expected:
        raise ValueError(f"Missing ratings for {expected}")
    return marked


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tasks", choices=tuple(TASKS), nargs="+")
    parser.add_argument("--collect", action="store_true")
    parser.add_argument("--again", action="store_true")
    args = parser.parse_args()
    for task_name in args.tasks:
        if args.collect:
            collect(task_name, again=args.again)
        else:
            display(task_name, again=args.again)
