"""Check whether a later pairing actually describes the first use of the same Mass."""

from __future__ import annotations

import argparse
import hashlib
from collections import Counter, defaultdict
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import Articles
from ai.training.initials.expand.observe import ROOT, links
from ai.training.initials.expand.score import key, trials

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator, Sequence

    from ai.training.initials.expand.score import Trial

SAMPLE = 120
EACH = 6
SIDES = 24
DESCRIPTIONS = ("label", "alternative", "align", "common")


def digest(text: str) -> str:
    """Assign each comparison a stable uninformative identifier."""
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def selected(cases: Iterable[Trial]) -> Iterator[Trial]:
    """Avoid repeated pages and short spellings, taking every visible circumstance."""
    names: set[str] = set()
    pages: set[int] = set()
    ordinary = (t for t in cases if t.case.kind == "later" and t.marked())
    for t in sorted(ordinary, key=lambda u: key(u.case)):
        x = t.case.prompt.short
        if t.case.page in pages or x in names:
            continue
        names.add(x)
        pages.add(t.case.page)
        yield t
        if len(names) >= SAMPLE:
            break


def extract(row: Sequence[str], i: int, options: set[str]) -> str:
    """Stop before any later pairing or literal proposed spelling in this paragraph."""
    short = row[i]
    end = i + 1 + SIDES
    for v in links(row):
        if row[v.at] == short and v.at > i:
            end = min(end, v.interval()[0])
    tails = [tuple(name.split()) for name in options]
    lower = tuple(w.casefold() for w in row)
    start = max(0, i - SIDES)
    for j in range(start, i):
        for seq in tails:
            if j + len(seq) <= i and lower[j : j + len(seq)] == seq:
                start = max(start, j + len(seq))
    for j in range(i + 1, min(len(row), end)):
        if any(lower[j : j + len(seq)] == seq for seq in tails):
            end = j
            break
    return " ".join([*row[start:i], f"[{short}]", *row[i + 1 : end]])


class Question(NamedTuple):
    """Record the display text separately from its rating key."""

    code: str
    readers: tuple[int, int]
    meaning: str
    prompt: str
    roles: tuple[str, ...]
    item: int


def items(split: str) -> Iterator[Question]:
    """Distribute all readings twice, one candidate per reader per prompt."""
    corpus = Articles(split)
    for i, t in enumerate(selected(trials(split, Counter(), supply=False))):
        c = t.case
        page = corpus.at(c.page)
        row = corpus.paragraphs(page)[c.row - page.first].split()
        if row[c.cut] != c.prompt.short:
            raise ValueError("Shifted position")
        options = {
            "label": t.form(),
            "alternative": t.alternative,
            "align": t.guess.choices["align"],
            "common": t.guess.choices["common"],
        }
        proposed = set(options.values())
        text = extract(row, c.cut, proposed)
        codes = {digest(key(c) + "/" + word): word for word in proposed}
        if len(codes) != len(proposed) or len(codes) > EACH:
            raise ValueError("Incompatible codes")
        for n, (code, word) in enumerate(sorted(codes.items())):
            reader = (i + n) % EACH
            roles = tuple(role for role, name in options.items() if name == word)
            yield Question(code, (reader, reader + EACH), word, text, roles, i)


def packets(split: str, questions: Sequence[Question]) -> None:
    """Save blinded prompts only in the designated temporary location."""
    folder = ROOT / (split + ".readers")
    folder.mkdir(parents=True, exist_ok=True)
    for reader in range(2 * EACH):
        part = sorted(
            (q for q in questions if reader in q.readers),
            key=lambda s: digest(str(reader) + "/" + s.code),
        )
        if len({q.item for q in part}) != len(part):
            raise ValueError("Two proposals from one question in the same packet")
        with (folder / f"{reader:02}.tsv").open("w", encoding="utf-8") as f:
            for q in part:
                f.write(f"{q.code}\t{q.meaning}\t{q.prompt}\n")
        print(reader, len(part))


def judged(lines: Iterable[str], expected: set[str]) -> dict[str, str]:
    """Reject missing comparisons, duplicates and invalid ratings."""
    result: dict[str, str] = {}
    for row in lines:
        code, rating = row.split()
        if code in result or rating not in {"Y", "N", "U", "X"}:
            raise ValueError(row)
        result[code] = rating
    if set(result) != expected:
        raise ValueError("Incomplete ratings")
    return result


def read_by_packet(questions: Sequence[Question]) -> dict[str, str]:
    """Join the returned ratings without carrying the article text into the repo."""
    pairs: dict[str, str] = defaultdict(str)
    for j in range(2 * EACH):
        path = ROOT / "test.readers" / f"{j:02}.ratings"
        rows = path.read_text(encoding="utf-8").splitlines()
        for code, vote in judged(
            rows, {q.code for q in questions if j in q.readers}
        ).items():
            pairs[code] += vote
    return pairs


def publish(questions: Sequence[Question]) -> None:
    """Save a compact readout from the original blind readings."""
    results = read_by_packet(questions)
    with Path(__file__).with_name("ratings.tsv").open("w", encoding="utf-8") as f:
        for code, pair in sorted(results.items()):
            if len(pair) != 2:
                raise ValueError(code)
            f.write(f"{code}\t{pair}\n")


def report(questions: Sequence[Question]) -> None:
    """Preserve uncertainty and agreement instead of treating abstention as negative."""
    rows = (
        Path(__file__).with_name("ratings.tsv").read_text(encoding="utf-8").splitlines()
    )
    answers = dict(line.split("\t") for line in rows)
    if set(answers) != {q.code for q in questions} or len(rows) != len(questions):
        raise ValueError("Different sample")
    for method in (*DESCRIPTIONS, "all"):
        entries = [q for q in questions if method == "all" or method in q.roles]
        pairs = [answers[q.code] for q in entries]
        print(
            method,
            len(entries),
            sorted(Counter("".join(pairs)).items()),
            sorted(Counter("".join(sorted(p)) for p in pairs).items()),
        )
    for a, b in (("label", "alternative"), ("align", "common")):
        s = Counter[str]()
        for i in sorted({q.item for q in questions}):
            votes = {
                role: answers[q.code]
                for q in questions
                if q.item == i
                for role in q.roles
            }
            x, y = (votes[role].count("Y") for role in (a, b))
            s["ahead" if x > y else "behind" if y > x else "same"] += 1
        print(a, b, sorted(s.items()))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("split", choices=("dev", "test"))
    cli.add_argument("action", choices=("packets", "publish", "report"))
    args = cli.parse_args()
    comparisons = list(items(args.split))
    if args.action == "packets":
        packets(args.split, comparisons)
    elif args.split != "test":
        cli.error("Only final test ratings are archived")
    else:
        if args.action == "publish":
            publish(comparisons)
        report(comparisons)
