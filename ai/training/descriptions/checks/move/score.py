"""Separate movement of the new Mass from recovery of the surrounding words."""

from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.checks.exposure import present
from ai.training.descriptions.checks.ledger import Answer, read, read_pages
from ai.training.descriptions.checks.move.probes import CONDITIONS, Question, delivery
from ai.training.descriptions.checks.requests import location, verify
from ai.training.descriptions.checks.score import publish
from ai.training.descriptions.write.encode import root

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence
    from pathlib import Path

    from ai.training.descriptions.checks.exposure import Words
    from ai.training.descriptions.checks.ledger import Page
    from ai.training.descriptions.checks.score import Row

type Results = dict[str, Answer]
type Panel = tuple[str, str]
type Counts = dict[Panel, Counter[str]]
BASES = ("shared", "donor", "repeated", "wider")


def questions(path: Path) -> list[Question]:
    """Read only the scorer's separate keys, never exposed to the writer."""
    with path.open(encoding="utf-8") as f:
        rows = csv.DictReader(f, delimiter="\t")
        return [
            Question(
                int(d["article"]),
                int(d["x"]),
                int(d["z"]),
                int(d["j"]),
                d["joined"],
                d["left"],
                d["right"],
                int(d["frequency_x"]),
                int(d["frequency_z"]),
            )
            for d in rows
        ]


def unpack(path: Path, cases: Sequence[Question]) -> list[Results]:
    """Recover all within-page contrasts without giving the writer their relationship."""
    groups: list[Results] = [{} for _ in cases]
    with path.open(encoding="utf-8") as f:
        for n, ((name, i), line) in enumerate(zip(delivery(cases), f, strict=True)):
            groups[i][name] = Answer.parse(line, n, 0)
    return groups


def trial(
    cases: Sequence[Question], pages: Sequence[Page], path: Path, source: Path
) -> list[Results]:
    """Verify reissued originals even though their order and numbering have changed."""
    originals = list(read(source / path.name, pages))
    answers = unpack(path, cases)
    for item, row in zip(cases, answers, strict=True):
        if row["original"] != originals[item.article]:
            raise ValueError(("Unmodified source changed", path, item))
        if set(row) != set(CONDITIONS):
            raise ValueError("Unpaired comparison")
    return answers


class Observation(NamedTuple):
    """Measure the new placement, the whole response and the unchanged alternative."""

    placed: bool
    anywhere: bool
    exact: bool
    kept: bool
    old_word: bool
    finished: bool


class Reference(NamedTuple):
    """Either the complete editor row or an original writer response."""

    target: Words
    start: int


def measure(
    item: Question, source: Words, ref: Reference, mode: str, result: Answer
) -> Observation:
    """Only X should change. The position is relative to the start of the short row."""
    a = item.replacement(mode, source)
    row, j = ref
    expected = row if mode.startswith("other") else row[:j] + a + row[j + 1 :]
    return Observation(
        result.words[j : j + len(a)] == a,
        present(a, result.words),
        result.matches(expected),
        result.matches(row),
        result.words[j : j + 1] == row[j : j + 1],
        result.state == "end",
    )


def joint(events: dict[str, Observation]) -> dict[str, int]:
    """Require the same page to get both slot choices right."""
    a, b = events["one"], events["two"]
    x, z = events["other_one"], events["other_two"]
    swap = events["swap"]
    return {
        "original_exact": events["original"].exact,
        "both_widths_at": a.placed and b.placed,
        "one_at": a.placed,
        "two_at": b.placed,
        "one_only_at": a.placed and not b.placed,
        "two_only_at": b.placed and not a.placed,
        "one_only_exact": a.exact and not b.exact,
        "two_only_exact": b.exact and not a.exact,
        "one_at_only_wanted": a.placed and not x.placed,
        "one_at_only_other": x.placed and not a.placed,
        "two_at_only_wanted": b.placed and not z.placed,
        "two_at_only_other": z.placed and not b.placed,
        "both_widths_exact": a.exact and b.exact,
        "selective_position": a.placed and b.placed and not x.placed and not z.placed,
        "controls_exact": x.exact and z.exact,
        "four_exact": a.exact and b.exact and x.exact and z.exact,
        "swap_at": swap.placed,
        "swap_kept_at": swap.old_word,
        "swap_exact": swap.exact,
        "swap_kept": swap.kept,
        "all_exact": all(e.exact for e in events.values()),
    }


def samples(
    item: Question, p: Page, answers: Results, *, first: bool, common: bool
) -> Iterator[tuple[str, Reference]]:
    """Keep the unconditional sample and two explicit kinds of conditioning."""
    ref = Reference(p.label, item.j)
    yield "author", ref
    if first:
        yield "first_spelling", ref
    if common:
        yield "common_original", ref
    if p.shared == "clear":
        yield "clear", ref
    if item.j + 1 < len(p.label):
        yield "shift_followers", ref
    a, b = item.frequency_x, item.frequency_z
    if min(a, b) > 0 and max(a, b) <= 2 * min(a, b):
        yield "matched_frequency", ref
    yield "earlier_x" if item.x < item.z else "later_x", ref
    original = answers["original"]
    if original.matches(p.label):
        yield "correct_before", ref
    x, z = p.paragraph[item.x], p.paragraph[item.z]
    if (
        original.state == "end"
        and original.words.count(x) == 1
        and z not in original.words
    ):
        yield "own", Reference(original.words, original.words.index(x))


def count(
    cases: Sequence[Question],
    pages: Sequence[Page],
    answers: Sequence[Results],
    common: set[int],
) -> tuple[Counts, list[dict[str, int]]]:
    """Sum individual placements as well as linked outcomes over each original page."""
    out: Counts = defaultdict(Counter)
    flags = []
    used: set[str] = set()
    for item, row in zip(cases, answers, strict=True):
        p = pages[item.article]
        x = p.paragraph[item.x]
        for name, ref in samples(
            item, p, row, first=x not in used, common=item.article in common
        ):
            stats = {
                mode: measure(item, p.paragraph, ref, mode, row[mode])
                for mode in CONDITIONS
            }
            for mode, v in stats.items():
                group = out[(name, mode)]
                group["n"] += 1
                group["placed"] += v.placed
                group["anywhere"] += v.anywhere
                group["exact"] += v.exact
                group["kept"] += v.kept
                group["old_word"] += v.old_word
                group["finished"] += v.finished
            together = out[(name, "joint")]
            together["n"] += 1
            events = joint(stats)
            together.update(events)
            if name == "author":
                flags.append(events)
        used.add(x)
    return out, flags


def common_originals(
    cases: Sequence[Question],
    pages: Sequence[Page],
    originals: Sequence[Sequence[Results]],
) -> set[int]:
    """Compare a fixed set of writers on one common set of successes."""
    if not originals or any(len(answers) != len(cases) for answers in originals):
        raise ValueError("Missing answers")
    return {
        c.article
        for i, c in enumerate(cases)
        if all(a[i]["original"].matches(pages[c.article].label) for a in originals)
    }


def paired(
    cases: Sequence[Question],
    common: set[int],
    old: Sequence[dict[str, int]],
    new: Sequence[dict[str, int]],
) -> Iterator[Row]:
    """Count exact paired changes in the same pages before and after selection."""
    groups: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    for c, a, b in zip(cases, old, new, strict=True):
        if a.keys() != b.keys():
            raise ValueError("Incompatible scoring")
        labels = ["author"]
        if c.article in common:
            labels.append("common_original")
        for event, u in a.items():
            v = b[event]
            for group in labels:
                out = groups[(group, event)]
                out["n"] += 1
                out["old"] += u
                out["new"] += v
                out["gain"] += v and not u
                out["loss"] += u and not v
    for (group, event), stats in sorted(groups.items()):
        if stats["new"] - stats["old"] != stats["gain"] - stats["loss"]:
            raise ValueError("Inconsistent paired outcomes")
        yield {"group": group, "event": event, **stats}


def methods(base: Path, split: str) -> list[str]:
    """Require matched methods in the original and intervention manifests."""
    files = verify(base / f"{split}.blank.sha256")
    if any(f.parent != base.resolve() for f in files):
        raise ValueError("Manifest refers to a different run")
    return sorted(f.name for f in files if f.name.endswith(".blank.tsv"))


def deliveries(
    source: Path, dest: Path, split: str, prefix: str
) -> list[tuple[str, Path, Path]]:
    """Pair all methods within one sealed batch."""
    names = methods(dest, split)
    if not names or names != methods(source, split):
        raise ValueError("Missing writer or extra answers")
    return [(prefix + name.split(".")[1], dest / name, source) for name in names]


def run(split: str, *, pilot: bool, breadth: bool = False) -> None:
    """Emit concise placement and joint panels with no source text."""
    base = location(split, pilot=pilot) / "move"
    dest = base / "answers"
    source = root(pilot=pilot)
    verify(
        base / f"{split}.inputs.sha256",
        base / f"{split}.inputs.tsv",
        base / f"{split}.questions.tsv",
    )
    pages = list(read_pages(split, pilot=pilot))
    cases = questions(base / f"{split}.questions.tsv")
    panels: list[Row] = []
    combined: list[Row] = []
    comparisons: list[Row] = []
    files = deliveries(source, dest, split, "")
    if breadth:
        files.extend(
            deliveries(source / "breadth", base / "breadth", split, "breadth-")
        )
    refs = {
        base_name: trial(cases, pages, dest / f"{split}.{base_name}.blank.tsv", source)
        for base_name in BASES
    }
    common = common_originals(cases, pages, list(refs.values()))
    flags: dict[str, list[dict[str, int]]] = {}
    for method, path, source_folder in files:
        if method in flags:
            raise ValueError("Duplicate writer")
        answers = refs.get(method) or trial(cases, pages, path, source_folder)
        totals, flags[method] = count(cases, pages, answers, common)
        for (group, mode), results in sorted(totals.items()):
            record: Row = {"writer": method, "group": group}
            if mode == "joint":
                combined.append({**record, **results})
            else:
                panels.append({**record, "mode": mode, **results})
    for base_name in (*BASES, *(n for n in flags if n.endswith("_raw"))):
        for method, scores in flags.items():
            if method == base_name or (
                base_name not in BASES and base_name != method + "_raw"
            ):
                continue
            for stats in paired(cases, common, flags[base_name], scores):
                comparisons.append({"base": base_name, "writer": method, **stats})
    publish(base / f"{split}.positions.tsv", panels)
    publish(base / f"{split}.joint.tsv", combined)
    publish(base / f"{split}.paired.tsv", comparisons)
    print(
        len(files),
        "methods,",
        len(cases),
        "unchanged replays per method,",
        len(panels),
        "comparisons",
    )


if __name__ == "__main__":
    cmd = argparse.ArgumentParser(description=__doc__)
    cmd.add_argument("split", choices=("dev", "test"))
    cmd.add_argument("--pilot", action="store_true")
    cmd.add_argument("--breadth", action="store_true")
    args = cmd.parse_args()
    run(args.split, pilot=args.pilot, breadth=args.breadth)
