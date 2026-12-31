"""Project natural English passages and questions without revealing reference positions."""

from __future__ import annotations

import argparse
import hashlib
import json
import urllib.request
from collections import Counter
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NotRequired, TypedDict

from ai.training.inquiries.data import ROOT, TOKEN, fold, tokenize

if TYPE_CHECKING:
    from collections.abc import Iterator
    from typing import TextIO

    from ai.training.inquiries.data import Words


ORIGIN = "https://rajpurkar.github.io/SQuAD-explorer/dataset/"
TRAIN = "train-v2.0.json"
FINAL = "dev-v2.0.json"
DIGEST = {
    TRAIN: "68dcfbb971bd3e96d5b46c7177b16c1a4e7d4bdef19fb204502738552dede002",
    FINAL: "80a5225e94905956a6446d296ca1093975c4d3b3260f1d6c8f68bc2ab77182d8",
}


class Span(TypedDict):
    """One contiguous substring of the text."""

    text: str
    answer_start: int


class Question(TypedDict):
    """One independently addressed request."""

    id: str
    question: str
    answers: list[Span]
    is_impossible: bool
    plausible_answers: NotRequired[list[Span]]


class Passage(TypedDict):
    """One text and the questions posed about it."""

    context: str
    qas: list[Question]


class Article(TypedDict):
    """Keep articles intact when assigning examples to a group."""

    title: str
    paragraphs: list[Passage]


def digest(path: Path) -> str:
    """Check the bytes of a complete input or output."""
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def raw(name: str) -> list[Article]:
    """Read the public source file only when needed, after checking its digest."""
    folder = ROOT / "raw"
    path = folder / name
    if not path.exists():
        folder.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=folder) as tmp:
            dest = Path(tmp) / name
            url = ORIGIN + name
            if url not in {ORIGIN + k for k in DIGEST}:
                raise ValueError("Unknown download")
            urllib.request.urlretrieve(url, dest)  # ruff: ignore[suspicious-url-open-usage]
            if digest(dest) != DIGEST[name]:
                raise ValueError("Unexpected download digest")
            dest.replace(path)
    if digest(path) != DIGEST[name]:
        raise ValueError("Source file differs")
    source = json.loads(path.read_bytes())
    if source["version"] != "v2.0":
        raise ValueError("Unexpected source version")
    data: list[Article] = source["data"]
    return data


def key(namespace: str, item: str) -> bytes:
    """Order by a stable digest with an explicit namespace."""
    return hashlib.sha256(f"inquiries/{namespace}/{item}".encode()).digest()


def assigned(articles: list[Article], size: int = 44) -> dict[str, str]:
    """Use two disjoint groups of articles from the public training file."""
    titles = [a["title"].casefold() for a in articles]
    if len(titles) != len(set(titles)) or 2 * size >= len(titles):
        raise ValueError("Unsafe article partition")
    return {
        t: ("reserve" if i < size else "dev" if i < 2 * size else "train")
        for i, t in enumerate(sorted(titles, key=lambda t: key("article", t)))
    }


def lines(articles: list[Article]) -> Iterator[tuple[int, int, str, Passage]]:
    """Use zero-based paragraph numbers in global source order, prior to any exclusions."""
    i = 0
    for a, d in enumerate(articles):
        for p in d["paragraphs"]:
            yield a, i, d["title"], p
            i += 1


def offset(text: str, a: Span) -> tuple[int, int, Words]:
    """Reject any misplaced or empty annotation."""
    i = a["answer_start"]
    phrase = a["text"]
    j = i + len(phrase)
    answer = tokenize(phrase)
    if not answer or i < 0 or text[i:j] != phrase:
        raise ValueError("Invalid annotated interval")
    return i, j, answer


def dump(stream: TextIO, row: object) -> None:
    """Store JSON lines with UTF-8 text."""
    print(json.dumps(row, ensure_ascii=False, separators=(",", ":")), file=stream)


def publish(folder: Path, stage: Path) -> None:
    """Install complete files and issue an independent digest for each."""
    folder.mkdir(parents=True, exist_ok=True)
    for src in sorted(stage.glob("*.jsonl")):
        path = folder / src.name
        h = digest(src)
        if path.exists() and digest(path) != h:
            raise ValueError(f"Refusing to replace different content at {path}")
        src.replace(path)
        path.with_suffix(".sha256").write_text(f"{h}  {path}\n", encoding="ascii")


def select(split: str) -> tuple[list[Article], dict[str, str], set[Words]]:
    """Keep all requests for an article in one group. Drop later duplicate passages."""
    articles = raw(TRAIN)
    buckets = assigned(articles)
    if split != "final":
        return articles, buckets, set()
    seen = {fold(tokenize(p["context"])) for *_, p in lines(articles)}
    other = raw(FINAL)
    keys = {a["title"].casefold() for a in other}
    if keys & set(buckets) or len(keys) != len(other):
        raise ValueError("Article overlap or repetition")
    return other, dict.fromkeys(keys, "final"), seen


type Case = tuple[int, int, str, str, Question]


def cases(split: str) -> tuple[list[Case], Counter[str]]:
    """Order independently of source labels. Keep the earliest folded context."""
    articles, buckets, seen = select(split)
    stats: Counter[str] = Counter()
    examples: list[Case] = []
    ids: set[str] = set()
    stats["articles"] = sum(g == split for g in buckets.values())
    for a, i, title, p in lines(articles):
        row = tokenize(p["context"])
        k = fold(row)
        duplicate = k in seen
        seen.add(k)
        if buckets[title.casefold()] != split:
            continue
        if duplicate:
            stats["duplicates"] += 1
            stats["skipped_questions"] += len(p["qas"])
            continue
        if not row:
            raise ValueError("Empty paragraph")
        stats["passages"] += 1
        stats["passage_tokens"] += len(row)
        for q in p["qas"]:
            if q["id"] in ids:
                raise ValueError("Repeated question identifier")
            ids.add(q["id"])
            examples.append((a, i, title, p["context"], q))
    examples.sort(key=lambda r: key("order", r[-1]["id"]))
    return examples, stats


def reference(record: Case) -> dict[str, object]:
    """Keep raw characters, token offsets and spelling exactly as the source supplies."""
    a, i, title, text, q = record
    positions = {m.start(): j for j, m in enumerate(TOKEN.finditer(text))}
    endings = {m.end(): j + 1 for j, m in enumerate(TOKEN.finditer(text))}
    spans = [offset(text, x) for x in q["answers"]]
    plausible = [offset(text, x) for x in q.get("plausible_answers", [])]
    if q["is_impossible"] != (not spans):
        raise ValueError("Ambiguous answerability")
    starts = [
        positions[b]
        if b in positions and endings.get(e) == positions[b] + len(w)
        else None
        for b, e, w in spans
    ]
    return {
        "article": a,
        "row": i,
        "title": title,
        "qid": q["id"],
        "starts": starts,
        "answers": [w for _, _, w in spans],
        "plausible": [w for _, _, w in plausible],
        "raw": [text[b:e] for b, e, _ in spans],
        "chars": [b for b, _, _ in spans],
        "plausible_chars": [b for b, _, _ in plausible],
    }


def write(split: str, *, answers: bool) -> None:
    """Give the writer only admissible inputs. Store annotations separately."""
    examples, stats = cases(split)
    with TemporaryDirectory(dir=ROOT) as tmp:
        stage = Path(tmp)
        with ExitStack() as files:

            def sink(name: str) -> TextIO:
                return files.enter_context(
                    (stage / f"{name}.jsonl").open("w", encoding="utf-8")
                )

            stream = sink("examples" if split == "train" else "requests")
            labels = sink("gold") if answers and split != "train" else None
            for r in examples:
                _, _, _, context, q = r
                row = tokenize(context)
                words = tokenize(q["question"])
                if not words:
                    raise ValueError("Empty question")
                stats["questions"] += 1
                stats["question_tokens"] += len(words)
                if split == "train":
                    if q["is_impossible"]:
                        continue
                    a = offset(context, q["answers"][0])[2]
                    dump(stream, (row, words, a))
                    stats["demonstrations"] += 1
                    stats["answer_tokens"] += len(a)
                else:
                    dump(stream, (row, words))
                    if labels:
                        dump(labels, reference(r))
                        stats["answerable"] += bool(q["answers"])
        publish(ROOT / split, stage)
        print(split, dict(stats), flush=True)


def main() -> None:
    """Keep separate projections for each source and evaluation stage."""
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("split", choices=("train", "dev", "reserve", "final"))
    p.add_argument(
        "--answers",
        action="store_true",
        help="also export reference positions in a separate file",
    )
    args = p.parse_args()
    write(args.split, answers=args.answers)


if __name__ == "__main__":
    main()
