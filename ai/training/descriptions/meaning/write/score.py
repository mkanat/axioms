"""Compare issued replies only after release of the corresponding short articles."""

from __future__ import annotations

import argparse
import csv
from collections import Counter
from itertools import zip_longest
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.meaning.prepare import DATA
from ai.training.descriptions.meaning.write.input import output

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator
    from pathlib import Path

type Keys = tuple[int, int]
type Words = tuple[str, ...]
type Results = dict[Keys, Words]
type Table = list[dict[str, int | str]]
type Row = dict[str, int | str]

GROUPS = {"answers": "main", "cross": "cross", "compose": "place", "admit": "partner"}


def lines(path: Path) -> Iterator[Words]:
    """Fold case and keep punctuation as separate Masses."""
    with path.open(encoding="utf-8") as f:
        for row in f:
            yield tuple(row.casefold().split())


class Release(NamedTuple):
    """Reference rows and any full descriptions already in the earlier corpus."""

    refs: list[Words]
    seen: set[Words]
    pilot: bool
    paragraphs: set[int] | None = None

    def paired(self, page: int) -> bool:
        """Both rows must exist for the shared answer comparison."""
        return bool(self.refs[page]) and (
            self.paragraphs is None or page in self.paragraphs
        )

    def prompts(self, mode: str) -> Iterator[Keys]:
        """Reproduce the released prompt order independently from the scoring rows."""
        for page, words in enumerate(self.refs):
            if self.pilot and page % 10 != 9:
                continue
            if mode == "blank":
                yield page, 0
            else:
                for cut in range(1, len(words) + 1):
                    yield page, cut

    def tails(self, mode: str) -> Results:
        """Keep every prompt with published words, including terminal prefixes."""
        return {
            (page, cut): self.refs[page][cut:]
            for page, cut in self.prompts(mode)
            if self.paired(page)
        }

    def read(self, path: Path, mode: str) -> tuple[Results, int]:
        """Reject reordered, missing or duplicated answers, then retain all issues."""
        result = {}
        offered = 0
        with path.open(encoding="utf-8") as f:
            for key, line in zip_longest(self.prompts(mode), f):
                if line is None or key is None:
                    raise ValueError(f"Wrong reply count in {path}")
                i, k, status, answer = line.removesuffix("\n").split("\t")
                if (int(i), int(k)) != key:
                    raise ValueError(f"Wrong order in {path} near {key}")
                if status == "pass" and not answer:
                    continue
                if status != "end" or (not int(k) and not answer):
                    raise ValueError(f"Bad answer in {path} near {key}")
                offered += 1
                if self.paired(key[0]):
                    result[key] = tuple(answer.casefold().split())
                elif self.refs[key[0]]:
                    raise ValueError("No paragraph for an issued role")
        return result, offered

    def load(self, path: Path, mode: str) -> Results:
        """Take the scorable replies only."""
        return self.read(path, mode)[0]


def release(split: str, *, pilot: bool, also: Iterable[Words] = ()) -> Release:
    """Count previously seen reference texts independently of the writer."""
    if pilot and split != "dev":
        raise ValueError("Pilot only on dev")
    refs = list(lines(DATA / (split + ".clean.txt")))
    if pilot:
        # All discovery and donor pages in the rehearsal. Test prompts use 9.
        seen = {r for i, r in enumerate(refs) if i % 10 != 9 and r}
    else:
        present = set(refs)
        present.update(also)
        seen = {r for r in lines(DATA / "train.clean.txt") if r and r in present}
    with (DATA / (split + ".first.txt")).open(encoding="utf-8") as f:
        paragraphs = {i for i, row in enumerate(f) if row.strip()}
    return Release(refs, seen, pilot, paragraphs)


def contains(target: Words, answer: Words) -> bool:
    """Return true for a nonempty, consecutive Collection anywhere in the target."""
    return bool(answer) and any(
        target[j : j + len(answer)] == answer
        for j in range(len(target) + 1 - len(answer))
    )


def text_table(dest: Path, rows: Table) -> None:
    """Emit a stable tab-delimited result with field names and no rounded scores."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    with dest.open("w", encoding="utf-8", newline="") as f:
        if rows:
            writer = csv.DictWriter(
                f, list(rows[0]), delimiter="\t", lineterminator="\n"
            )
            writer.writeheader()
            writer.writerows(rows)


def totals(targets: Results, answers: Results, ref: Release) -> Row:
    """Exact answers include End. First includes End only on terminal requests."""
    stats: Counter[str] = Counter()
    for (i, k), a in answers.items():
        b = targets[(i, k)]
        exact = a == b
        novel = ref.refs[i] not in ref.seen
        stats["exact"] += exact
        stats["first"] += a[:1] == b[:1]
        stats["continuous"] += contains(b, a)
        stats["nonterminal"] += bool(b)
        stats["nonterminal_first"] += bool(b) and a[:1] == b[:1]
        stats["nonterminal_exact"] += bool(b) and exact
        stats["end_now"] += not a
        stats["correct_end"] += exact and not b
        stats["novel"] += novel
        stats["novel_exact"] += novel and exact
        stats["novel_nonterminal"] += novel and bool(b)
        stats["novel_nonterminal_exact"] += novel and bool(b) and exact
    return {
        "issued": len(answers),
        **{
            k: stats[k]
            for k in (
                "exact",
                "first",
                "continuous",
                "nonterminal",
                "nonterminal_first",
                "nonterminal_exact",
                "end_now",
                "correct_end",
                "novel",
                "novel_exact",
                "novel_nonterminal",
                "novel_nonterminal_exact",
            )
        },
    }


def compare(targets: Results, left: Results, right: Results) -> Row:
    """Paired changes, reporting coverage differences separately from disagreements."""
    stats: Counter[str] = Counter()
    for key, a in left.items():
        target = targets[key]
        if key not in right:
            stats["left_only_exact"] += a == target
            continue
        b = right[key]
        stats["shared"] += 1
        if a == b:
            stats["identical"] += 1
            stats["identical_exact"] += a == target
            continue
        stats["exact_gain"] += a == target
        stats["exact_loss"] += b == target
        stats["first_gain"] += a[:1] == target[:1] and b[:1] != target[:1]
        stats["first_loss"] += a[:1] != target[:1] and b[:1] == target[:1]
        if target:
            stats["word_gain"] += a[:1] == target[:1] and b[:1] != target[:1]
            stats["word_loss"] += a[:1] != target[:1] and b[:1] == target[:1]
            stats["tail_gain"] += a == target
            stats["tail_loss"] += b == target
    for key, b in right.items():
        if key not in left:
            stats["right_only_exact"] += b == targets[key]
    return {
        "left_only": len(left) - stats["shared"],
        "right_only": len(right) - stats["shared"],
        **{
            k: stats[k]
            for k in (
                "left_only_exact",
                "right_only_exact",
                "shared",
                "identical",
                "identical_exact",
                "exact_gain",
                "exact_loss",
                "first_gain",
                "first_loss",
                "word_gain",
                "word_loss",
                "tail_gain",
                "tail_loss",
            )
        },
    }


def score(root: Path, ref: Release, mode: str) -> None:
    """Measure each writer and its matched alternatives on the same questions."""
    targets = ref.tails(mode)
    base = {
        "prompts": sum(1 for _ in ref.prompts(mode)),
        "labelled": sum(bool(ref.refs[i]) for i, _ in ref.prompts(mode)),
        "all": len(targets),
        "all_nonterminal": sum(bool(value) for value in targets.values()),
        "all_novel": sum(ref.refs[k[0]] not in ref.seen for k in targets),
    }
    aggregate: Table = []
    paired: Table = []
    for folder, name in GROUPS.items():
        where = root / folder
        if not where.is_dir():
            continue
        primary, sent = ref.read(where / (name + ".tsv"), mode)
        for path in sorted(where.glob("*.tsv")):
            if path.stem == "possibilities":
                continue
            which = path.stem
            result, offered = (primary, sent) if which == name else ref.read(path, mode)
            row = {
                "group": folder,
                "writer": which,
                **base,
                "all_issued": offered,
                "no_reference": offered - len(result),
                **totals(targets, result, ref),
            }
            aggregate.append(row)
            if which != name:
                paired.append(
                    {
                        "group": folder,
                        "left": name,
                        "right": which,
                        **compare(targets, primary, result),
                    }
                )
        print(folder, len(primary), "primary replies out of", len(targets))
    if not aggregate:
        raise ValueError("No replies")
    text_table(root / "overall.tsv", aggregate)
    text_table(root / "paired.tsv", paired)


def report(
    split: str, ratios: Iterable[int], modes: Iterable[str], *, pilot: bool
) -> None:
    """Apply one release to the requested settings without rescanning earlier texts."""
    ref = release(split, pilot=pilot)
    for mode in modes:
        for ratio in ratios:
            base = output(pilot=pilot) / (split + "." + mode) / str(ratio)
            score(base, ref, mode)


def main() -> None:
    """Score development or released answers, preserving blanks versus tails."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--ratio", type=int, nargs="+", default=[128])
    parser.add_argument(
        "--mode", choices=("blank", "prefix"), nargs="+", default=["blank", "prefix"]
    )
    args = parser.parse_args()
    report(args.split, args.ratio, args.mode, pilot=args.pilot)


if __name__ == "__main__":
    main()
