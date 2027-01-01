"""Recover the evidence used by the two Brown writers, with no new predictions."""

from __future__ import annotations

import sys
from collections import Counter
from typing import TYPE_CHECKING

from ai.training.allpairs.condition.logical.grammar import judgments
from ai.training.allpairs.condition.logical.prepare import WORK
from ai.training.allpairs.condition.run import DATA, TMP, clues, read, training
from ai.training.allpairs.condition.score import join

if TYPE_CHECKING:
    from ai.training.allpairs.condition.score import Case

FIELDS = [
    "id",
    "near",
    "one",
    "length",
    "witnesses",
    "candidates",
    "ties",
    "original",
    "bridge",
    "used",
    "near_id",
    "docs",
    "path",
    "one_id",
    "local",
    "direct",
    "source",
]


def export() -> None:
    """Attach a diagnostic original ID, which is never used to select a word."""
    for case, prompt in zip(
        join("brown", "test")["both"],
        read(TMP / "test/brown.prompts")[::2],
        strict=True,
    ):
        print(case.gold, prompt)


def decode(row: str, case: Case, line: str, vocab: dict[str, int]) -> dict[str, int]:
    """Verify both choices and decode the offsets of the winning one-level evidence."""
    r = dict(zip(FIELDS, map(int, row.split()), strict=True))
    p = case.prompt
    if (r["id"], r["near"], r["one"]) != (p.qid, p.near, p.one):
        raise ValueError("Changed prediction")
    _, _, gap, text = line.split("\t")
    labels = clues(text.split(), int(gap), vocab, "both")
    path = [d for j, (d, _) in enumerate(labels) if (1 << j) & r["path"]]
    r["exact"] = int(case.gold == p.near)
    r["neighbors"] = sum(abs(d) == 1 for d in path)
    r["changed"] = int(bool(p.one and p.one != p.near))
    r["support"] = r["direct"] if p.one else r["local"]
    r["oov"] = int(case.gold < 0)
    r["repeat"] = int(any(abs(d) == 1 and w == p.near for d, w in labels))
    return r


def rows() -> list[dict[str, int]]:
    """Join P (grammatical), G (broken), U (unclear) to the replay."""
    questions, grades = judgments()
    vocab = training("brown")
    result = []
    for row, case, line, q in zip(
        read(WORK / "errors/out"),
        join("brown", "test")["both"],
        read(DATA / "brown/test.tsv"),
        questions,
        strict=True,
    ):
        r = decode(row, case, line, vocab)
        for i, name in enumerate(("a", "b")):
            k = q.answers[i]
            grade = "Y" if k is None else grades[k]
            r[name] = {"Y": 1, "M": 1, "G": 0, "U": -1}[grade]
        result.append(r)
    return result


def report(records: list[dict[str, int]]) -> None:
    """Cross-tabulate evidence against grammatical outcomes."""
    print("paired", Counter((r["a"], r["b"]) for r in records))
    for name, subset, fields in (
        ("a", records, "used local bridge original repeat oov source"),
        ("b", records, "support changed"),
        ("b", [r for r in records if r["changed"]], "neighbors direct"),
    ):
        for field in fields.split():
            print(
                name,
                field,
                sorted(Counter((r[field], r[name]) for r in subset).items()),
            )
    print("changed", Counter((r["a"], r["b"]) for r in records if r["changed"]))
    print(
        "adjacent failures",
        Counter((r["used"], r["bridge"]) for r in records if r["a"] == 0),
    )
    print(
        "overrides",
        Counter((r["neighbors"], r["a"], r["b"]) for r in records if r["changed"]),
    )

    print(
        "length",
        Counter(
            (r["length"], r["used"] == 3, r["a"])
            for r in records
            if r["length"] in {2, 3, 4}
        ),
    )
    print(
        "fallback",
        Counter((bool(r["one"]), r["changed"]) for r in records if r["b"] == 0),
    )
    print(
        "winner missed recorded pair",
        Counter(
            (r["length"] > 2, r["ties"] > 1)
            for r in records
            if r["a"] == 0 and r["local"] != 4 and r["source"] == 4
        ),
    )
    print("nonexact", Counter((r["local"], r["a"]) for r in records if not r["exact"]))
    print(
        "override by support",
        Counter((r["direct"] == 4, r["a"], r["b"]) for r in records if r["changed"]),
    )
    print(
        "losses by document count",
        Counter(r["docs"] for r in records if r["a"] == 1 and r["b"] == 0),
    )


def inspect(records: list[dict[str, int]], numbers: list[str]) -> None:
    """Show the first winning examples, with one-based test row numbers."""
    tokens: list[str] = []
    starts: list[int] = []
    ends: list[int] = []
    for row in read(DATA / "brown/train.txt"):
        parts = row.casefold().split()
        starts.extend([len(tokens)] * len(parts))
        tokens.extend(parts)
        ends.extend([len(tokens)] * len(parts))
    tests = read(DATA / "brown/test.tsv")
    vocab = training("brown")
    words = {i: w for w, i in vocab.items()}
    for number in numbers:
        i = int(number) - 1
        r = records[i]
        _, _, gap, text = tests[i].split("\t")
        print(number, text)
        labels = clues(text.split(), int(gap), vocab, "both")
        print(
            "clues",
            [(d, words[w]) for j, (d, w) in enumerate(labels) if (1 << j) & r["path"]],
        )
        for method in ("near", "one"):
            k = r[method + "_id"]
            if k >= 0:
                print(
                    method,
                    *tokens[max(starts[k], k - 5) : k],
                    "[" + tokens[k] + "]",
                    *tokens[k + 1 : min(ends[k], k + 6)],
                )


if __name__ == "__main__":
    if sys.argv[1:] == ["export"]:
        export()
    elif sys.argv[1:]:
        inspect(rows(), sys.argv[1:])
    else:
        report(rows())
