"""Test a learned dependence on earlier Masses in separate groups and books."""

from __future__ import annotations

import argparse
from collections import defaultdict
from typing import TYPE_CHECKING, override

from ai.training.corpus.encyclopedia import tokenize
from ai.training.corpus.overlap import excluded
from ai.training.corpus.tatoeba import DEST, SPLITS, words
from ai.training.questions.conditions import Restrictions
from ai.training.questions.families import Family, read
from ai.training.questions.family import FamilyStudy, fold
from ai.training.questions.panel import WORK, Item, eligible, evaluate, pool, priority
from ai.training.questions.run import Observations
from ai.training.questions.scale import MARK, PG
from ai.training.questions.score import references
from ai.training.questions.study import Writer, predict

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.questions.panel import Words


def label(seq: Words, family: Family) -> str:
    """Name the source beginning even if none or multiple occur."""
    parts = [family.parts[w][0] for w in seq if w in family.parts]
    if parts:
        return parts[0] if len(parts) == 1 else "several"
    return "other"


def rank(q: Item) -> bytes:
    """Use a new ordering fixed for this replication."""
    return priority("repeat/" + q.uid)


def natural(book: Observations, family: Family) -> list[Item]:
    """Use new development groups after removing the earlier panel."""
    used = set(references("dev"))
    _, v, w = family.roots
    result = []
    for direction, items in pool("dev").items():
        groups: dict[str, list[Item]] = defaultdict(list)
        for q in items:
            if q.uid in used:
                continue
            seq = fold(q.text)
            if direction == "tell" and seq[0] not in book.mobile:
                continue
            groups[label(seq, family)].append(q)
        quotas = {w: 570, v: 150} if direction == "tell" else {w: 160, v: 160}
        quotas["other"] = 80
        for group, n in quotas.items():
            print(direction, group, len(groups[group]), "take", n)
            if len(groups[group]) < n:
                raise ValueError(f"Insufficient {group} rows")
            result.extend(sorted(groups[group], key=rank)[:n])
    return result


def questions(book: Observations) -> Iterator[Item]:
    """Use question stretches of the same 59 held-out books as the scale study."""
    bad = excluded("test")
    with (
        (PG / "test.ids").open(encoding="utf-8") as ids,
        (PG / "test.txt").open(encoding="utf-8") as body,
    ):
        for i, (doc, line) in enumerate(zip(ids, body, strict=True)):
            name = doc.strip()
            if name in bad:
                continue
            start = 0
            for j, match in enumerate(MARK.finditer(line)):
                if line[match.end() - 1] == "?":
                    seq = (*line[start : match.start()].split(), "?")
                    if eligible(seq) and seq[0].casefold() in book.mobile:
                        yield Item(f"pg-{i}-{j}", seq, "books", name)
                start = match.end()


def changed(
    rows: list[Item], book: Observations, tests: Restrictions
) -> Iterator[Item]:
    """Extend the first word by a recurring ending, keeping the rest exactly."""
    extension = tests.extensions(book.mobile)
    for q in rows:
        seq = fold(q.text)
        if (
            seq[-1] == "?"
            and seq[0] in extension
            and label(seq, tests.family) == tests.family.roots.end
        ):
            h = extension[seq[0]]
            yield Item("pair-" + q.uid, (h.capitalize(), *q.text[1:]), q.owner, q.group)


def distinct(items: Iterator[Item]) -> dict[str, Item]:
    """Keep the first case and drop subsequent punctuation-insensitive duplicates."""
    records = {}
    for q in items:
        records.setdefault(words(" ".join(q.text)), q)
    return records


def additional(
    natural_rows: list[Item], book: Observations, tests: Restrictions
) -> tuple[list[Item], list[Item]]:
    """Exclude accidental matches anywhere in Tatoeba, using no held-out links."""
    pg = distinct(questions(book))
    paired = distinct(changed(natural_rows, book, tests))
    print("Distinct books and extensions", len(pg), len(paired))
    for split in SPLITS:
        with (DEST / f"{split}.txt").open(encoding="utf-8") as stream:
            for line in stream:
                key = words(line)
                pg.pop(key, None)
                paired.pop(key, None)
    for key in paired:
        pg.pop(key, None)
    print("After exclusions", len(pg), len(paired))
    groups: dict[str, list[Item]] = defaultdict(list)
    for q in pg.values():
        groups[label(fold(q.text), tests.family)].append(q)
    keep = groups[tests.family.roots.end]
    print("Books with final beginning", len(keep), "other", len(groups["other"]))
    if len(keep) > 160 or len(groups["other"]) < 160 - len(keep) or len(paired) < 160:
        raise ValueError("Unexpected source counts")
    chosen = [*keep, *sorted(groups["other"], key=rank)[: 160 - len(keep)]]
    return chosen, sorted(paired.values(), key=rank)[:160]


def draw(book: Observations, tests: Restrictions) -> list[Item]:
    """Keep natural and intervened sentences in separate prediction blocks."""
    originals = natural(book, tests.family)
    pg, paired = additional(originals, book, tests)
    return (
        sorted(originals + pg, key=lambda q: priority("repeat/file/" + q.uid)) + paired
    )


def sheets(cases: list[Item]) -> list[Item]:
    """Mix fillers with each side of the pairs, concealing the source IDs."""
    natural_rows, paired = cases[:-160], cases[-160:]
    originals = {q.uid.removeprefix("pair-") for q in paired}
    twins = [q for q in natural_rows if q.uid in originals]
    other = [q for q in natural_rows if q.uid not in originals]
    if len(twins) != 160 or len(other) != 1200:
        raise ValueError("Incomplete pairs")
    first = sorted(twins + other[:640], key=lambda q: priority("repeat/read/" + q.uid))
    second = sorted(
        paired + other[640:], key=lambda q: priority("repeat/read/" + q.uid)
    )
    return first + second


class Conditional(Writer):
    """Compare the earlier outputs with each condition on the following family."""

    def __init__(self, cases: list[Item], tests: Restrictions) -> None:
        """Use one set of complete rewrites throughout."""
        self.study = FamilyStudy([fold(q.text) for q in cases])
        self.tests = tests

    @override
    def outputs(self, words: Words) -> dict[str, Words]:
        """Change no more than the spelling at one surviving family site."""
        early = self.study.outputs(words)
        results = {name: early[name] for name in ("base", "swap", "oriented", "signed")}
        results.update(self.tests.choices(fold(words), early["base"], early["swap"]))
        return results


def main() -> None:
    """Keep paired source membership and unique IDs in the local files."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collect", action="store_true")
    parser.add_argument("sentences", nargs="*")
    args = parser.parse_args()
    book = Observations("full")
    tests = Restrictions(Family(read(), book.usage))
    if args.sentences:
        examples = [
            Item(str(i), tuple(tokenize(txt).split()), "", "")
            for i, txt in enumerate(args.sentences)
        ]
        writer = Conditional(examples, tests)
        for example in examples:
            print(" ".join(example.text))
            choices = writer.outputs(example.text)
            for method in ("base", "oriented", "first", "realigned"):
                print(method, " ".join(choices[method]) or "—")
        return
    cases = draw(book, tests)
    if not args.collect:
        predict(cases, Conditional(cases, tests), WORK / "full-repeat.tsv")
    evaluate("repeat", sheets(cases), collect=args.collect, blind_ids=True)


if __name__ == "__main__":
    main()
