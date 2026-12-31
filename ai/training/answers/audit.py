"""Check re-use, question coverage and the two sides of an indirect answer."""

from __future__ import annotations

import argparse
from collections import Counter
from functools import cache
from typing import TYPE_CHECKING, NamedTuple

from ai.training.answers.discover import (
    CORPUS,
    discover,
    exchange,
    observations,
    recognize,
)
from ai.training.answers.report import answer, correct, read, references
from ai.training.answers.roles import occurrences, vocabulary
from ai.training.answers.study import path
from ai.training.completion.index import ROOT, Index
from ai.training.corpus.encyclopedia import tokenize

if TYPE_CHECKING:
    from ai.training.answers.discover import Frames, Words
    from ai.training.answers.report import Item, Output


def words(text: str) -> Words:
    """Discard punctuation tokens and case. Keep apostrophes and hyphens within words."""
    return tuple(w.casefold() for w in tokenize(text).split() if w[0].isalnum())


@cache
def contains(index: Index, text: str) -> bool:
    """Test every possible word match in every row, skipping punctuation."""
    codes = tuple(index.encode(words(text)))
    if not codes or min(codes) <= 0:
        return False
    if index.contains(codes):
        return True
    pick = min(range(len(codes)), key=lambda i: index.frequency(codes[i]))
    for p in index.witnesses([codes[pick]], 1):
        r = index.row(p)
        start, stop = index.starts[r : r + 2]
        row = tuple(
            code
            for code in index.text[start : stop - 1]
            if index.words[code][0].isalnum()
        )
        if any(
            row[i : i + len(codes)] == codes for i in range(len(row) - len(codes) + 1)
        ):
            return True
    return False


@cache
def together(index: Index, x: str, y: str) -> bool:
    """Look for X and Y anywhere in the same Tatoeba row."""
    a = tuple(index.encode(words(x)))
    b = tuple(index.encode(words(y)))
    rows = {index.row(p) for p in occurrences(index, a)}
    return any(index.row(p) in rows for p in occurrences(index, b))


def match(frames: Frames, question: Words, reply: Words) -> tuple[str, bool]:
    """Check whether any allowed interval could reproduce the observed answer."""
    try:
        frame, echo = recognize(frames, " ".join(question))
    except ValueError:
        return "", False
    label = " ".join(frame.question)
    for a in range(len(reply)):
        for b in range(a + 1, min(a + 4, len(reply)) + 1):
            candidate = frame.reply(echo, reply[a:b])
            if tuple(map(str.casefold, candidate)) == tuple(map(str.casefold, reply)):
                return label, True
    return label, False


def coverage() -> None:
    """Find covered asking turns before considering what the answers say."""
    frames = discover(observations())
    covered: Counter[str] = Counter()
    hits: Counter[str] = Counter()
    count = 0
    with (CORPUS / "test.txt").open(encoding="utf-8") as stream:
        for i, line in enumerate(stream):
            if not (pair := exchange(line, i)):
                continue
            count += 1
            label, same = match(frames, pair.question, pair.answer)
            if label:
                covered[label] += 1
                if same:
                    hits[label] += 1
    print(
        "natural exchanges",
        count,
        "covered",
        sum(covered.values()),
        dict(covered),
        "same answer order",
        dict(hits),
    )


def reasons(index: Index) -> None:
    """Prompt and utterance novelty in the action panel."""
    rows = read(path("reasons"), "reasons")
    for rule in ("combined", "long", "common", "entire"):
        proposed = [r for r in rows if rule in r["choices"]]
        print(
            rule,
            len(proposed),
            "prompt seen",
            sum(contains(index, r["prompt"]) for r in proposed),
            "answer seen",
            sum(contains(index, answer(r, rule)) for r in proposed),
            "ties",
            sum(r["choices"][rule]["ties"] > 1 for r in proposed),
            "complete lookup",
            sum(r["echo"] == r["lookup"] for r in proposed),
        )


class Checks(NamedTuple):
    """The two texts and the candidate set from the main study."""

    dialogue: Index
    text: Index
    allowed: set[Words]

    def cases(self, item: Item, row: Output, rule: str) -> dict[str, bool]:
        """Record even overlapping subsets for the given response."""
        response = answer(row, rule)
        x = item.city
        prompt = row["prompt"]
        offered = any(
            words(lead + item.country) in self.allowed for lead in ("", "the ")
        )
        unseen = not contains(self.dialogue, x)
        no_pair = not together(self.dialogue, x, item.country)
        new_prompt = not contains(self.dialogue, prompt) and not contains(
            self.text, prompt
        )
        new = (
            bool(response)
            and not contains(self.dialogue, response)
            and not contains(self.text, response)
        )
        return {
            "all": True,
            "offered": offered,
            "long_x": len(words(x)) > 1,
            "new_prompt": new_prompt,
            "new_reply": new,
            "both_new": new_prompt and new,
            "no_x": unseen,
            "no_pair": no_pair,
            "single": len(words(item.country)) == 1,
            "first": item.kind == "known",
            "ties": rule in row["choices"] and row["choices"][rule]["ties"] > 1,
            "not_offered": not offered,
            "different": row.get("lookup", x) != x,
        }


def places(dialogue: Index, text: Index, *, details: bool) -> None:
    """Check both sources and all proposed countries independently."""
    refs = references()
    shown = list(observations())
    frame, _ = recognize(discover(shown), "Where is Toronto?")
    checks = Checks(dialogue, text, set(vocabulary(frame, shown)))
    for name in ("primary", "through", "independent", "wide", "small"):
        indirect = name in {"through", "independent"}
        rows = read(
            path(
                "places", small=name == "small", wide=name == "wide", indirect=indirect
            ),
            "places",
        )
        rule = name if indirect else "combined"
        counts: Counter[str] = Counter()
        successes: Counter[str] = Counter()
        for item, row in zip(refs, rows, strict=True):
            response = answer(row, rule)
            hit = correct(item, response)
            cases = checks.cases(item, row, rule)
            for key, positive in cases.items():
                if positive:
                    counts[key] += 1
                    successes[key] += hit
            if details:
                print(
                    name,
                    item.city,
                    item.country,
                    response,
                    int(hit),
                    *(k for k, v in cases.items() if v),
                    sep="\t",
                )
        print(name, " ".join(f"{k}={successes[k]}/{n}" for k, n in counts.items()))


def second_votes(index: Index, word: str, y: str, forbidden: set[int]) -> set[int]:
    """Find the selected word in either direction, up to a stop or row edge."""
    selected: set[int] = set()
    stops = set(index.encode([".", "!", "?"]))
    target = index.ids[y]
    for p in index.witnesses([index.ids[word]], 1):
        r = index.row(p)
        if r in forbidden:
            continue
        left, right = index.starts[r : r + 2]
        for step in (1, -1):
            for delta in range(1, 13):
                q = p + step * delta
                if not left <= q < right - 1 or index.text[q] in stops:
                    break
                if index.text[q] == target:
                    selected.add(r)
                    break
    return selected


def recount(index: Index, row: Output, blocked: set[int]) -> Counter[str]:
    """Check the two parts of a saved result independently of its ranking."""
    echo = tuple(index.encode(words(row["echo"])))
    origins = row["origins"]
    forbidden = {index.row(p) for p in occurrences(index, echo)}
    actual: Counter[str] = Counter()
    for r in forbidden:
        start, end = index.starts[r : r + 2]
        token_ids = set(index.text[start : end - 1])
        if (token_ids.difference(echo)).isdisjoint(blocked):
            actual.update(k for k in origins if index.ids[k] in token_ids)
    if actual != origins:
        raise ValueError(("First votes", row["prompt"]))
    totals: Counter[str] = Counter(first=actual.total())
    for rule in ("through", "independent"):
        if rule not in row["choices"]:
            continue
        y = row["choices"][rule]["text"].casefold()
        if index.ids[y] not in blocked or index.ids[y] in echo:
            raise ValueError((row["prompt"], y))
        for mid, announced in row["routes"][rule].items():
            selected = second_votes(index, mid, y, forbidden)
            if len(selected) != announced or selected & forbidden:
                raise ValueError(("Second votes", row["prompt"], mid, y))
            totals[rule] += len(selected)
    return totals


def paths(english: Index) -> None:
    """Recount all first witnesses and all second votes for the winning Ys."""
    samples = list(observations())
    frame, _ = recognize(discover(samples), "Where is Toronto?")
    inventory = vocabulary(frame, samples)
    targets = {
        k[0]
        for k, v in inventory.items()
        if len(k) == 1 and v.most_common(1)[0][0][0][0].isupper()
    }
    blocked = set(english.encode(sorted(targets)))
    blocked.discard(-1)
    rows = read(path("places", indirect=True), "places")
    totals: Counter[str] = Counter()
    for row in rows:
        totals.update(recount(english, row, blocked))
    print(
        "targets",
        len(targets),
        "in Structured",
        len(blocked),
        "route votes",
        dict(totals),
    )


def main() -> None:
    """Audit coverage, answer re-use or the winning intermediate routes."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--paths", action="store_true")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    text = Index(ROOT / "structured/index")
    if args.paths:
        paths(text)
        return
    dialogue = Index(CORPUS / "index")
    coverage()
    reasons(dialogue)
    places(dialogue, text, details=args.details)


if __name__ == "__main__":
    main()
