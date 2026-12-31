"""Compare continuations inferred inside a prompt with continuations from a corpus."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict, deque
from fractions import Fraction
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.continuation.matrix import Matrix
from ai.training.parallel.align import (
    complete,
    end_masses,
    parse,
    spell,
    split_rows,
    tokenize,
    whole,
)
from ai.training.parallel.compose import compose, mixed
from ai.training.parallel.controls import contiguous, edit, fresh

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.parallel.align import Row

ROOT = Path("tmp/symbols")
BROWN = ROOT / "brown/train.txt"
PANELS = ("prompts.tsv", "replication.tsv", "spelling.tsv")
WIDTH = 5


def rows(corpus: str, split: str) -> Iterator[tuple[str, list[Row], Row, Row]]:
    """Present each prefix after up to eight earlier rows in the same document."""
    path = ROOT / corpus / f"{split}.txt"
    ends = end_masses(BROWN) if corpus == "wiki" else set()
    prior: deque[Row] = deque(maxlen=8)
    last = ""
    with (
        path.open(encoding="utf-8") as body,
        path.with_suffix(".ids").open(encoding="utf-8") as ids,
    ):
        for doc, line in zip(ids, body, strict=True):
            if doc != last:
                prior.clear()
                last = doc
            paragraph = tuple(line.casefold().split())
            finished, remainder = split_rows(paragraph, ends)
            if remainder:
                finished.append(remainder)
            for row in finished:
                if len(row) >= WIDTH:
                    yield doc.strip(), list(prior), row[:WIDTH], row[WIDTH:]
                prior.append(row)


def replay(matrix: Matrix, prefix: Row) -> list[Row]:
    """Reuse the corpus experiment's first choices and endpoint-constrained replay."""
    result: list[Row] = []
    for first in matrix.choices(prefix).get("repeated", ()):
        distance = matrix.distances(prefix, first)["origins"]
        result.append(matrix.bounded(prefix, first, distance)["replay"])
    return result


class Results:
    """Score tied full outputs uniformly. An abstention earns no credit."""

    def __init__(self) -> None:
        """Start with empty counters for each method."""
        self.totals: Counter[str] = Counter()
        self.credit: dict[str, dict[str, Fraction]] = defaultdict(
            lambda: defaultdict(Fraction)
        )

    def add(
        self,
        history: list[Row],
        prefix: Row,
        actual: Row,
        outputs: dict[str, list[Row]],
    ) -> None:
        """Record exact hits separately from first-symbol and three-symbol hits."""
        has_word = any(word.isalpha() for word in actual)
        first_word = bool(actual) and actual[0].isalpha()
        possible = set(actual).issubset(set(prefix).union(*history))
        new_words = fresh(history, prefix, actual)
        self.totals.update(
            rows=1,
            alpha=first_word,
            three=len(actual) >= 3,
            word=has_word,
            visible=possible,
            visible_word=has_word and possible,
            fresh=new_words,
        )
        for name, answers in outputs.items():
            credit = self.credit[name]
            credit["covered"] += int(bool(answers))
            credit["ties"] += int(len(answers) > 1)
            for answer in answers:
                inc = Fraction(1, len(answers))
                credit["one"] += inc * (answer[:1] == actual[:1])
                credit["alpha"] += inc * (first_word and answer[:1] == actual[:1])
                credit["three"] += inc * (len(actual) >= 3 and answer[:3] == actual[:3])
                credit["full"] += inc * (answer == actual)
                credit["word"] += inc * (has_word and answer == actual)
                credit["new"] += inc * (
                    answer == actual
                    and has_word
                    and not any(row[-len(actual) :] == actual for row in history)
                )
                credit["fresh"] += inc * (answer == actual and new_words)

    def show(self, label: str) -> None:
        """Print counts, including denominators for each subset."""
        print(label, dict(self.totals))
        fields = [
            "covered",
            "ties",
            "one",
            "alpha",
            "three",
            "full",
            "word",
            "new",
            "fresh",
        ]
        print("method", *fields)
        for method, counts in self.credit.items():
            print(method, *(round(float(counts[k]), 2) for k in fields))


def corpus_test(corpus: str, split: str) -> None:
    """Use corpus evidence on Brown and Books to check the local decision."""
    matrix = None
    if corpus != "wiki":
        with (ROOT / corpus / "train.txt").open(encoding="utf-8") as lines:
            matrix = Matrix(tuple(line.casefold().split()) for line in lines)
    overall = Results()
    strong = Results()
    by_width: dict[int, Results] = defaultdict(Results)
    by_doc: dict[str, Fraction] = defaultdict(Fraction)
    levels: dict[int, dict[str, Fraction]] = defaultdict(lambda: defaultdict(Fraction))
    for doc, history, prefix, actual in rows(corpus, split):
        support, unordered, outputs = complete(history, prefix)
        width, outputs["copy"] = contiguous(history, prefix)
        if matrix:
            outputs["corpus"] = replay(matrix, prefix)
            outputs["corpus+bag"] = outputs["bag" if unordered >= 3 else "corpus"]
            outputs["corpus+pair"] = outputs["pair" if support >= 3 else "corpus"]
            outputs["corpus+copy"] = outputs["copy" if width >= 2 else "corpus"]
            levels[support]["trials"] += 1
            for mode, sign in (("pair", 1), ("corpus", -1)):
                answers = outputs[mode]
                hits = sum(row[:1] == actual[:1] for row in answers)
                credit = Fraction(hits, len(answers) or 1)
                levels[support][mode] += credit
                if support >= 3:
                    by_doc[doc] += sign * credit
        overall.totals["bag_eligible"] += unordered >= 3
        overall.totals["copy_eligible"] += width >= 2
        overall.add(history, prefix, actual, outputs)
        if support >= 3:
            strong.add(history, prefix, actual, outputs)
            by_width[min(3, width)].add(history, prefix, actual, outputs)
    overall.show(f"{corpus} {split} all")
    strong.show(f"{corpus} {split} strong")
    for width, group in sorted(by_width.items()):
        group.show(
            f"{corpus} {split} strong, contiguous width {width}{'+' if width == 3 else ''}"
        )
    if by_doc:
        print("signed matches, trials, next token local, next token corpus")
        for matches, group in sorted(levels.items()):
            print(
                matches,
                group["trials"],
                round(float(group["pair"]), 2),
                round(float(group["corpus"]), 2),
            )
        print(
            "documents ahead tied behind",
            sum(x > 0 for x in by_doc.values()),
            sum(x == 0 for x in by_doc.values()),
            sum(x < 0 for x in by_doc.values()),
        )


def prompt(history: list[Row], prefix: Row) -> tuple[int, int, dict[str, list[Row]]]:
    """Also try the follow-up experiments for short parallel prompts."""
    support, unordered, outputs = complete(history, prefix)
    outputs["copy"] = contiguous(history, prefix)[1]
    outputs["whole"] = whole(history, prefix, outputs["pair"])
    outputs["letters"] = spell(history, prefix, outputs["whole"])
    outputs["rotated"] = spell(history, prefix, outputs["whole"], rotate=True)
    outputs["edit"] = edit(history, prefix)
    outputs["edit+repeat"] = edit(history, prefix, repeat=True)
    return support, unordered, outputs


def authored(panel: Path, *, examples: bool) -> None:
    """Run independently authored continuations and matched scrambled controls."""
    groups: dict[str, Results] = defaultdict(Results)
    for index, row in enumerate(panel.read_text(encoding="utf-8").splitlines(), 1):
        kind, text, expected = row.split("\t")
        history, prefix = parse(text, BROWN)
        _, _, outputs = prompt(history, prefix)
        group = kind.rsplit("_", 1)[-1] if panel.stem == "spelling" else kind
        for key in (panel.stem, group):
            groups[key].add(history, prefix, tokenize(expected), outputs)
        if examples:
            print(
                panel.stem,
                index,
                kind,
                text,
                "reuse",
                outputs["reuse"],
                "pair",
                outputs["pair"],
                "whole",
                outputs["whole"],
                "letters",
                outputs["letters"],
                "edit",
                outputs["edit"],
                "expected",
                expected,
                "fresh",
                fresh(history, prefix, tokenize(expected)),
            )
    for key, results in groups.items():
        results.show(key)


def proposals() -> Iterator[tuple[str, str, bool]]:
    """Take the unique proposals for the independent spelling panel."""
    panel = Path(__file__).with_name("spelling.tsv")
    for line in panel.read_text(encoding="utf-8").splitlines():
        _, text, expected = line.split("\t")
        history, prefix = parse(text, BROWN)
        guesses = prompt(history, prefix)[-1]["letters"]
        if len(guesses) == 1:
            (guess,) = guesses[0]
            yield prefix[-1].casefold(), guess, guesses[0] == tokenize(expected)


def attest(corpus: str) -> None:
    """Check the proposals against each Mass and two signed columns."""
    trials = list(proposals())
    forms = {word.casefold() for _, word, _ in trials}
    exact: set[str] = set()
    folded: set[str] = set()
    left: set[tuple[str, str]] = set()
    right: set[tuple[str, str]] = set()
    with (ROOT / corpus / "train.txt").open(encoding="utf-8") as lines:
        for line in lines:
            row = line.split()
            for i, raw in enumerate(row):
                word = raw.casefold()
                if word in forms:
                    exact.add(raw)
                    folded.add(word)
                    if i:
                        left.add((row[i - 1].casefold(), word))
                    if i + 1 < len(row):
                        right.add((row[i + 1].casefold(), word))
    hits: dict[str, Counter[bool]] = defaultdict(Counter)
    for origin, guess, ok in trials:
        word = guess.casefold()
        hits["issued"][ok] += 1
        hits["exact"][ok] += guess in exact
        hits["folded"][ok] += word in folded
        hits["left"][ok] += (origin, word) in left
        hits["right"][ok] += (origin, word) in right
    print("check correct incorrect")
    for mode, counts in hits.items():
        print(mode, counts[True], counts[False])


def main() -> None:
    """Try an arbitrary prompt, rerun the panel, or score held-out English."""
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--prompt", help="optional | to separate rows")
    mode.add_argument("--corpus", choices=("brown", "books", "wiki"))
    mode.add_argument("--attest", choices=("brown", "books", "wiki"))
    parser.add_argument("--split", choices=("dev", "test"), default="dev")
    parser.add_argument("--examples", action="store_true")
    args = parser.parse_args()
    if args.prompt:
        history, prefix = parse(args.prompt, BROWN)
        support, unordered, outputs = prompt(history, prefix)
        outputs.update(compose(history, prefix, controls=True))
        outputs.update(mixed(history, prefix))
        print("signed matches", support, "unordered matches", unordered)
        for mode, answers in outputs.items():
            print(
                mode,
                " / ".join(" ".join(row) or "(End)" for row in answers)
                or "(no evidence)",
            )
    elif args.attest:
        attest(args.attest)
    elif args.corpus:
        corpus_test(args.corpus, args.split)
    else:
        for panel in PANELS:
            authored(Path(__file__).with_name(panel), examples=args.examples)


if __name__ == "__main__":
    main()
