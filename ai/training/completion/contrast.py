"""Ask readers to assign new endings to prompts differing in one early Mass."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from pathlib import Path

from ai.training.completion.audit import Record
from ai.training.completion.evaluate import OUT, key, longest, scores
from ai.training.completion.exchange import closing, join, opening, origins, select
from ai.training.completion.index import ROOT, Index

PANEL = Path(__file__).with_name("pairs.tsv")
DIR = OUT / "contrast"
METHODS = ("repeated", "early", "displaced")


def swap(name: str) -> bool:
    """Make blind display orders independent of source order."""
    return int(key(name), 16) % 2 == 1


def produce(table: Index, prompt: str, other: str) -> dict[str, str]:
    """Give each method exactly one opening. The second supplies control origins."""
    prefix = table.encode(prompt.split())
    left, _ = opening(table, prefix)
    tails: dict[str, str] = {}
    for method in METHODS:
        if method == "repeated":
            cues = origins(table, prefix)
        else:
            source = prefix if method == "early" else table.encode(other.split())
            cues = origins(table, source[:-4])[:2]
        right = closing(table, cues)
        mode = "early" if method == "displaced" else method
        guess = select(table, join(table, prefix, left, right, method=mode))
        tails[method] = ""
        if guess:
            words = list(guess.words)
            Record(
                guess.first,
                guess.second,
                guess.overlap,
                len(words),
                longest(table, words),
            ).check(table, words, prefix)
            tails[method] = " ".join(table.words[x] for x in words) + " ."
    return tails


def store(name: str, lines: dict[str, str]) -> None:
    """Preserve one copy of each display."""
    (DIR / name).write_text(
        "".join(f"{k}\t{v}\n" for k, v in sorted(lines.items())), encoding="utf-8"
    )


def register(lines: dict[str, str], line: str) -> str:
    """Deduplicate by display and reject colliding IDs."""
    label = key(line)
    if lines.setdefault(label, line) != line:
        raise ValueError("ID collision")
    return label


def pair(questions: dict[str, str], a: str, b: str, x: str, y: str) -> tuple[str, str]:
    """Shuffle the same two openings and endings consistently in either order."""
    if not x or not y:
        return "missing", "-"
    if x == y:
        return "same", "-"
    a0, a1 = sorted((a, b))
    x0, x1 = sorted((x, y))
    identity = key(f"{a0}\t{a1}\t{x0}\t{x1}")
    if swap("starts" + identity):
        a0, a1 = a1, a0
    if swap("ends" + identity):
        x0, x1 = x1, x0
    expected = "S" if (a0 == a) == (x0 == x) else "X"
    return register(questions, f"{a0}\t{a1}\t{x0}\t{x1}"), expected


def survey(table: Index) -> None:
    """Compare original and reversed assignments without exposing provenance."""
    DIR.mkdir(exist_ok=True, parents=True)
    rows = [line.split("\t") for line in PANEL.read_text(encoding="utf-8").splitlines()]
    questions: dict[str, str] = {}
    singles: dict[str, str] = {}
    ledger: list[str] = []
    for i, (style, a, b) in enumerate(rows):
        if (
            a.split()[-4:] != b.split()[-4:]
            or sum(x != y for x, y in zip(a.split(), b.split(), strict=True)) != 1
        ):
            raise ValueError("Expected one changed Mass, at least four from the end")
        j = 25 * (i // 25) + (i + 11) % 25
        _, c, d = rows[j]
        if swap(f"control{i}"):
            c, d = d, c
        first, second = produce(table, a, c), produce(table, b, d)
        for method in METHODS:
            question = pair(questions, a, b, first[method], second[method])
            ids = [
                register(singles, f"{p} {t}") if t and method != "displaced" else "-"
                for p, t in ((a, first[method]), (b, second[method]))
            ]
            ledger.append("\t".join([str(i), style, method, *question, *ids]))
        print(i + 1, len(questions), len(singles), flush=True)
    store("assign.tsv", questions)
    store("single.tsv", singles)
    (DIR / "key.tsv").write_text("\n".join(ledger) + "\n", encoding="utf-8")


def report() -> None:
    """Retain disagreements as unresolved. Use both readers for coherence."""
    labels: dict[str, str] = {}
    for line in PANEL.with_name("assign.tsv").read_text(encoding="utf-8").splitlines():
        tag, a, b = line.split("\t")
        labels[tag] = a if a == b else "?"
    grades = scores("single")
    totals: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    for line in (DIR / "key.tsv").read_text(encoding="utf-8").splitlines():
        _, style, method, tag, expected, x, y = line.split("\t")
        total = totals[(method, style)]
        if tag in {"same", "missing"}:
            total[tag] += 1
        elif labels[tag] == "?":
            total["unsure"] += 1
        elif labels[tag] == expected:
            total["right"] += 1
        else:
            total["wrong"] += 1
        if method != "displaced":
            total["formed"] += sum(grades[k] >= 1 for k in (x, y) if k != "-")
            total["coherent"] += sum(grades[k] == 2 for k in (x, y) if k != "-")
            total["both"] += all(grades.get(k) == 2 for k in (x, y))
            total["both_right"] += (
                all(grades.get(k) == 2 for k in (x, y)) and labels.get(tag) == expected
            )
    for (method, style), data in totals.items():
        print(method, style, dict(data))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", action="store_true")
    if parser.parse_args().report:
        report()
    else:
        survey(Index(ROOT / "pg19" / "index"))
