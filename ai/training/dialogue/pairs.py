"""Separate visible prompts from reference words in chronological parliamentary turns."""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from itertools import pairwise
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.speech.prepare import DEST, turns

if TYPE_CHECKING:
    from collections.abc import Iterator

BASE = Path("tmp/symbols/dialogue")
LIMIT = 48
CUTS = range(32)
END = "<end>"


class Pair(NamedTuple):
    """One question-ending turn and the next uninterrupted speaker change."""

    date: str
    chamber: str
    debate: str
    asker: str
    respondent: str
    question_id: str
    answer_id: str
    row: int
    question: tuple[str, ...]
    reply: tuple[str, ...]


def exchanges(part: str, counts: Counter[str]) -> Iterator[Pair]:
    """Use only punctuation, turn adjacency, lengths and speaker inequalities."""
    for a, b in pairwise(turns(part)):
        counts["adjacent"] += 1
        if not a.words or a.words[-1] != "?":
            continue
        counts["question"] += 1
        if b.gap or a.debate != b.debate:
            counts["interrupted"] += 1
        elif "-" in {a.speaker, b.speaker} or a.speaker == b.speaker:
            counts["speaker"] += 1
        elif not b.words or not 3 <= len(a.words) <= 192:
            counts["length"] += 1
        else:
            counts["pairs"] += 1
            yield Pair(
                a.date,
                a.chamber,
                a.debate,
                a.speaker,
                b.speaker,
                a.turn,
                b.turn,
                a.row,
                a.words,
                b.words,
            )


def exchange_file(part: str) -> Path:
    """Locate the reference-only rows."""
    return BASE / f"{part}.reference"


def read_pairs(part: str) -> Iterator[Pair]:
    """Read one row per exchange while retaining raw casing for diagnostics."""
    with exchange_file(part).open(encoding="utf-8") as rows:
        for line in rows:
            date, chamber, debate, asker, respondent, qid, rid, row, q, r = line.rstrip(
                "\n"
            ).split("\t")
            yield Pair(
                date,
                chamber,
                debate,
                asker,
                respondent,
                qid,
                rid,
                int(row),
                tuple(q.split()),
                tuple(r.split()),
            )


def digest(text: str) -> bytes:
    """Make split and tie choices repeatable across Python processes."""
    return hashlib.sha256(("dialogue-v1/" + text).encode()).digest()


def withheld(speaker: str) -> bool:
    """Designate a quarter of speaker IDs for an independent sensitivity rerun."""
    return digest(speaker)[0] < 64


def fold(words: tuple[str, ...]) -> str:
    """Retain every position including punctuation."""
    return " ".join(words).casefold()


def truncated(words: tuple[str, ...]) -> str:
    """Mark observed stops only."""
    return fold(words[:LIMIT]) + (" " + END if len(words) <= LIMIT else "")


class Entry(NamedTuple):
    """The short text used for writing, plus keys for disruption and audits."""

    debate: str
    asker: str
    respondent: str
    turn: str
    answer: str
    row: int
    question: str
    response: str


def derange(rows: list[Entry], group: list[int]) -> dict[int, int]:
    """Assign a different prompt row to every reply without giving away a future turn."""
    assigned = dict(zip(group, [group[-1], *group[:-1]], strict=True))
    # A spoken answer can itself end in a question mark. Never use
    # that exact source turn as its own displaced question.
    for pos, i in enumerate(group):
        j = assigned[i]
        if rows[i].answer != rows[j].turn:
            continue
        for step in range(1, len(group)):
            k = group[(pos + step) % len(group)]
            other = assigned[k]
            if (
                k != j
                and i != other
                and rows[i].answer != rows[other].turn
                and rows[k].answer != rows[j].turn
            ):
                assigned[i], assigned[k] = other, j
                break
        else:
            raise ValueError("Could not derange question rows")
    return assigned


def disrupt(rows: list[Entry]) -> list[tuple[int, str]]:
    """Cyclically exchange questions within each chamber among distinct prompt rows.

    Within chamber, put the same day, debate and respondent together. Keep all
    rows and expose group boundaries for separate within-group checks.
    """
    groups: dict[str, list[int]] = defaultdict(list)
    for i, pair in enumerate(rows):
        chamber = pair.debate[11:].partition(".")[0]
        groups[chamber].append(i)
    controls = [(-1, "")] * len(rows)
    for group in groups.values():
        if len(group) < 2:
            raise ValueError("Need two rows per chamber for a displacement")
        group.sort(
            key=lambda i: (rows[i].debate, rows[i].respondent, digest(rows[i].turn))
        )
        assigned = derange(rows, group)
        for i in group:
            other = assigned[i]
            a, b = rows[i], rows[other]
            if i == other or a.answer == b.turn:
                raise ValueError("Unsafe displacement")
            if a.debate == b.debate and a.respondent == b.respondent:
                tier = "same"
            elif a.debate == b.debate:
                tier = "debate"
            elif a.debate[:10] == b.debate[:10]:
                tier = "day"
            else:
                tier = "chamber"
            controls[i] = (other, tier)
    return controls


def collect(part: str) -> list[Entry]:
    """Materialize the scoring source separately from the input files."""
    counts: Counter[str] = Counter()
    rows: list[Entry] = []
    with exchange_file(part).open("w", encoding="utf-8") as stream:
        for pair in exchanges(part, counts):
            q = fold(pair.question)
            if any(
                reserved in q or reserved in pair.reply for reserved in (END, "<start>")
            ):
                raise ValueError("Reserved stop occurs in text")
            print(
                *pair[:8],
                " ".join(pair.question),
                " ".join(pair.reply),
                sep="\t",
                file=stream,
            )
            rows.append(
                Entry(
                    pair.debate,
                    pair.asker,
                    pair.respondent,
                    pair.question_id,
                    pair.answer_id,
                    pair.row,
                    q,
                    truncated(pair.reply),
                )
            )
    (BASE / f"{part}.counts").write_text(
        json.dumps(counts, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(part, counts)
    return rows


def other_turns(rows: list[Entry]) -> None:
    """Count positions in old turns disjoint by source row from all selected pairs."""
    used = {j for r in rows for j in (r.row, r.row + 1)}
    with (DEST / "train.meta").open(encoding="utf-8") as metadata:
        others = {
            i: fields[3:5]
            for i, fields in enumerate(line.split("\t") for line in metadata)
            if i not in used
        }
    keep = {i for i, (speaker, _) in others.items() if not withheld(speaker)}
    equal = set(sorted(others, key=lambda i: digest(others[i][1]))[: len(keep)])
    with (
        (DEST / "train.txt").open(encoding="utf-8") as lines,
        (BASE / "train.other").open("w", encoding="utf-8") as all_rows,
        (BASE / "omit.other").open("w", encoding="utf-8") as disjoint,
        (BASE / "matched.other").open("w", encoding="utf-8") as matched,
    ):
        for i, line in enumerate(lines):
            if i not in others:
                continue
            text = line.casefold()
            all_rows.write(text)
            if i in keep:
                disjoint.write(text)
            if i in equal:
                matched.write(text)


def prepare(part: str) -> None:
    """Keep speaker, debate, date and response metadata out of prompts."""
    BASE.mkdir(parents=True, exist_ok=True)
    rows = collect(part)
    controls = disrupt(rows)
    with (BASE / f"{part}.shifts").open("w", encoding="utf-8") as shifts:
        for j, tier in controls:
            print(j, tier, file=shifts)
    if part == "train":
        other_turns(rows)
        keep = {
            i
            for i, row in enumerate(rows)
            if not withheld(row.respondent) and not withheld(row.asker)
        }
        equal = set(
            sorted(range(len(rows)), key=lambda i: digest(rows[i].turn))[: len(keep)]
        )
        for name, subset in (
            ("train", None),
            ("shifted", None),
            ("omit", keep),
            ("matched", equal),
        ):
            with (BASE / f"{name}.pairs").open("w", encoding="utf-8") as stream:
                for i, row in enumerate(rows):
                    if subset is not None and i not in subset:
                        continue
                    q = (
                        rows[controls[i][0]].question
                        if name == "shifted"
                        else row.question
                    )
                    print(row.debate, q, row.response, sep="\t", file=stream)
    else:
        with (
            (BASE / f"{part}.prompts").open("w", encoding="utf-8") as stream,
            (BASE / f"{part}.withheld").open("w", encoding="utf-8") as subset,
        ):
            for i, row in enumerate(rows):
                words = row.response.removesuffix(" " + END).split()
                # Each input line contains just one visible prefix.
                for cut in CUTS:
                    if cut > len(words):
                        break
                    line = f"{i}\t{cut}\t{row.question}\t{' '.join(words[:cut])}\t{rows[controls[i][0]].question}\n"
                    stream.write(line)
                    if withheld(row.respondent):
                        subset.write(line)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parts", choices=("train", "dev", "test"), nargs="+")
    for split in parser.parse_args().parts:
        prepare(split)
