"""Recount every archived column from tickets, displayed strings and article sets."""

from __future__ import annotations

from collections import defaultdict
from itertools import combinations
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.checks.reading.replay.records import ratings, table
from ai.training.descriptions.checks.reading.replay.sample import require

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.descriptions.checks.reading.replay.records import (
        Card,
        Folders,
        ReaderPages,
        Table,
        Votes,
    )
    from ai.training.descriptions.checks.reading.replay.sample import Sample, Source


def clear_prompts(base: Path, split: str, rows: list[Source]) -> set[int]:
    """Locate the two unsigned 32-bit witness positions for each first paragraph."""
    flags = (base.parent / "prose" / "overlap" / f"{split}.rows").read_bytes()
    clear: set[int] = set()
    start = 0
    with (
        (base / f"{split}.clean.meta").open("rb") as meta,
        (base.parent / "links" / f"{split}.pages").open("rb") as pages,
    ):
        for i, (source, record, article) in enumerate(
            zip(rows, meta, pages, strict=True)
        ):
            fields = article.split(b"\t", 6)
            identity = record.rstrip(b"\n").split(b"\t")
            require(
                len(fields) == 7
                and len(identity) == 4
                and fields[:2] == identity[:2]
                and int(fields[0]) == source.page,
                f"Misaligned page or revision at {i}",
            )
            first, stop = map(int, fields[4:6])
            require(first == start <= stop, f"Invalid paragraph range at {i}")
            require(
                bool(source.prompt) == (first < stop and identity[3] != b"held"),
                f"Invalid first paragraph at {i}",
            )
            if source.prompt and flags[8 * first : 8 * first + 8] == bytes(8):
                clear.add(i)
            start = stop
    require(len(flags) == 8 * start, "Invalid overlap table length")
    return clear


def _reader_totals(folders: Folders, by_reader: dict[int, list[str]]) -> None:
    readers: Table = {}
    for reader, codes in by_reader.items():
        readers[(str(reader),)] = (
            len(codes),
            sum(v[0] == "1" for v in codes),
            sum(v[1] == "2" for v in codes),
            sum(v[2] == "2" for v in codes),
            sum(v[2] == "0" for v in codes),
            codes.count("122"),
        )
    table(
        folders.archive / "readers.tsv",
        "reader n form subject evidence conflict positive",
        readers,
    )


def _agreement(pairs: list[list[str]]) -> tuple[int, ...]:
    accept = [v.count("122") for v in pairs]
    return (
        len(pairs),
        *(sum(a[j] == b[j] for a, b in pairs) for j in range(3)),
        accept.count(2),
        accept.count(1),
        accept.count(0),
        sum(a == b for a, b in pairs),
        sum({a[2], b[2]} == {"0", "2"} for a, b in pairs),
    )


class Outcome(NamedTuple):
    """Article sets for comparisons requiring completed outputs."""

    offered: set[int]
    strict: set[int]
    lenient: set[int]


def _writer(
    sample: Sample,
    votes: Votes,
    members: set[int],
    role: str,
) -> tuple[Outcome, tuple[int, ...]]:
    offered = {i for i in members if role in sample[i].answers}
    states = {i: sample[i].answers[role][0] for i in offered}
    text = {i: sample[i].answers[role][1] for i in offered}
    shown = {i for i in offered if text[i]}
    ends = {i for i in offered if states[i] == "end"}
    complete = shown & ends
    exact = {i for i in complete if text[i] == sample[i].source.reference}
    ratings = {i: votes[(i, text[i])] for i in shown}
    strict = {i for i in complete if ratings[i] == ["122", "122"]}
    lenient = {i for i in complete if "122" in ratings[i]}
    fields = [[a[k] + b[k] for a, b in ratings.values()] for k in range(3)]
    form, subject, evidence = fields
    result = (
        len(offered),
        len(complete),
        sum(s == "pass" for s in states.values()),
        sum(s == "limit" for s in states.values()),
        len(ends - shown),
        len(shown),
        len(exact),
        len(exact & strict),
        len(strict),
        len(lenient - strict),
        form.count("11"),
        subject.count("22"),
        evidence.count("22"),
        *(
            sum(digit in pair for pair in col)
            for col in [subject, evidence]
            for digit in "10"
        ),
        evidence.count("00"),
    )
    return Outcome(offered, strict, lenient), result


def _pair(
    sample: Sample,
    scores: dict[str, Outcome],
    left: str,
    right: str,
    seen: ReaderPages,
) -> tuple[int, ...]:
    a, b = scores[left], scores[right]
    common = a.offered & b.offered
    wins = common & a.strict
    losses = common & b.strict
    sensitivity = [
        len(wins - pages) - len(losses - pages) for pages in seen.values()
    ] or [0]
    return (
        len(common),
        sum(sample[i].answers[left][1] == sample[i].answers[right][1] for i in common),
        len(wins & losses),
        len(wins - losses),
        len(losses - wins),
        len(common - wins - losses),
        len(wins) - len(losses),
        min(sensitivity),
        max(sensitivity),
        len(common & a.lenient),
        len(common & b.lenient),
    )


def _panels(
    sample: Sample,
    tags: dict[int, str],
    clear: set[int] | None,
    selected_novel: set[int] | None,
) -> dict[str, set[int]]:
    panels: dict[str, set[int]] = defaultdict(set)
    for i, page in sample.items():
        panels[page.cohort].add(i)
        if clear and i in clear and page.cohort in {"ordinary", "changes", "novel"}:
            panels[page.cohort + "_clear"].add(i)
        if selected_novel and i in selected_novel and page.cohort == "ordinary":
            panels["ordinary_selected_novel"].add(i)
        if page.cohort == "changes":
            for tag in tags[i].split(","):
                panels["changes_" + tag].add(i)
            if page.source.reference not in {
                page.answers[k][1] for k in ("donor", "repeated")
            }:
                panels["changes_neither_exact"].add(i)
        if page.cohort in {"ordinary", "meaning"}:
            pair = [page.answers[k] for k in ("meaning", "meaning_raw")]
            if page.cohort == "ordinary" and all(
                s == "end" and text for s, text in pair
            ):
                panels["ordinary_meaning_both"].add(i)
            if page.cohort == "meaning" and all(
                text != page.source.reference for _, text in pair
            ):
                panels["meaning_neither_exact"].add(i)
    return panels


def verify_results(  # ruff: ignore[too-many-arguments]
    folders: Folders,
    sample: Sample,
    tags: dict[int, str],
    cards: list[Card],
    *,
    raw: bool,
    clear: set[int] | None = None,
    selected_novel: set[int] | None = None,
) -> None:
    """Cross-check ratings, methods, paired outcomes, agreement and reader totals."""
    work, archive = folders
    require(
        (archive / "pools.tsv").read_bytes() == (work / "pools.tsv").read_bytes(),
        "Archived pool counts changed",
    )
    votes, seen, by_reader = ratings(folders, cards, paired=False, raw=raw)
    _reader_totals(folders, by_reader)
    methods: Table = {}
    pairs: Table = {}
    agreement: Table = {}
    for panel, members in _panels(sample, tags, clear, selected_novel).items():
        displays = [v for (i, _), v in votes.items() if i in members]
        if displays:
            agreement[(panel,)] = _agreement(displays)
        roles = sorted({name for i in members for name in sample[i].answers})
        scores: dict[str, Outcome] = {}
        for role in roles:
            scores[role], methods[(panel, role)] = _writer(sample, votes, members, role)
        for x, y in combinations(roles, 2):
            pairs[(panel, x, y)] = _pair(sample, scores, x, y, seen)
    table(
        archive / "methods.tsv",
        "panel role pages complete pass limit empty_end shown exact exact_strict strict one_yes form subject evidence weak other unsupported conflict both_conflict",
        methods,
    )
    table(
        archive / "pairs.tsv",
        "panel left right pages same_text both_yes left_only right_only both_no net net_omit_min net_omit_max left_lenient right_lenient",
        pairs,
    )
    table(
        archive / "agreement.tsv",
        "panel shown form subject evidence both_positive one_positive both_negative all opposite_evidence",
        agreement,
    )
