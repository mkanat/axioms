"""Measure complete replies, including useful and mistaken abstentions."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.inquiries.data import ROOT, SPLITS, fold, requests
from ai.training.inquiries.issue import answers, check_input, digest, verify

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.inquiries.data import Prompt, Words


class Gold(NamedTuple):
    """Reference intervals for a single question. None indicates a split token."""

    article: int
    row: int
    title: str
    qid: str
    answers: tuple[Words, ...]
    plausible: tuple[Words, ...]
    starts: tuple[int | None, ...]
    raw: tuple[str, ...]
    chars: tuple[int, ...]
    plausible_chars: tuple[int, ...]


def truth(split: str) -> Iterator[Gold]:
    """Read evaluation evidence separately from writer inputs."""
    if split not in SPLITS:
        raise ValueError(split)
    path = ROOT / split / "gold.jsonl"
    check_input(path)
    with path.open(encoding="utf-8") as f:
        for line in f:
            a = json.loads(line)
            yield Gold(
                a["article"],
                a["row"],
                a["title"],
                a["qid"],
                tuple(tuple(w) for w in a["answers"]),
                tuple(tuple(w) for w in a["plausible"]),
                tuple(a["starts"]),
                tuple(a["raw"]),
                tuple(a["chars"]),
                tuple(a["plausible_chars"]),
            )


def common(a: Words, b: Words) -> int:
    """Count successive identical tokens up to the first disagreement."""
    return next(
        (i for i, (x, y) in enumerate(zip(a, b, strict=False)) if x != y),
        min(len(a), len(b)),
    )


def present(row: Words, w: Words) -> bool:
    """Require every position in a nonempty reply to agree at a single placement."""
    if not w or len(w) > len(row):
        return False
    return any(x == w[0] and row[i : i + len(w)] == w for i, x in enumerate(row))


type Tally = Counter[str]
type Pairs = tuple[tuple[str, str], ...]
type Tables = dict[tuple[str, ...], Tally]


def measure(q: Prompt, g: Gold, w: Words) -> Tally:
    """Use exact case, punctuation and End. Also count a case-folded agreement."""
    available = bool(g.answers)
    issued = bool(w)
    exact = w in g.answers
    prefix = max((common(a, w) for a in g.answers), default=0)
    correct_silence = not issued and not available
    folded = issued and any(fold(w) == fold(a) for a in g.answers)
    return Counter(
        {
            "n": 1,
            "available": int(available),
            "unavailable": int(not available),
            "issued": int(issued),
            "answered_available": int(issued and available),
            "answered_unavailable": int(issued and not available),
            "missed_available": int(not issued and available),
            "silent_unavailable": int(correct_silence),
            "answerability": int(issued == available),
            "words": len(w),
            "in_passage": int(present(q.passage, w)),
            "in_question": int(present(q.question, w)),
            "first": int(prefix > 0),
            "through_prefix": prefix,
            "first_two": int(prefix >= 2),
            "first_three": int(prefix >= 3),
            "multi_possible": int(any(len(a) >= 2 for a in g.answers)),
            "three_possible": int(any(len(a) >= 3 for a in g.answers)),
            "right_length": int(any(len(a) == len(w) for a in g.answers)),
            "too_short_prefix": int(issued and prefix == len(w) and not exact),
            "too_long_prefix": int(
                issued and not exact and any(w[: len(a)] == a for a in g.answers)
            ),
            "plausible": int(w in g.plausible),
            "exact": int(exact),
            "folded": int(folded),
            "through": int(exact or correct_silence),
            "folded_through": int(folded or correct_silence),
        }
    )


QUESTIONS = (
    "through",
    "exact",
    "first",
    "folded",
    "answerability",
    "silent_unavailable",
    "folded_through",
)


def paired(new: Tally, old: Tally, w: Words, v: Words) -> Tally:
    """Take both directions of every difference at precisely the same question."""
    out = Counter(
        {
            "n": 1,
            "changed": int(w != v),
            "both_issued": int(bool(w and v)),
            "changed_both_issued": int(bool(w and v) and w != v),
            "more_prefix": int(new["through_prefix"] > old["through_prefix"]),
            "less_prefix": int(new["through_prefix"] < old["through_prefix"]),
            "longer": int(len(w) > len(v)),
            "shorter": int(len(w) < len(v)),
        }
    )
    for k in QUESTIONS:
        out[f"win_{k}"] = int(new[k] > old[k])
        out[f"lose_{k}"] = int(new[k] < old[k])
    return out


def groups(g: Gold) -> tuple[str, ...]:
    """Exclude split-boundary annotations only from secondary comparisons."""
    if not g.answers:
        return ("all", "unavailable")
    aligned = any(x is not None for x in g.starts)
    return ("all", "available", "aligned" if aligned else "partial")


def questions(
    folder: Path, split: str, methods: tuple[str, ...]
) -> Iterator[tuple[Prompt, Gold, dict[str, Words]]]:
    """Reject extra, missing or inconsistent replies to duplicate prompts."""
    streams = {m: answers(folder / f"{m}.jsonl") for m in methods}
    repeated: dict[bytes, bytes] = {}
    for q, g in zip(requests(split), truth(split), strict=True):
        written = {}
        for m, rows in streams.items():
            w = next(rows, None)
            if w is None:
                raise ValueError(f"Missing answer in {m}")
            written[m] = w
        k = hashlib.sha256(repr(q).encode()).digest()
        v = hashlib.sha256(repr(written).encode()).digest()
        if repeated.setdefault(k, v) != v:
            raise ValueError("Identical visible prompt, different decisions")
        yield q, g, written
    if any(next(it, None) is not None for it in streams.values()):
        raise ValueError("Extra answers")


def article_signs(by_page: Tables, pairs: Tables) -> None:
    """Give every contributing article one sign and keep the pooled totals too."""
    for k, c in by_page.items():
        counts = pairs[k[:-1]]
        counts["articles"] += 1
        for what in QUESTIONS:
            delta = c[f"win_{what}"] - c[f"lose_{what}"]
            counts[f"up_{what}"] += int(delta > 0)
            counts[f"down_{what}"] += int(delta < 0)
            best = "max_" + what
            worst = "min_" + what
            counts[best] = max(delta, counts.get(best, delta))
            counts[worst] = min(delta, counts.get(worst, delta))


def tally(
    folder: Path, split: str, comparisons: Pairs = ()
) -> tuple[Tables, Tables, Tables]:
    """Count levels and paired effects from sealed replies only."""
    methods = verify(folder, split)
    if len(set(comparisons)) != len(comparisons) or any(
        a == b or a not in methods or b not in methods for a, b in comparisons
    ):
        raise ValueError("Invalid comparisons")
    totals: Tables = defaultdict(Counter)
    pairs: Tables = defaultdict(Counter)
    by_page: Tables = defaultdict(Counter)
    passages: set[int] = set()
    asked: set[Words] = set()
    for q, g, records in questions(folder, split, methods):
        domains = groups(g)
        if g.row not in passages:
            passages.add(g.row)
            domains += ("first_passage",)
        question = fold(q.question)
        if question not in asked:
            asked.add(question)
            domains += ("first_question",)
        scores = {w: measure(q, g, w) for w in set(records.values())}
        for label, w in records.items():
            for group in domains:
                totals[(group, label)].update(scores[w])
        for method, baseline in comparisons:
            a, b = records[method], records[baseline]
            change = paired(scores[a], scores[b], a, b)
            for group in domains:
                pairs[(group, method, baseline)].update(change)
                by_page[(group, method, baseline, str(g.article))].update(change)
    article_signs(by_page, pairs)
    for (group, method, baseline), row in pairs.items():
        for k in QUESTIONS:
            delta = totals[(group, method)][k] - totals[(group, baseline)][k]
            if row[f"win_{k}"] - row[f"lose_{k}"] != delta:
                raise ValueError("Inconsistent difference")
    return totals, pairs, by_page


def table(path: Path, rows: Tables, keys: tuple[str, ...]) -> None:
    """Emit exact numerators and denominators for each contrast."""
    columns = tuple(next(iter(rows.values()), {}))
    with path.open("w", encoding="utf-8", newline="") as f:
        out = csv.writer(f, delimiter="\t", lineterminator="\n")
        out.writerow((*keys, *columns))
        for k, row in sorted(rows.items()):
            if set(columns) != row.keys():
                raise ValueError("Different fields")
            out.writerow((*k, *(row[c] for c in columns)))


def evaluate(folder: Path, split: str, comparisons: Pairs = ()) -> None:
    """Validate unchanged inputs before writing outcomes, pairs and article scores."""
    totals, pairs, by_page = tally(folder, split, comparisons)
    table(folder / "outcomes.tsv", totals, ("group", "method"))
    table(folder / "pairs.tsv", pairs, ("group", "method", "baseline"))
    table(folder / "articles.tsv", by_page, ("group", "method", "baseline", "article"))
    with (folder / "scored.sha256").open("w", encoding="utf-8") as f:
        for p in (
            folder / "written.sha256",
            ROOT / split / "gold.jsonl",
            folder / "outcomes.tsv",
            folder / "pairs.tsv",
            folder / "articles.tsv",
        ):
            print(digest(p), p, sep="  ", file=f)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("split", choices=SPLITS)
    parser.add_argument(
        "--pair", nargs=2, action="append", default=[], metavar=("METHOD", "BASELINE")
    )
    args = parser.parse_args()
    evaluate(args.folder, args.split, tuple((a, b) for a, b in args.pair))
