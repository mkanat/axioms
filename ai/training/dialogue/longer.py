"""Measure self-chosen origins, intervening words, source joins and verbatim reuse."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import Index
from ai.training.corpus.speech.prepare import DEST
from ai.training.dialogue.generate import FIRST, LONG, SPLICES, rows, unpack
from ai.training.dialogue.pairs import BASE, END
from ai.training.dialogue.references import Training, close, references

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.dialogue.references import Reference, Words

METHODS = (*LONG, *SPLICES, "recorded")


class Goal(NamedTuple):
    """A later word selected from the question and visible reply alone."""

    x: str
    y: str
    width: int
    d: int
    rows: int
    cues: int
    concentration: int
    old: int
    joint: int
    rate: int
    neighbors: int


def goal(text: str) -> Goal | None:
    """Decode the evidence for one later position."""
    if text == "-":
        return None
    x, y, *values = text.split()
    w, d, n, c, h, i, j, r, m = map(int, values)
    return Goal(x, y, w, d, n, c, h, i, j, r, m)


@dataclass
class Plan:
    """One response prefix and the independent predictions made from it."""

    p: Reference
    k: int
    target: Goal | None
    literal: Goal | None
    wrong: Goal | None
    outputs: dict[str, Words]
    donors: dict[str, tuple[int, ...]]


def plans(split: str, training: Training) -> Iterator[Plan]:
    """Check the longer outputs against their own short runs, then attach references."""
    predictions = (fields for fields in rows(split) if len(fields) > FIRST)
    for p in references(split, training):
        for k in (0, 8):
            if k >= len(p.r):
                continue
            fields = next(predictions)
            if fields[:2] != [str(p.i), str(k)]:
                raise ValueError("Unexpected plan prefix")
            v = unpack(fields)
            outputs = {m: tuple(v[m].split()) for m in (*LONG, *SPLICES)}
            if outputs["ordinary"][:6] != tuple(fields[9].split()):
                raise ValueError("Divergent short run")
            outputs["recorded"] = p.r[k : k + 16]
            metadata = {
                name: tuple(map(int, v[name + "-source"].split()))
                for name in SPLICES
                if v[name + "-source"] != "-"
            }
            yield Plan(
                p,
                k,
                goal(v["target"]),
                goal(v["repeated"]),
                goal(v["wrong-target"]),
                outputs,
                metadata,
            )
    if next(predictions, None) is not None:
        raise ValueError("Surplus plan predictions")


def audit_donors(items: list[Plan]) -> dict[tuple[int, str, str], Counter[str]]:
    """Reconstruct declared source joins and direct copies independently."""
    need: set[int] = set()
    hist: dict[tuple[int, str, str], Counter[str]] = defaultdict(Counter)
    for item in items:
        if item.target:
            need.add(item.target.old)
        for values in item.donors.values():
            need.update((values[0], values[2]))
    sources: dict[int, tuple[Words, Words]] = {}
    with (BASE / "train.pairs").open(encoding="utf-8") as old:
        for i, line in enumerate(old):
            if i in need:
                _, q, r = line.split("\t")
                sources[i] = (tuple(q.split()), tuple(r.split()))
    for item in items:
        g = item.target
        if not g:
            continue
        source = sources[g.old][1]
        begin = source.index(g.y) + 1 - g.d
        if begin < 0 or item.outputs["old"] != source[begin : begin + 16]:
            raise ValueError("Copy mismatch")
        for name, entry in item.donors.items():
            audit_join(g, item, name, sources)
            distance = donor_distance(g, entry, item.outputs[name], sources)
            c = hist[(item.k, "actual-joins", name)]
            c["joins"] += 1
            c["one-change"] += distance == 1
            c["three-plus-changes"] += distance >= 3
            c["one-shared-position"] += entry[5] == 1
            c["linked-right"] += entry[6]
    return hist


def donor_distance(
    g: Goal,
    entry: tuple[int, ...],
    output: Words,
    sources: dict[int, tuple[Words, Words]],
) -> int:
    """Count changed positions through Y against the nearer donor, including missing positions."""
    a, u, b, v = entry[:4]
    return min(
        sum(
            pos + 1 - g.d + j < 0 or sources[row][1][pos + 1 - g.d + j] != output[j]
            for j in range(g.d)
        )
        for row, pos in ((a, u), (b, v))
    )


def audit_join(
    g: Goal, item: Plan, name: str, sources: dict[int, tuple[Words, Words]]
) -> None:
    """Independently verify both changed positions and the intervening overlap."""
    a, u, b, v, cut, w, linked = item.donors[name]
    left = sources[a][1]
    q, right = sources[b]
    sa = u + 1 - g.d
    sb = v + 1 - g.d
    if sa < 0 or min(cut, sb + cut) <= w or cut >= g.d - 1:
        raise ValueError("Missing changed position")
    if left[sa + cut - w : sa + cut] != right[sb + cut - w : sb + cut]:
        raise ValueError("No shared interval")
    if (
        left[sa + cut - w - 1] == right[sb + cut - w - 1]
        or left[sa + cut] == right[sb + cut]
    ):
        raise ValueError("Identical outside position")
    if left.index(g.y) != u or right.index(g.y) != v:
        raise ValueError("Unexpected Y")
    if linked != (g.x in q and g.y not in q) or (name == "checked" and not linked):
        raise ValueError("Missing directed support")
    if item.outputs[name] != left[sa : sa + cut] + right[sb + cut : sb + 16]:
        raise ValueError("Splice mismatch")


def content(words: Words) -> Words:
    """Exclude the explicit end from searches in the unmarked source."""
    return words[:-1] if words and words[-1] == END else words


def absent_lead(index: Index, item: Plan, method: str) -> bool:
    """Check every old training turn for the new words up to and including Y."""
    g = item.target
    if not g:
        raise ValueError("No goal")
    return not index.contains(index.encode(item.outputs[method][: g.d]))


def tally_origins(
    item: Plan, t: Training, hist: dict[tuple[int, str, str], Counter[str]]
) -> None:
    """Measure the chosen topic separately from its exact position."""
    p = item.p
    k = item.k
    both = item.target and item.wrong
    for name, g in (
        ("target", item.target),
        ("literal", item.literal),
        ("displaced", item.wrong),
    ):
        prompts = [
            ("all", True),
            ("clean", p.clean),
            ("same-debate-respondent", p.tier == "same"),
            ("both", bool(both)),
            ("both-same-debate-respondent", bool(both) and p.tier == "same"),
        ]
        for mask, ok in prompts:
            if ok:
                hist[(k, mask, name)]["exposed"] += 1
        if not g:
            continue
        if g.y in p.r[:k] or g.d < 2 or g.d > 12 or g.rows < 2:
            raise ValueError("Invalid target")
        if name == "target" and (g.y in p.q or g.x not in p.q):
            raise ValueError("Invalid new Mass")
        flags = [
            ("multiple", g.cues >= 2),
            ("same-row", bool(g.joint)),
            ("separate", not g.joint),
            ("distant", not close(g.x, g.y)),
            ("name", g.x in t.names or g.y in t.names),
        ]
        for mask, ok in prompts + flags:
            if not ok:
                continue
            c = hist[(k, mask, name)]
            if (mask, ok) in flags:
                c["exposed"] += 1
            c["active"] += 1
            c["at-d"] += p.r[k + g.d - 1 : k + g.d] == (g.y,)
            c["at-others"] += sum(
                p.r[k + d - 1 : k + d] == (g.y,) for d in range(2, 13) if d != g.d
            )
            c["in-16"] += g.y in p.r[k : k + 16]
            c["in-48"] += g.y in p.r[k : k + 48]
            c["in-ordinary"] += g.y in item.outputs["ordinary"]
            c["in-question"] += g.y in p.q


def outcomes(item: Plan, method: str, index: Index) -> Counter[str]:
    """Score all generated positions against the actual reply, allowing early stops."""
    g = item.target
    if not g:
        raise ValueError("No target")
    output = item.outputs[method]
    if (
        len(output) > 16
        or END in output[:-1]
        or (len(output) < 16 and output[-1] != END)
    ):
        raise ValueError("Missing or inconsistent stop")
    c: Counter[str] = Counter({"cases": 1})
    rule = method in {"narrow", "wide", "splice", "checked", "old"}
    if rule and output[g.d - 1 : g.d] != (g.y,):
        raise ValueError("Missed chosen word")
    c["inserted"] += output[g.d - 1 : g.d] == (g.y,)
    c["early-y"] += g.y in output[: g.d - 1]
    c["stopped"] += len(output) < g.d
    reference = item.outputs["recorded"]
    c["before"] += min(g.d - 1, len(reference))
    c["before-correct"] += sum(
        a == b for a, b in zip(reference[: g.d - 1], output[: g.d - 1], strict=False)
    )
    for h in (1, 3, 6, 16):
        c[f"cases-{h}"] += len(reference) >= h
        c[f"exact-{h}"] += len(reference) >= h and reference[:h] == output[:h]
    codes = index.encode(content(output))
    c["nonempty"] += bool(codes)
    c["eight-available"] += len(codes) >= 8
    c["old-full"] += index.contains(codes)
    c["old-eight"] += any(
        index.contains(codes[j : j + 8]) for j in range(len(codes) - 7)
    )
    c["lead-available"] += len(codes) >= g.d
    c["old-lead"] += len(codes) >= g.d and index.contains(codes[: g.d])
    if method == "old" and c["old-full"] != 1:
        raise ValueError("Old response absent from source")
    return c


def save(path: Path, hist: dict[tuple[int, str, str], Counter[str]]) -> None:
    """Save count tables in a stable order."""
    columns = sorted({key for entry in hist.values() for key in entry})
    with path.open("w", encoding="utf-8") as out:
        print("cut", "group", "method", *columns, sep="\t", file=out)
        for names, c in sorted(hist.items()):
            print(*names, *(c[key] for key in columns), sep="\t", file=out)


def measure(split: str) -> None:
    """Audit every planned response and save both position and reuse metrics."""
    dest = BASE / split
    dest.mkdir(exist_ok=True)
    index = Index(DEST / "index")
    t = Training.load()
    items = list(plans(split, t))
    save(dest / "donors.tsv", audit_donors(items))
    origins: dict[tuple[int, str, str], Counter[str]] = defaultdict(Counter)
    generated: dict[tuple[int, str, str], Counter[str]] = defaultdict(Counter)
    for item in items:
        tally_origins(item, t, origins)
        g = item.target
        if not g:
            continue
        masks = ["active", "joint" if g.joint else "separate", *item.donors]
        if "checked" in item.donors and not close(g.x, g.y):
            masks.append("checked-distant")
        for method in METHODS:
            counts = outcomes(item, method, index)
            for mask in masks:
                generated[(item.k, mask, method)].update(counts)
    save(dest / "origins.tsv", origins)
    save(dest / "planned.tsv", generated)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    measure(parser.parse_args().split)
