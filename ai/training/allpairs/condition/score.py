"""Verify blind predictions and compare with the single recorded answer."""

from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass
from statistics import median_low
from typing import TYPE_CHECKING

from .run import DATA, HOME, STUDIES, TMP, VIEWS, read, seal, training

if TYPE_CHECKING:
    from collections.abc import Iterator

METHODS = ("near", "many", "one", "two", "full", "agree", "loose")
BASES = ("near", "many", "one", "two", "full")


@dataclass
class Reply:
    """One blind forecast. Word ID zero means abstention throughout."""

    qid: int
    labels: int
    touched: int
    groups: int
    states: int
    max_size: int
    pure: int
    near: int
    many: int
    one: int
    two: int
    full: int
    loose: int
    docs: int
    path: int
    pooled: int
    decisive: dict[int, int]

    @property
    def agree(self) -> int:
        """Require the same answer from every decisive question."""
        return self.full if len(self.decisive) == 1 else 0

    def answer(self, method: str) -> int:
        """Return the stated Mass or decline."""
        return {
            "one": self.one,
            "two": self.two,
            "full": self.full,
            "agree": self.agree,
            "loose": self.loose,
            "near": self.near,
            "many": self.many,
        }[method]


def parse(line: str) -> Reply:
    """Read the compact numeric response format."""
    fields = line.split()
    r = Reply(
        int(fields[0]),
        int(fields[1]),
        int(fields[2]),
        int(fields[3]),
        int(fields[4]),
        int(fields[5]),
        int(fields[6]),
        int(fields[7]),
        int(fields[8]),
        int(fields[9]),
        int(fields[10]),
        int(fields[11]),
        int(fields[12]),
        int(fields[13]),
        int(fields[14]),
        int(fields[15]),
        {int(w): int(count) for w, count in (pair.split("/") for pair in fields[16:])},
    )
    first = min(r.decisive.values(), default=100)
    if not all(
        (
            r.near > 0,
            r.many > 0,
            bool(r.one) == (first <= 2),
            bool(r.two) == (first <= 4),
            bool(r.full) == bool(r.decisive) == bool(r.pooled),
            r.pooled <= r.touched,
            r.groups <= min(r.states, r.touched),
            len(r.decisive) <= r.pure <= r.states,
            r.max_size <= r.labels,
            not r.full
            or (
                r.decisive[r.full] <= r.path.bit_count()
                and r.docs >= 2
                and r.full == r.loose
            ),
            not r.one or r.decisive[r.one] <= 2,
            not r.two or r.decisive[r.two] <= 4,
        )
    ):
        raise ValueError(f"Impossible response {r}")
    return r


@dataclass
class Case:
    """Keep examiner fields separate from the blind responses."""

    prompt: Reply
    document: str
    gold: int


def join(corpus: str, split: str) -> dict[str, list[Case]]:
    """Validate document boundaries and join the saved forecasts with labels."""
    base = DATA / corpus
    words = training(corpus)
    records = read(base / f"{split}.tsv")
    texts = read(base / f"{split}.txt")
    docs = read(base / f"{split}.ids")
    if set(docs) & set(read(base / "train.ids")):
        raise ValueError("Shared document")
    cases: dict[str, list[Case]] = {view: [] for view in VIEWS}
    replies = read(TMP / split / f"{corpus}.replies")
    if len(replies) != 2 * len(records):
        raise ValueError("Missing answers")
    for i, result in enumerate(replies):
        doc, row, pos, text = records[i // 2].split("\t")
        expected = text.casefold().split()[int(pos)]
        r = parse(result)
        if (
            r.qid != i
            or docs[int(row)] != doc
            or texts[int(row)] != text
            or not expected.isalpha()
        ):
            raise ValueError("Misaligned question")
        cases[VIEWS[i % 2]].append(Case(r, doc, words.get(expected, -1)))
    return cases


def signs(deltas: Counter[str]) -> tuple[int, int, int]:
    """Count documents with a positive, negative or zero difference."""
    return (
        sum(v > 0 for v in deltas.values()),
        sum(v < 0 for v in deltas.values()),
        sum(v == 0 for v in deltas.values()),
    )


def paired(cases: list[Case], method: str, baseline: str) -> list[int]:
    """Compare exact recovery with identical fallback on the same cases."""
    delta: Counter[str] = Counter()
    hits = spoke = direct = changed = wins = losses = 0
    for case in cases:
        r = case.prompt
        reply = r.answer(method)
        a = reply or r.near
        b = r.answer(baseline) or r.near
        direct += reply == case.gold
        spoke += reply != 0
        hits += a == case.gold
        changed += a != b
        gain = int(a == case.gold) - int(b == case.gold)
        delta[case.document] += gain
        wins += gain > 0
        losses += gain < 0
    return [len(cases), spoke, direct, hits, changed, wins, losses, *signs(delta)]


def slices(cases: list[Case]) -> Iterator[tuple[str, list[Case]]]:
    """Separate newly reached predictions, reversals and ambiguity."""
    yield "all", cases
    yield "new", [x for x in cases if x.prompt.full and not x.prompt.one]
    yield (
        "reversed",
        [x for x in cases if x.prompt.one and x.prompt.one != x.prompt.full],
    )
    yield "conflict", [x for x in cases if len(x.prompt.decisive) > 1]
    yield "agree", [x for x in cases if x.prompt.agree]
    yield "last", [x for x in cases if x.prompt.full and not x.prompt.two]
    yield "loose_only", [x for x in cases if x.prompt.loose and not x.prompt.full]


def details(cases: list[Case]) -> dict[str, int]:
    """Describe nesting, opportunity and how many Masses pooling would admit."""
    rows = [x.prompt for x in cases]
    out: dict[str, int] = {
        "n": len(rows),
        "documents": len({x.document for x in cases}),
        "unseen": sum(x.gold < 0 for x in cases),
    }
    for name, values in {
        "labels": [r.labels for r in rows],
        "origins": [r.touched for r in rows],
        "groups": [r.groups for r in rows],
        "states": [r.states for r in rows],
        "widest": [r.max_size for r in rows],
        "pure": [r.pure for r in rows],
        "answers": [len(r.decisive) for r in rows],
        "pooled": [r.pooled for r in rows if r.full],
        "documents_chosen": [r.docs for r in rows if r.full],
    }.items():
        if values:
            out[f"{name}.sum"] = sum(values)
            out[f"{name}.median_low"] = median_low(values)
            out[f"{name}.max"] = max(values)
    out["subsets"] = sum((1 << r.labels) - 1 for r in rows)
    out["pooled_many"] = sum(r.pooled > 1 for r in rows)
    for name, values in {
        "first": [min(r.decisive.values(), default=0) for r in rows],
        "chosen": [r.path.bit_count() for r in rows],
        "hit": [x.prompt.path.bit_count() for x in cases if x.prompt.full == x.gold],
        "reachable": [x.prompt.decisive.get(x.gold, 0) for x in cases],
    }.items():
        for k, n in sorted(Counter(values).items()):
            out[f"{name}.{k}"] = n
    return out


def score(split: str) -> None:
    """Refuse changed forecasts, then report all planned comparisons."""
    if seal(TMP / split, split) != (HOME / f"{split}.sha256").read_text(
        encoding="utf-8"
    ):
        raise ValueError("Invalid forecast record")
    lines: list[str] = [
        "corpus view slice method baseline n spoke direct hits changed wins losses doc_plus doc_minus doc_equal".replace(
            " ", "\t"
        )
    ]
    summaries = ["corpus\tview\tmeasure\tvalue"]
    for corpus in STUDIES:
        for view, items in join(corpus, split).items():
            for label, rows in slices(items):
                for method, baseline in (
                    [(m, b) for m in METHODS for b in BASES if m != b]
                    if label == "all"
                    else [("full", "one"), ("full", "near"), ("loose", "full")]
                ):
                    comparison = paired(rows, method, baseline)
                    lines.append(
                        "\t".join(
                            [
                                corpus,
                                view,
                                label,
                                method,
                                baseline,
                                *map(str, comparison),
                            ]
                        )
                    )
            for key, n in details(items).items():
                summaries.append(f"{corpus}\t{view}\t{key}\t{n}")
    (HOME / f"{split}.tsv").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (HOME / f"{split}-details.tsv").write_text(
        "\n".join(summaries) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    score(parser.parse_args().split)
