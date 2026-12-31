"""Compare fragments as entire units and as edges of larger units."""

from __future__ import annotations

import argparse
from collections import Counter
from contextlib import ExitStack
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.prepare import number
from ai.training.unspaced_rewrite.cuts import derive
from ai.training.unspaced_rewrite.learn import DATA, WORK, Source, digest, save
from ai.training.wordspaces import stream

if TYPE_CHECKING:
    from ai.training.unspaced_rewrite.cuts import Divisions

PART = "edges"
DIRECTORY = WORK / PART
BASES = ("again", "adjacent", "mass")
METHODS = ("all", "ing", "same", "opposite", "pooled", "frequent")
type Rules = dict[str, Divisions]


def split(group: str) -> str:
    """Withhold two new sets of components from the earlier inner training rows."""
    if number(f"paired-cuts-{group}") % 10 < 2:
        return ""
    remainder = number(f"unit-edges-{group}") % 10
    return {0: "dev", 1: "test"}.get(remainder, "train")


def prepare() -> None:
    """Repeat both stages of discovery without any of the new evaluation rows."""
    folder = DIRECTORY / "source"
    folder.mkdir(parents=True, exist_ok=True)
    counts: Counter[str] = Counter()
    with ExitStack() as stack:
        files = {
            part: stack.enter_context((folder / f"{part}.txt").open("wb"))
            for part in stream.SPLITS
        }
        raw = stack.enter_context((DATA / "train.txt").open("rb"))
        groups = stack.enter_context((DATA / "train.groups").open(encoding="ascii"))
        for line, key in zip(raw, groups, strict=True):
            part = split(key.strip())
            counts[part] += 1
            if part:
                files[part].write(line)
    print("Assignment (empty means excluded)", dict(counts), flush=True)
    stream.segment(folder, DIRECTORY / "projected", DIRECTORY / "cache")
    save(Source("inferred", PART))


class Evidence(NamedTuple):
    """Counts at Start, End and both boundaries of an inferred Mass."""

    whole: Counter[str]
    start: Counter[str]
    end: Counter[str]

    @classmethod
    def observe(cls, whole: Counter[str]) -> Evidence:
        """Count every occurrence as a proper prefix or suffix of an inferred unit."""
        start: Counter[str] = Counter()
        end: Counter[str] = Counter()
        for word, count in whole.items():
            for i in range(1, len(word)):
                if word[:i] in whole:
                    start[word[:i]] += count
                if word[i:] in whole:
                    end[word[i:]] += count
        return cls(whole, start, end)

    def compare(self, word: str, i: int) -> tuple[int, int, int]:
        """Omit the very unit under consideration from both nested comparisons."""
        if not (0 < i < len(word) and self.whole[word]):
            raise ValueError("Need an internal position of a training unit")
        a, b = word[:i], word[i:]
        if not self.whole[a] or not self.whole[b]:
            raise ValueError("Need both pieces as whole inferred units")
        n = self.whole[word]
        same = self.start[a] + self.end[b] - 2 * n
        opposite = (
            self.end[a]
            + self.start[b]
            - n * (int(word.endswith(a)) + int(word.startswith(b)))
        )
        return self.whole[a] + self.whole[b], same, opposite


def filter_cuts(evidence: Evidence, cuts: Divisions) -> Rules:
    """Filter a fixed set of proposed cuts without changing their positions."""
    results: Rules = {name: {} for name in METHODS}
    weights: dict[str, int] = {}
    for word, at in cuts.items():
        whole, same, opposite = evidence.compare(word, at)
        weights[word] = whole
        for name, keep in (
            ("all", True),
            ("ing", not word.endswith("ing")),
            ("same", same <= 3 * whole),
            ("opposite", opposite <= 3 * whole),
            ("pooled", same + opposite <= 6 * whole),
        ):
            if keep:
                results[name][word] = at
    ranked = sorted(cuts, key=lambda w: (-weights[w], w))
    for word in ranked[: len(results["same"])]:
        results["frequent"][word] = cuts[word]
    return results


def freeze() -> None:
    """Write every candidate policy using only the inferred training units."""
    source = Source("inferred", PART)
    counts = Counter(word for row in source.rows("train") for word in row)
    evidence = Evidence.observe(counts)
    proposals = derive(PART)
    for base in BASES:
        options = filter_cuts(evidence, proposals[base])
        path = DIRECTORY / f"{base}.tsv"
        with path.open("w", encoding="ascii") as out:
            print(
                "unit",
                "cut",
                "whole",
                "same_count",
                "opposite_count",
                *METHODS,
                sep="\t",
                file=out,
            )
            for word, at in sorted(proposals[base].items()):
                flags = [int(word in options[m]) for m in METHODS]
                print(word, at, *evidence.compare(word, at), *flags, sep="\t", file=out)
        print(path, digest(path), flush=True)


def read() -> Rules:
    """Read frozen policies without any training files."""
    rules: Rules = {"initial": {}}
    for base in BASES:
        with (DIRECTORY / f"{base}.tsv").open(encoding="ascii") as source:
            if tuple(next(source).split()[5:]) != METHODS:
                raise ValueError("Unexpected policy names")
            options: Rules = {method: {} for method in METHODS}
            for line in source:
                word, at, _, _, _, *flags = line.split()
                for key, flag in zip(METHODS, flags, strict=True):
                    if flag == "1":
                        options[key][word] = int(at)
                    elif flag != "0":
                        raise ValueError("Unknown decision")
            rules.update({f"{base}.{name}": value for name, value in options.items()})
    return rules


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=["prepare", "freeze"])
    if parser.parse_args().step == "prepare":
        prepare()
    else:
        freeze()
