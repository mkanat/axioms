"""Count concentration, repeated letter strings and opening-specific mistakes."""

from __future__ import annotations

import argparse
from collections import Counter
from itertools import accumulate
from typing import TYPE_CHECKING

from ai.training.corpus.prepare import ROOT
from ai.training.corpus.tatoeba import DEST
from ai.training.movement_letters.boundaries import Division, compare
from ai.training.movement_letters.cuts import Rule, units
from ai.training.movement_letters.motions import LETTERS, WORK
from ai.training.movement_letters.panels import PANELS
from ai.training.movement_letters.sample import KEY, sample
from ai.training.movement_letters.score import read
from ai.training.movement_letters.write import divide_letters
from ai.training.wordspaces.run import projected

if TYPE_CHECKING:
    from ai.training.movement_letters.score import Outcome
    from ai.training.questions.panel import Words


def raw_alignment() -> None:
    """Check whether the four raw cuts are true word edges in both originals."""
    pairs = [
        line.split()
        for line in (WORK / "motions.tsv").read_text(encoding="ascii").splitlines()
    ]
    targets = {uid for row in pairs for uid in row[3:5]}
    lookup: dict[str, tuple[Words, str]] = {}
    with (
        (DEST / "train.ids").open(encoding="ascii") as ids,
        (DEST / "train.owners").open(encoding="utf-8") as authors,
    ):
        for line, owner, words in zip(
            ids, authors, units("train", given=True), strict=True
        ):
            uid = line.strip()
            if uid in targets:
                lookup[uid] = words, owner.strip()
    statuses: Counter[tuple[bool, bool]] = Counter()
    owners: Counter[str] = Counter()
    for opening, head, tail, left, right, n in pairs:
        a, x = lookup[left]
        b, y = lookup[right]
        if "".join(a) != opening + head + tail or "".join(b) != head + opening + tail:
            raise ValueError("Wrong reversal witness")
        end = len(opening) + len(head)
        valid = {len(opening), end}.issubset(accumulate(map(len, a))) and {
            len(head),
            end,
        }.issubset(accumulate(map(len, b)))
        statuses[(n == "1", valid)] += 1
        if n == "1":
            owners["CK either"] += "CK" in {x, y}
            owners["CK both"] += x == y == "CK"
            known = {x, y}.isdisjoint({"", r"\N"})
            owners["distinct known"] += known and x != y
            owners["missing"] += not known
    print("unique, exact endpoints", dict(statuses), "unique ownership", dict(owners))


def concentration() -> None:
    """Identify the opening spellings and authors behind a new first gap."""
    for name in ("turn", "extend"):
        changed = Rule.load(name)
        cuts: Counter[str] = Counter()
        outside: Counter[str] = Counter()
        wrong: Counter[str] = Counter()
        by: Counter[str] = Counter()
        seen: set[str] = set()
        with (DEST / "test.owners").open(encoding="utf-8") as authors:
            for original, words, author in zip(
                units("test", given=True), units("test"), authors, strict=True
            ):
                after = changed.apply(words)
                if after == words:
                    continue
                cuts[words[0]] += 1
                person = author.strip()
                if person not in {"", r"\N"}:
                    by[person] += 1
                seen.add("".join(words))
                if not ({"i", "you"} & set(after[:2])):
                    outside[words[0]] += 1
                if len(after[0]) not in set(accumulate(map(len, original))):
                    wrong[words[0]] += 1
        print(name, len(cuts), cuts.total(), "different full spellings", len(seen))
        print("owners", len(by), by.most_common(4), "frequent", cuts.most_common(8))
        print("without i or you", len(outside), outside.total(), "wrong", dict(wrong))


def transfer(corpus: str) -> None:
    """Apply the fixed Tatoeba units and revisions to all projected source rows."""
    truth = [
        tuple(w.decode("ascii") for w in row)
        for row in projected(ROOT / corpus / "test.txt")
        if row
    ]
    # The final mark is removed before the letter aligner and unused here.
    queries = divide_letters(["".join(t) + "." for t in truth])
    actual = [Division.of(w) for w in truth]
    for method in ("inferred", "turn", "extend", "close", "nested", "positions"):
        stats: Counter[str] = Counter()
        rule = Rule.load(method)
        for q, target in zip(queries, actual, strict=True):
            new = Division.of(rule.apply(q.row))
            old = Division.of(q.row)
            if new != old:
                compare(stats, target, old, new)
            stats["exact"] += new == target
            stats["correct"] += len(new.words & target.words)
            stats["total"] += len(new.words) + len(target.words)
        print(
            corpus,
            len(actual),
            method,
            stats["added"],
            stats["add_hits"],
            stats["removed"],
            stats["remove_hits"],
            stats["exact"],
            f"{200 * stats['correct'] / stats['total']:.3f}",
        )


def reused(cases: list[Outcome]) -> None:
    """Count only successes where neither side occurs anywhere in a training row."""
    text = (LETTERS / "train.letters").read_bytes().lower()
    cache: dict[bytes, bool] = {}

    def present(spelling: str) -> bool:
        letters = spelling[:-1].replace(" ", "").encode("ascii")
        if letters not in cache:
            cache[letters] = letters in text
        return cache[letters]

    for sign in (".", "?"):
        rows = [q for q in cases if q.item.text[-1] == sign and q.target.accepted]
        for name in ("inferred", "extend", "nested"):
            counts: Counter[str] = Counter()
            for q in rows:
                p = q.proposals
                counts["CK"] += q.item.owner == "CK"
                if not q.hit(name):
                    continue
                counts["right"] += 1
                counts["rightCK"] += q.item.owner == "CK"
                if p["source"] == p["revised"]:
                    counts["same opening"] += 1
                if not present(p["source"]) and not present(p[name]):
                    counts["both absent"] += 1
                    counts["absent words"] += q.hit(name, spaces=True)
            print(sign, len(rows), name, dict(counts))


def grouped(cases: list[Outcome]) -> None:
    """Count the first words contributing the most gains and losses."""
    groups = sample()
    for label, method, base in (
        ("nested", "nested", "across"),
        ("across", "across", "extend"),
        ("role", "extend", "close"),
        ("shared", "extend", "inferred"),
        ("neither", "extend", "inferred"),
    ):
        for end in (".", "?"):
            for sign in (-1, 1):
                rows = [
                    q
                    for q in cases
                    if groups[q.item.uid] == label
                    and q.item.text[-1] == end
                    and q.hit(method) - q.hit(base) == sign
                ]
                starts = Counter(q.item.text[0].casefold() for q in rows)
                authors = Counter(q.item.owner for q in rows)
                print(
                    label,
                    end,
                    sign,
                    len(rows),
                    starts.most_common(6),
                    authors.most_common(3),
                )


def examples(cases: list[Outcome]) -> None:
    """Show one success and failure for each proposal, with ID and contributor."""
    for method, other in (
        ("extend", "inferred"),
        ("extend", "close"),
        ("across", "extend"),
        ("nested", "across"),
    ):
        for sign in (".", "?"):
            for win in (True, False):
                for q in cases:
                    if q.item.text[-1] != sign or not q.target.accepted:
                        continue
                    if (
                        q.hit(method, spaces=True) != win
                        or q.hit(other, spaces=True) == win
                    ):
                        continue
                    print(
                        q.item.uid,
                        q.item.owner,
                        win,
                        " ".join(q.item.text),
                        other,
                        q.proposals[other],
                        method,
                        q.proposals[method],
                    )
                    break


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--panel", choices=PANELS)
    args = parser.parse_args()
    if args.panel:
        data = read(args.panel)
        examples(data)
        if args.panel == KEY:
            grouped(data)
        else:
            reused(data)
    else:
        raw_alignment()
        concentration()
        transfer("brown")
        transfer("books")
