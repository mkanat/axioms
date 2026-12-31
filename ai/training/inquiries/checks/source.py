"""Reconstruct each released projection without the corpus or scoring reader."""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from itertools import zip_longest
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple, NotRequired, TypedDict

if TYPE_CHECKING:
    from collections.abc import Iterator


ROOT = Path("tmp/symbols/inquiries")
PARTS = ("train", "dev", "reserve", "final")
EXPECTED = {
    "train": "68dcfbb971bd3e96d5b46c7177b16c1a4e7d4bdef19fb204502738552dede002",
    "dev": "80a5225e94905956a6446d296ca1093975c4d3b3260f1d6c8f68bc2ab77182d8",
}
type Words = tuple[str, ...]


class Choice(TypedDict):
    """A quotation addressed in Unicode code points."""

    text: str
    answer_start: int


class Query(TypedDict):
    """One original question, including references used only in the later check."""

    id: str
    question: str
    is_impossible: bool
    answers: list[Choice]
    plausible_answers: NotRequired[list[Choice]]


class Paragraph(TypedDict):
    """One context with its questions in source order."""

    context: str
    qas: list[Query]


class File(TypedDict):
    """One article in the supplied order."""

    title: str
    paragraphs: list[Paragraph]


class Case(NamedTuple):
    """An independently addressed source record."""

    article: int
    row: int
    title: str
    text: str
    query: Query


def coordinates(s: str) -> Iterator[tuple[int, int]]:
    """Scan character classes directly. Keep each nonword nonspace on its own."""
    start = None
    for p, ch in enumerate(s):
        if ch == "_" or ch.isalnum():
            if start is None:
                start = p
        else:
            if start is not None:
                yield start, p
                start = None
            if not ch.isspace():
                yield p, p + 1
    if start is not None:
        yield start, len(s)


def parts(s: str) -> Words:
    """Keep punctuation, internal underscores and capitalization."""
    return tuple(s[a:b] for a, b in coordinates(s))


def fold(words: Words) -> Words:
    """Fold each Mass after splitting, preserving position count."""
    return tuple(map(str.casefold, words))


def key(text: str) -> str:
    """Use a lossless separator for the passage comparison."""
    if "\0" in text:
        raise ValueError("Unexpected null in passage")
    return "\0".join(fold(parts(text)))


def read(tag: str) -> list[File]:
    """Check original bytes before making a single-source pass."""
    path = ROOT / "raw" / f"{tag}-v2.0.json"
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != EXPECTED[tag]:
            raise ValueError("Wrong input digest")
        f.seek(0)
        rows = json.load(f)
    if rows["version"] != "v2.0":
        raise ValueError("Wrong version")
    records: list[File] = rows["data"]
    return records


def by_article(rows: list[File], take: int = 44) -> list[str]:
    """Assign whole articles by title, retaining their original ordinals."""
    pairs = [
        (
            hashlib.sha256(
                b"inquiries/article/" + a["title"].casefold().encode()
            ).hexdigest(),
            i,
        )
        for i, a in enumerate(rows)
    ]
    if len({k for k, _ in pairs}) != len(rows) or len(rows) <= 2 * take:
        raise ValueError("Titles are indistinguishable or sample too small")
    groups = ["train"] * len(rows)
    for i, (_, j) in enumerate(sorted(pairs)[: 2 * take]):
        groups[j] = "reserve" if i < take else "dev"
    return groups


def collect(
    rows: list[File], which: list[str], tag: str, seen: set[str], counts: Counter[str]
) -> list[Case]:
    """Visit all preceding contexts. Select only requests of the requested split."""
    out: dict[str, Case] = {}
    row = -1
    for article, doc in enumerate(rows):
        selected = which[article] == tag
        counts["articles"] += int(selected)
        for p in doc["paragraphs"]:
            row += 1
            text = p["context"]
            ident = key(text)
            duplicate = ident in seen
            seen.add(ident)
            if not selected:
                continue
            if duplicate:
                counts["duplicate_contexts"] += 1
                counts["discarded"] += len(p["qas"])
                continue
            if not ident:
                raise ValueError("Empty passage")
            counts["contexts"] += 1
            counts["context_words"] += ident.count("\0") + 1
            for q in p["qas"]:
                if tag == "train" and q["is_impossible"]:
                    continue
                order = hashlib.sha256(
                    b"inquiries/order/" + q["id"].encode()
                ).hexdigest()
                if order in out:
                    raise ValueError("Repeated key")
                out[order] = Case(article, row, doc["title"], text, q)
    return [out[k] for k in sorted(out)]


def choose(tag: str, counts: Counter[str]) -> list[Case]:
    """Recompute the split at the point of auditing its own release."""
    if tag not in PARTS:
        raise ValueError(tag)
    rows = read("train")
    if tag != "final":
        return collect(rows, by_article(rows), tag, set(), counts)
    titles = {a["title"].casefold() for a in rows}
    contexts = {key(p["context"]) for a in rows for p in a["paragraphs"]}
    del rows
    last = read("dev")
    again = {a["title"].casefold() for a in last}
    if len(again) != len(last) or again & titles:
        raise ValueError("Final article overlap")
    return collect(last, ["final"] * len(last), "final", contexts, counts)


def positions(row: Words, word: Words) -> list[int]:
    """Find every start, including overlapping occurrences."""
    if not word:
        raise ValueError("Blank answer")
    return [
        j for j, x in enumerate(row) if x == word[0] and row[j : j + len(word)] == word
    ]


def location(text: str, answer: Choice, tokens: list[tuple[int, int]]) -> int | None:
    """Distinguish a reference crossing a boundary from a placed Collection."""
    i = answer["answer_start"]
    word = answer["text"]
    stop = i + len(word)
    if i < 0 or text[i:stop] != word or not parts(word):
        raise ValueError("Invalid character interval")
    indices = [j for j, (a, b) in enumerate(tokens) if a < stop and i < b]
    if not indices:
        raise ValueError("No characters")
    j, k = indices[0], indices[-1]
    return j if tokens[j][0] == i and tokens[k][1] == stop else None


def answer(
    w: Choice,
    record: Case,
    passage: Words,
    counts: Counter[str],
    kind: str,
) -> tuple[int | None, Words]:
    """Count aligned, unattainable and multiply locatable reference words."""
    start = location(record.text, w, list(coordinates(record.text)))
    target = parts(w["text"])
    where = positions(passage, target)
    matches = positions(fold(passage), fold(target))
    if start is not None and start not in where:
        raise ValueError("Bad token witness")
    counts[kind] += 1
    counts[kind + "_unaligned"] += int(start is None)
    counts[kind + "_multiple"] += int(len(where) > 1)
    counts[kind + "_absent"] += int(not where)
    counts[kind + "_absent_fold"] += int(not matches)
    return start, target


def labels(record: Case, passage: Words, counts: Counter[str]) -> dict[str, object]:
    """Recompute all labels separately, skipping none if several are acceptable."""
    q = record.query
    actual = q["answers"]
    hints = q.get("plausible_answers", [])
    if q["is_impossible"] == bool(actual):
        raise ValueError("Impossible flag and labels disagree")
    counts["supported"] += int(bool(actual))
    found = [answer(x, record, passage, counts, "answers") for x in actual]
    candidates = [answer(x, record, passage, counts, "plausible") for x in hints]
    counts["no_whole_tokens"] += int(bool(found) and all(k is None for k, _ in found))
    return {
        "qid": q["id"],
        "title": record.title,
        "article": record.article,
        "row": record.row,
        "answers": [list(x) for _, x in found],
        "raw": [x["text"] for x in actual],
        "starts": [i for i, _ in found],
        "chars": [x["answer_start"] for x in actual],
        "plausible": [list(x) for _, x in candidates],
        "plausible_chars": [x["answer_start"] for x in hints],
    }


def payload(record: Case, tag: str, counts: Counter[str], *, gold: bool) -> object:
    """Keep the visible requests separate from the reference check."""
    row = parts(record.text)
    q = parts(record.query["question"])
    if not q:
        raise ValueError("Empty question")
    counts["requests"] += 1
    counts["question_words"] += len(q)
    if gold:
        return labels(record, row, counts)
    if tag != "train":
        return [list(row), list(q)]
    a = record.query["answers"][0]
    _, reply = answer(a, record, row, counts, "answers")
    counts["answer_words"] += len(reply)
    return [list(row), list(q), list(reply)]


def verify(
    path: Path, records: list[Case], tag: str, counts: Counter[str], *, gold: bool
) -> None:
    """Test the saved digest and the complete row, including absence of extra fields."""
    with path.open("rb") as raw:
        digest = hashlib.file_digest(raw, "sha256").hexdigest()
    if path.with_suffix(".sha256").read_text().split() != [digest, str(path)]:
        raise ValueError("Projection digest differs")
    with path.open(encoding="utf-8") as f:
        for i, (s, r) in enumerate(zip_longest(f, records)):
            if (
                not s
                or r is None
                or json.loads(s) != payload(r, tag, counts, gold=gold)
            ):
                raise ValueError((path, i, "Unequal rows"))


def run(tag: str, *, gold: bool) -> Counter[str]:
    """Check a single projection after the corresponding stage has been released."""
    name = "gold" if gold else "examples" if tag == "train" else "requests"
    path = ROOT / tag / f"{name}.jsonl"
    if not path.exists() or (gold and tag == "train"):
        raise ValueError("Projection unavailable")
    counts = Counter(duplicate_contexts=0, discarded=0)
    records = choose(tag, counts)
    counts["articles_emitted"] = len({r.article for r in records})
    counts["contexts_emitted"] = len({r.row for r in records})
    verify(path, records, tag, counts, gold=gold)
    dest = ROOT / "checks" / tag
    dest.mkdir(parents=True, exist_ok=True)
    (dest / f"{name}.tsv").write_text(
        "".join(f"{k}\t{v}\n" for k, v in sorted(counts.items())), encoding="ascii"
    )
    return counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=PARTS)
    parser.add_argument("--gold", action="store_true")
    args = parser.parse_args()
    print(dict(run(args.split, gold=args.gold)))
