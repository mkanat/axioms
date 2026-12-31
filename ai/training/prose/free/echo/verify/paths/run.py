"""Bound repetition avoidance by expanding every distinct eligible continuation."""

from __future__ import annotations

import argparse
import sys
from collections import Counter, defaultdict
from contextlib import ExitStack
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.free.echo.verify.audit import Visible, verify_files
from ai.training.prose.free.echo.verify.offers import order
from ai.training.prose.free.echo.verify.policy import LIMIT
from ai.training.prose.live.engine import Reader

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator
    from pathlib import Path

    from ai.training.prose.free.echo.verify.audit import Prompt
    from ai.training.prose.free.echo.verify.offers import Words


class Draft(NamedTuple):
    """A completed reply or the last unrepeated prefix at a dead end."""

    stop: str
    words: Words

    def repeat(self) -> int:
        """Locate the first block completing a second copy of any six."""
        seen: set[Words] = set()
        for end in range(6, len(self.words) + 1):
            part = self.words[end - 6 : end]
            if part in seen:
                return (end - 1) // 6 * 6
            seen.add(part)
        return -1

    def shared(self, original: Draft) -> int:
        """Count common complete six-position steps before the first difference."""
        common = 0
        for a, b in zip(self.words, original.words, strict=False):
            if a != b:
                break
            common += 1
        return common - common % 6

    def complete(self) -> bool:
        """Require an explicit ending or reaching all 36 words without a repeat."""
        return self.stop in {"End", "limit"} and self.repeat() < 0


def extend(before: Words, choice: Words) -> Draft:
    """Apply one eligible reply and classify the resulting branch."""
    if not choice:
        return Draft("abstain", before)
    if choice[-1] == 0:
        return Draft("End", before + choice[:-1])
    if len(choice) != 6 or len(before) >= LIMIT:
        raise ValueError("Expected a full step")
    words = before + choice
    return Draft("limit" if len(words) == LIMIT else "open", words)


class Tree(NamedTuple):
    """All surviving leaves plus states where every offered reply would repeat."""

    stops: set[Draft]
    visited: int

    def verify(self, original: Draft, signed: Draft, never: Draft) -> None:
        """Check realized paths against the same tree, including unavoidable loops."""
        h = original.repeat()
        if h < 6 or max(leaf.shared(original) for leaf in self.stops) != h:
            raise ValueError("Incorrect shared-prefix ceiling")
        for draft in (signed, never):
            k = draft.repeat()
            if draft.words[:h] != original.words[:h]:
                raise ValueError("Words changed before the first repeated six")
            if k < 0 and draft not in self.stops:
                raise ValueError("Missing observed path")
        k = never.repeat()
        if k >= 0 and Draft("blocked", never.words[:k]) not in self.stops:
            raise ValueError("Never passed up a legal next step")


def explore(offers: Callable[[Words], tuple[Words, ...]]) -> Tree:
    """Visit each different admissible prefix. Each edge commits all six or stops."""
    todo: list[Words] = [()]
    leaves: set[Draft] = set()
    visited = 0
    while todo:
        words = todo.pop()
        visited += 1
        choices = set(offers(words))
        if not choices or (() in choices and len(choices) > 1):
            raise ValueError("Missing or spurious abstention")
        viable = False
        for choice in choices:
            leaf = extend(words, choice)
            if leaf.repeat() >= 0:
                continue
            viable = True
            if leaf.stop == "open":
                todo.append(leaf.words)
            else:
                leaves.add(leaf)
        if not viable:
            leaves.add(Draft("blocked", words))
    return Tree(leaves, visited)


def release(h: int) -> dict[str, int]:
    """Give the number of original positions that must stay fixed."""
    return {
        "at_repeat": h,
        "one_earlier": max(6, h - 6),
        "after_six": 6,
        "from_start": 0,
    }


def upper_bound(
    tree: Tree, original: Draft, signed: Draft, never: Draft
) -> dict[str, Counter[str]]:
    """Count existence per draft, regardless of the number of paths."""
    tree.verify(original, signed, never)
    h = original.repeat()
    length = len(original.words)
    best: dict[str, int] = defaultdict(lambda: -1)
    for leaf in tree.stops:
        shared = leaf.shared(original)
        best[leaf.stop] = max(best[leaf.stop], shared)
        if leaf.complete():
            best["finish"] = max(best["finish"], shared)
            if len(leaf.words) >= length:
                best["long"] = max(best["long"], shared)
            if len(leaf.words) == length and leaf.stop == original.stop:
                best["same"] = max(best["same"], shared)
    out = {}
    for stage, k in release(h).items():
        c = Counter(
            {
                "n": 1,
                "blocked_now": int(Draft("blocked", original.words[:h]) in tree.stops),
                "blocked_only": int(max(best["finish"], best["abstain"]) < k),
                "abstain": int(best["abstain"] >= k),
                "end": int(best["End"] >= k),
                "cap": int(best["limit"] >= k),
                "finish": int(best["finish"] >= k),
                "long": int(best["long"] >= k),
                "same": int(best["same"] >= k),
                "earlier_end_only": int(best["finish"] >= k > best["long"]),
            }
        )
        for tag, actual in (("signed", signed), ("never", never)):
            c[tag + "_finish"] = int(actual.complete())
            c[tag + "_long"] = int(actual.complete() and len(actual.words) >= length)
            c[tag + "_same"] = int(
                actual.complete()
                and actual.stop == original.stop
                and len(actual.words) == length
            )
            if c[tag + "_long"] > c["long"] or c[tag + "_same"] > c["same"]:
                raise ValueError("Too few reachable outcomes")
        out[stage] = c
    return out


def tree_at(reader: Reader, q: Prompt) -> Tree:
    """Use the independent order and eligibility test at every writing decision."""

    def choices(words: Words) -> tuple[Words, ...]:
        e = reader.inspect(q.translate(q.rows[-1] + words))
        choices = order(reader, e, q.prior, len(q.rows[-1]))
        return tuple(q.restore(o).reply for o in choices)

    return explore(choices)


def cases(group: Path, vis: Visible) -> Iterator[tuple[Prompt, Draft, Draft, Draft]]:
    """Read each requested cut, omitting the unaffected originals."""
    with ExitStack() as box:
        files = [
            box.enter_context((group / f"{key}.tsv").open(encoding="ascii"))
            for key in ("combined6", "signed", "never")
        ]
        with (group / "openings.tsv").open(encoding="ascii") as openings:
            for line in openings:
                n, page, row, cut = map(int, line.split())
                drafts = []
                for f in files:
                    request, stop, text = next(f).removesuffix("\n").split("\t")
                    if int(request) != n:
                        raise ValueError("Misaligned draft")
                    drafts.append(Draft(stop, tuple(map(int, text.split()))))
                original, signed, never = drafts
                h = original.repeat()
                if h < 0:
                    if original != signed or original != never:
                        raise ValueError("Changed without a repeat")
                    continue
                yield vis.get(n, page, row, cut), original, signed, never
        if any(f.read(1) for f in files):
            raise ValueError("Excess drafts")


def gather(
    name: str, vis: Visible, r: Reader, split: str
) -> dict[tuple[str, str], Counter[str]]:
    """Check every original draft containing a repeat and keep separate denominators."""
    path = r.base / "prose" / "free"
    group = path / "echo" / split / name
    verify_files(group, path / split / name)
    counts: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    total = visited = largest = 0
    for prompt, original, signed, never in cases(group, vis):
        h = original.repeat()
        tree = tree_at(r, prompt)
        total += 1
        visited += tree.visited
        largest = max(largest, tree.visited)
        for stage, v in upper_bound(tree, original, signed, never).items():
            counts[("all", stage)].update(v)
            counts[(str(h), stage)].update(v)
    print(name, total, visited, largest, file=sys.stderr, flush=True)
    return counts


def run(r: Reader, split: str) -> None:
    """Print the number of openings satisfying each possibility, by panel."""
    data = Visible(r, split)
    labels: list[str] = []
    for panel in ("random", "dispute", "move"):
        counts = gather(panel, data, r, split)
        for (h, stage), record in sorted(counts.items()):
            if not labels:
                labels = list(record.keys())
                print("sample", "h", "stage", *labels, sep="\t")
            print(panel, h, stage, *(record[k] for k in labels), sep="\t")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", choices=("pilot", "dev", "test"))
    config = parser.parse_args()
    with Reader(pilot=config.part == "pilot") as reader:
        run(reader, "dev" if config.part == "pilot" else config.part)
