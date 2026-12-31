"""Check individual claims in masked complete continuations with two agent readers."""

from __future__ import annotations

import argparse
import operator
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.completion.evaluate import key
from ai.training.corpus.articles.lookup import Articles
from ai.training.paragraph_facts.readers import Display, packets, render
from ai.training.paragraph_facts.run import Request
from ai.training.paragraph_facts.transfer.discover import FOLDER, rules
from ai.training.paragraph_facts.transfer.evaluate import Facts, keys
from ai.training.paragraph_facts.transfer.extend import TARGET
from ai.training.paragraph_facts.transfer.generate import Frame, predictions
from ai.training.paragraph_facts.write import from_opening

if TYPE_CHECKING:
    from ai.training.paragraph_facts.transfer.generate import Record

PACKS = FOLDER / "readers"
RESULT = Path(__file__).with_name("readings.tsv")
CODES = {"".join(c) for c in product("PON", "AIUX", "AIUX")}
GROUPS = ("same", "changed", "filled")


def show(books: Articles, frame: Frame, r: Record, method: str) -> str:
    """Show a full proposal, its heading, its lead and the date and name evidence."""
    rows = tuple(books.paragraphs(books.by_id(r.page)))
    words = rows[0].split()
    lead = " ".join(words[:80]) + (" …" if len(words) > 80 else "")
    request = Request(r.title, r.written[method].text)
    parts = [r.title, request.prompt, lead]
    for link, result in zip((frame.first, frame.second), r.pair, strict=True):
        answer = result.choices[method]
        year = from_opening(rows, link).chosen()
        if not answer or year.value != result.year(method):
            raise ValueError("Missing support for recorded sentence")
        parts.append(rows[year.row] if year.row else "opening")
        sentence = render(request, rows[answer.name.paragraph], answer)
        parts.append(sentence.rsplit("\t", 1)[1])
    return "\t".join(parts)


def sample() -> list[Display]:
    """Choose 40 people in each stratum without consulting any external answers."""
    held: dict[str, list[tuple[str, Record]]] = defaultdict(list)
    for r in predictions("baseball"):
        new, old = r.written[TARGET], r.written["both"]
        if not new.complete:
            continue
        group = (
            "filled"
            if not old.complete
            else "changed"
            if old.text.casefold() != new.text.casefold()
            else "same"
        )
        bucket = held[group]
        order = key("four fields/" + r.code)
        if len(bucket) < 40 or order < bucket[-1][0]:
            bucket.append((order, r))
            bucket.sort(key=operator.itemgetter(0))
            del bucket[40:]
    books = Articles("train")
    frame = Frame.load(rules())
    result = []
    for i, g in enumerate(GROUPS):
        for _, r in held[g]:
            for m in (TARGET, "both") if g == "changed" else (TARGET,):
                result.append(
                    Display(r.code, i, m, g == "same", show(books, frame, r, m))
                )
    return result


def prepare(items: list[Display]) -> None:
    """Give each reader no more than one proposed sentence per subject."""
    PACKS.mkdir(parents=True, exist_ok=True)
    for judge in "cd":
        for name, pack in packets(items, judge).items():
            data = "".join(x.line() + "\n" for x in pack)
            (PACKS / f"{name}.tsv").write_text(data, encoding="utf-8")
            print(name, len(pack))


def checked(raw: str, group: list[Display]) -> dict[str, str]:
    """Reject any missing, duplicated, foreign, or malformed judgment."""
    rows = [s.split("\t") for s in raw.splitlines()]
    answers = dict(rows)
    if (
        len(answers) != len(rows)
        or answers.keys() != {x.label() for x in group}
        or any(v not in CODES for v in answers.values())
    ):
        raise ValueError("Malformed judgments")
    return answers


def gather(items: list[Display]) -> None:
    """Recover both readings under each content digest."""
    votes = []
    for judge in "cd":
        all_votes = {}
        for name, group in packets(items, judge).items():
            text = (PACKS / f"{name}.ratings").read_text(encoding="utf-8")
            all_votes.update(checked(text, group))
        if len(all_votes) != len(items):
            raise ValueError("Repeated item")
        votes.append(all_votes)
    a, b = votes
    RESULT.write_text(
        "".join(f"{k}\t{a[k]}\t{b[k]}\n" for k in sorted(a)), encoding="utf-8"
    )


def report(items: list[Display]) -> None:
    """Compare explicit passage support with the exact register spellings."""
    votes = {
        k: (a, b)
        for line in RESULT.read_text(encoding="utf-8").splitlines()
        for k, a, b in [line.split()]
    }
    if len(votes) != len(items) or any(
        x not in CODES for pair in votes.values() for x in pair
    ):
        raise ValueError("Changed item or rating")
    refs = keys("baseball")
    answers = {(item.code, item.method): item for item in items}
    people = {p.code: p for p in predictions("baseball") if (p.code, TARGET) in answers}
    total: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    for entry in items:
        a, b = votes[entry.label()]
        stats = total[(GROUPS[entry.side], entry.method)]
        exact = Facts.proposed(people[entry.code], entry.method) == refs[entry.code]
        strong = a[1:] == b[1:] == "AA"
        stats["trials"] += 1
        stats["agreement"] += a == b
        stats["both_player"] += a[0] == b[0] == "P"
        stats["both_AA"] += strong
        stats["any_X"] += "X" in a + b
        stats["exact"] += exact
        stats["exact_supported"] += exact and strong
    for tag, value in total.items():
        print(*tag, dict(value))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepare", action="store_true")
    parser.add_argument("--gather", action="store_true")
    args = parser.parse_args()
    selected = sample()
    if args.prepare:
        prepare(selected)
    else:
        if args.gather:
            gather(selected)
        report(selected)
