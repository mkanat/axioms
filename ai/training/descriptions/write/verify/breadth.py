"""Check the additional selected writers using physical scans on the original sample."""

from __future__ import annotations

import argparse
import hashlib
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.descriptions.write.verify.broader import Study
from ai.training.descriptions.write.verify.load import (
    DATA,
    ROOT,
    Pairs,
    Request,
    numbers,
    sample,
    traces,
)
from ai.training.descriptions.write.verify.run import inspect, numbered
from ai.training.descriptions.write.verify.votes import Answer

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.descriptions.write.verify.load import Key, Samples
    from ai.training.descriptions.write.verify.positions import Words

SELECTED = {"blank": "linked_positions", "prefix": "tail"}


def variants(stage: str) -> list[str]:
    """Specify the expected ledger inventory independently of the delivered files."""
    common = ["shared", "repeated", "wider", "three", "displaced", "broad", "unaltered"]
    paired = [
        "linked",
        "common",
        "positions",
        "origins",
        "linked_positions",
        "common_positions",
        "serial",
        "parallel",
        "reopen",
    ]
    if stage == "prefix":
        paired.extend(("tail", "edge", "both", "close"))
    return [
        *common,
        "stop" if stage == "prefix" else "original",
        *paired,
        *(label + "_raw" for label in paired),
    ]


def rows(path: Path, pages: set[int]) -> Iterator[tuple[Key, list[str]]]:
    """Read just the chosen requests or decisions from each ledger."""
    with path.open("rb") as stream:
        for line in stream:
            n, _, rest = line.partition(b"\t")
            if (i := int(n)) in pages:
                k, *fields = rest.decode().removesuffix("\n").split("\t")
                yield (i, int(k)), fields


def collect(
    base: Path, queries: Path, split: str, pages: set[int]
) -> tuple[Samples, dict[Key, Words]]:
    """Keep the exact supplied words and recorded support counts for each opening."""
    selected: Samples = {}
    events: dict[Key, Words] = {}
    folder = base / "breadth"
    for stage in SELECTED:
        for key, (paragraph, known) in rows(queries / f"{split}.{stage}.tsv", pages):
            i, k = key
            if (
                k != len(known.split())
                or key in selected
                or (stage == "blank") != (k == 0)
            ):
                raise ValueError("Inconsistent opening", key)
            if k and selected[(i, 0)].tokens != paragraph.casefold().split():
                raise ValueError("Paragraph changed at continuation", key)
            selected[key] = Request(i, k, (known or paragraph).casefold().split())
        for key, fields in rows(folder / f"{split}.{stage}.events.tsv", pages):
            if key in events:
                raise ValueError("Duplicated support counts", key)
            events[key] = tuple(map(int, fields))
        for rule in variants(stage):
            for key, (state, text) in rows(
                folder / f"{split}.{rule}.{stage}.tsv", pages
            ):
                q = selected[key]
                if rule in q.replies or text != " ".join(text.split()):
                    raise ValueError("Duplicate or malformed reply", key, rule)
                q.replies[rule] = state, text.split()
    if selected.keys() != events.keys() or {i for i, k in selected if not k} != pages:
        raise ValueError("Different requests or support counts")
    return selected, events


def digest(path: Path) -> str:
    """Read the entire issued file to check decisions beyond the direct sample."""
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def aliases(base: Path, split: str) -> int:
    """Check all copied selections against their two original sealed files."""
    n = 0
    for stage, rule in SELECTED.items():
        for suffix in ("", "_raw"):
            issued = base / "breadth" / f"{split}.{rule}{suffix}.{stage}.tsv"
            copy = base / f"{split}.selected{suffix}.{stage}.tsv"
            value = digest(issued)
            if digest(copy) != value:
                raise ValueError("Different selected ledger", copy)
            for path, seal in (
                (issued, issued.parent / f"{split}.{stage}.sha256"),
                (copy, base / f"{split}.selected.{stage}.sha256"),
            ):
                if (
                    f"{value}  {path}"
                    not in seal.read_text(encoding="utf-8").splitlines()
                ):
                    raise ValueError("Unsealed selected ledger", path)
            n += 1
    return n


def compare(
    query: Request,
    replies: dict[str, Answer],
    ids: dict[str, int],
    report: Counter[str],
) -> None:
    """Compare terminal states and every position in each candidate remainder."""
    if query.replies.keys() != replies.keys():
        raise ValueError("Different rule inventory", query.page, query.cut)
    for name, (state, words) in query.replies.items():
        expected = Answer(state, tuple(map(ids.__getitem__, words)))
        if replies[name] != expected:
            raise ValueError(
                "Different answer", query.page, query.cut, name, replies[name], expected
            )
    report["prefixes" if query.cut else "paragraphs"] += 1
    report["prefix_answers" if query.cut else "blank_answers"] += len(replies)


def note(
    report: Counter[str], actual: dict[str, Answer], events: Words, *, prefix: bool
) -> None:
    """Count how often the selected treatment differs from its paired comparison."""
    stage = "prefix" if prefix else "blank"
    label = SELECTED[stage]
    report[stage + "_selected_differs_raw"] += actual[label] != actual[label + "_raw"]
    report[stage + "_selected_differs_broad"] += actual[label] != actual["broad"]
    if prefix:
        report["tail_after_missed_prefix"] += bool(events[5])
        report["edge_after_missed_prefix"] += bool(events[6])
        report["tail_written_end"] += actual["tail"] == Answer("end", ())
    else:
        report["linked_positions_differs_linked"] += actual[label] != actual["linked"]
        report["linked_positions_differs_positions"] += (
            actual[label] != actual["positions"]
        )


def audit(
    base: Path, queries: Path, split: str, pages: set[int], work: Path
) -> Counter[str]:
    """Require the same supporters, terminal states and remainders for every rule."""
    samples, events = collect(base, queries, split, pages)
    index = base / "index"
    pairs = Pairs(index)
    ids = numbers(index, samples.values())
    inputs = numbered(samples, ids)
    print(len(pages), "paragraphs,", len(inputs), "requests", flush=True)
    witnesses = inspect(base, work, pairs, inputs)
    recorded = traces(base, split, pages)
    report: Counter[str] = Counter()
    for i, group in witnesses.items():
        study = Study(group.derive(pairs, recorded[i], report), pairs, group.visible)
        for cut, direct in group.direct.items():
            key = (i, cut)
            actual, counts = study.answer(inputs[key] if cut else (), direct)
            if counts != events[key]:
                raise ValueError("Different support counts", key, counts, events[key])
            compare(samples[key], actual, ids, report)
            note(report, actual, counts, prefix=bool(cut))
    if report["paragraphs"] + report["prefixes"] != len(samples):
        raise ValueError("Lost an opening")
    return report


def main() -> None:
    """Recheck a previously sealed partition without consulting original target rows."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("The pilot uses development rows only")
    base = ROOT / "pilot" if args.pilot else ROOT
    queries = DATA / "checks" / ("pilot" if args.pilot else "")
    pages = sample(base, args.split, pilot=args.pilot)
    folder = ROOT / "verify"
    folder.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=folder) as path:
        totals = audit(base, queries, args.split, pages, Path(path))
    if not args.pilot:
        totals["full_ledger_aliases"] = aliases(base, args.split)
    for key, count in sorted(totals.items()):
        print(key, count)
    print("All recorded counts and broader decisions agree.")


if __name__ == "__main__":
    main()
