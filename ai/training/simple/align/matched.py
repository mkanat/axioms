"""Test whether the number of candidate positions alone can explain the choice."""

from __future__ import annotations

import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import asdict
from typing import TYPE_CHECKING

from ai.training.simple.align.prepare import DATA, LANGS, PARTS, WORK
from ai.training.simple.align.rivals import (
    Mass,
    Totals,
    compare,
    packed,
    project,
    raw,
    read,
)

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path

    from ai.training.simple.align.rivals import Direction, Encoded, Key, Public, Tape


def prefix(tape: Tape, n: int) -> Tape:
    """Keep a quota of nonblank words at their original positions."""
    if not n:
        return ()
    for i, w in enumerate(tape):
        if w:
            n -= 1
            if n == 0:
                return tape[: i + 1]
    raise ValueError("Not enough visible words")


def sign(a: int, b: int) -> int:
    """Preserve equal lengths as ties."""
    return (a > b) - (a < b)


def judge(triple: Encoded, *, hidden: bool) -> Direction:
    """First test length itself, then remove positions to equalize the candidates."""
    q, a, b = (project(t, hidden=hidden) for t in triple)
    n, m = sum(map(bool, a)), sum(map(bool, b))
    length = min(len(a), len(b))
    quota = min(n, m)
    out: Direction = {"length": sign(len(a), len(b)), "surviving": sign(n, m)}
    question = Mass(q)
    for tag, left, right in (
        ("end", a[:length], b[:length]),
        ("quota", prefix(a, quota), prefix(b, quota)),
    ):
        x, y = (
            compare(question, Mass(w), (Counter(), Counter())) for w in (left, right)
        )
        for rule in ("bag", "shift", "near_order"):
            out[f"{tag}_{rule}"] = sign(x[rule][0], y[rule][0])
    return out


def write(cases: Sequence[Public], out: Path) -> None:
    """Give only unlabelled questions and alternative answers to both comparisons."""
    vocab: dict[str, int] = {}
    with out.open("w", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        for i, (q, a, b) in enumerate(cases):
            triple = packed(q, vocab), packed(a, vocab), packed(b, vocab)
            for mode in ("visible", "hidden"):
                answers = judge(triple, hidden=mode == "hidden")
                if i == 0 and mode == "visible":
                    w.writerow(["index", "projection", *answers])
                w.writerow([i, mode, *answers.values()])


def supplementary(key: Key, panels: list[str], flags: list[bytes]) -> list[str]:
    """Only an ordinary rival with a confirmed page and item gets a verified flag."""
    if key.lang != "simple" or not flags:
        return []
    s = flags[key.index]
    if s == b"1":
        return ["marked"]
    if s == b"-":
        return ["unverified"]
    if s != b"0":
        raise ValueError("Malformed ordinary rival mark")
    extra = ["ordinary_single"]
    if "no_lists" in panels:
        extra.append("unmarked_candidates")
        if "wrong_no_six_or_lists" in panels:
            extra.append("wrong_unmarked")
    return extra


def grade(folder: Path, keys: Sequence[Key], flags: list[bytes]) -> None:
    """Match the new outcomes to the prior ballots on exactly the same questions."""
    bins: defaultdict[tuple[str, str, str, str], Totals] = defaultdict(Totals)
    with (
        (folder / "length.tsv").open(encoding="utf-8") as extra,
        (folder / "judged.tsv").open(encoding="utf-8") as prior,
    ):
        current = csv.DictReader(extra, delimiter="\t")
        previous = csv.DictReader(prior, delimiter="\t")
        for i, key in enumerate(keys):
            for mode in ("visible", "hidden"):
                received = next(current)
                old = next(previous)
                if (
                    int(received.pop("index")) != i
                    or int(old.pop("row")) != key.index
                    or old.pop("from") != key.lang
                ):
                    raise ValueError("Wrong candidate set")
                if received.pop("projection") != mode or old.pop("projection") != mode:
                    raise ValueError("Wrong representation")
                categories = old.pop("groups").split(",")
                categories.extend(supplementary(key, categories, flags))
                decisions = {rule: int(s) for rule, s in old.items()}
                for rule, s in received.items():
                    decisions[rule] = (1 if key.first else -1) * int(s)
                for group in categories:
                    for rule, x in decisions.items():
                        bins[(key.lang, mode, group, rule)].add(x, decisions["places"])
        if next(previous, None) is not None or next(current, None) is not None:
            raise ValueError("Unexpected additional ballots")
    with (folder / "matched.tsv").open("w", encoding="utf-8") as out:
        writer = csv.writer(out, delimiter="\t", lineterminator="\n")
        writer.writerow(["from", "projection", "group", "rule", *asdict(Totals())])
        for index, stats in sorted(bins.items()):
            writer.writerow([*index, *asdict(stats).values()])


def run(part: str, data: Path = DATA, work: Path = WORK) -> None:
    """Create and then check the matched positions variant."""
    base = data / "different"
    samples = [case for lang in LANGS for case in raw(base, part, lang)]
    folder = work / part / "rivals"
    ballots = folder / "length.tsv"
    write([s for _, s in samples], ballots)
    with ballots.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    (folder / "length.sha256").write_text(f"{digest}  {ballots}\n", encoding="utf-8")
    p = base / f"{part}.rival.en.marks"
    flags = list(read(p)) if p.exists() else []
    grade(folder, [k for k, _ in samples], flags)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=PARTS)
    run(parser.parse_args().part)
