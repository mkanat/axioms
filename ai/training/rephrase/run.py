"""Offer a new reading of an English row using only observed interval exchanges."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.encyclopedia import tokenize
from ai.training.rephrase.exchanges import TRAIN, anchors, read
from ai.training.rephrase.optional import evidence, slots

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.rephrase.exchanges import Exchange, Words
    from ai.training.rephrase.optional import Slot


def letters(part: Words) -> str:
    """Read an interval one letter at a time, in order."""
    return "".join(c for w in part for c in w if c.isalpha())


def preserved(first: Words, second: Words) -> bool:
    """Ask whether the shorter spelling can be found in order in the longer."""
    small, large = sorted((letters(first), letters(second)), key=len)
    it = iter(large)
    return all(c in it for c in small)


def different(first: Words, second: Words) -> bool:
    """Restrict to words without punctuation and no shared words or full spelling."""
    return (
        all(w.isalpha() for w in first + second)
        and not set(first).intersection(second)
        and not preserved(first, second)
    )


class Edit(NamedTuple):
    """One proposed change, with the actual position of its left edge."""

    at: int
    old: Words
    new: Words

    def apply(self, row: Words) -> Words:
        """Replace the chosen occurrence exactly."""
        end = self.at + len(self.old)
        if self.old != row[self.at : end]:
            raise ValueError("Changed source interval")
        return row[: self.at] + self.new + row[end:]


class Choice(NamedTuple):
    """An exchange and the number of frames with these exact neighbors."""

    edit: Edit
    local: int
    frames: int
    co_use: int
    share: float
    capital: bool
    retains: bool
    different: bool


def capitals(rows: Iterable[str]) -> set[str]:
    """Identify Masses normally capitalized following the first word."""
    count: Counter[str] = Counter()
    for line in rows:
        for token in line.split()[1:]:
            count[token.casefold()] += 1 if token[0].isupper() else -1
    return {token for token, n in count.items() if n > 0}


class Inventory:
    """Separate the inventories of nonempty and optional intervals."""

    def __init__(self) -> None:
        """Read the evidence from unlinked training text."""
        with TRAIN.open(encoding="utf-8") as f:
            upper = capitals(f)
        self.local: dict[Slot, list[Choice]] = defaultdict(list)
        self.global_rules: dict[str, dict[Words, Choice]] = defaultdict(dict)
        table = {(p.x, p.y): p for p in read()}
        for p in table.values():
            for e in (p, p.flip()):
                option = choice(e, upper, 0)
                for rule in global_options(option):
                    order = (
                        raw
                        if rule in {"bare", "free_count", "free_other_count"}
                        else fraction
                    )
                    old = self.global_rules[rule].get(e.x)
                    if not old or order(option) > order(old):
                        self.global_rules[rule][e.x] = option
        for (left, x, y, right), count in anchors():
            pair = table[(x, y)]
            self.local[(left, x, right)].append(choice(pair, upper, count))
            self.local[(left, y, right)].append(choice(pair.flip(), upper, count))
        self.changes: dict[Slot, list[Choice]] = defaultdict(list)
        optional = evidence()
        totals: Counter[Words] = Counter()
        for (_, part, _), count in optional.items():
            totals[part] += count
        self.main = totals.most_common(1)[0][0]
        for (left, part, right), count in optional.items():
            if totals[part] >= 3:
                for before, after in ((part, ()), ((), part)):
                    self.changes[(left, before, right)].append(
                        Choice(
                            Edit(0, before, after),
                            count,
                            totals[part],
                            0,
                            0,
                            capital=False,
                            retains=False,
                            different=False,
                        )
                    )

    def compact(self) -> None:
        """Keep only possible winners within each slot, preserving tie order."""
        for key, items in self.local.items():
            if len(items) > 3:
                best = set(rank(items).values())
                self.local[key] = [c for c in items if c in best]
        for key, items in self.changes.items():
            if len(items) > 3:
                best = set(rank_optional(items, self.main).values())
                self.changes[key] = [c for c in items if c in best]

    def candidates(self, row: Words) -> Iterator[tuple[str, Choice]]:
        """Place a learned exchange wherever the given row permits it."""
        for i, slot in slots(row, empty=True):
            for rule, offered in self.global_rules.items():
                option = offered.get(slot[1])
                if option:
                    yield rule, here(option, i)
            for item in self.local.get(slot, ()):
                yield "exchange", here(item, i)
            for item in self.changes.get(slot, ()):
                yield "optional", here(item, i)

    def proposals(self, row: Words) -> dict[str, Choice]:
        """Return one proposal per rule without checking for any target text."""
        places: dict[str, list[Choice]] = defaultdict(list)
        for kind, option in self.candidates(row):
            places[kind].append(option)
        picked: dict[str, Choice] = {}
        for group, choices in places.items():
            if group in self.global_rules:
                order = (
                    raw
                    if group in {"bare", "free_count", "free_other_count"}
                    else fraction
                )
                picked[group] = max(choices, key=order)
            elif group == "exchange":
                picked.update(rank(choices))
            else:
                picked.update(rank_optional(choices, self.main))
        return picked


def global_options(option: Choice) -> Iterator[str]:
    """Allow observed changes at new endpoints in the target."""
    yield "bare"
    yield "free_coverage"
    if option.retains or not option.capital:
        yield "free"
        yield "free_count"
    if option.different and not option.capital:
        yield "free_other"
        yield "free_other_count"


def here(item: Choice, position: int) -> Choice:
    """Attach a location to an exchange between two observed neighbors."""
    return item._replace(edit=item.edit._replace(at=position))


def choice(p: Exchange, upper: set[str], count: int) -> Choice:
    """Compare shared whole-row positions to appearances and co-use."""
    return Choice(
        Edit(0, p.x, p.y),
        count,
        p.frames,
        p.together,
        p.frames / (p.first + p.second - p.frames),
        any(w in upper for w in p.x + p.y),
        preserved(p.x, p.y),
        different(p.x, p.y),
    )


def raw(c: Choice) -> tuple[int, int]:
    """Prefer the pair with more shared frames anywhere."""
    return c.frames, c.local


def local(c: Choice) -> tuple[int, int]:
    """Prefer the pair in the current position."""
    return c.local, c.frames


def fraction(c: Choice) -> tuple[float, int, int]:
    """Prefer high mutual coverage."""
    return c.share, c.frames, c.local


def apart(c: Choice) -> tuple[float, int, int]:
    """Require more exchanges to overcome evidence of co-use."""
    return c.frames / (1 + c.co_use), c.frames, c.local


def rank(choices: list[Choice]) -> dict[str, Choice]:
    """Try spelling, contrasts and exposures on the same proposed exchanges."""
    picked = {
        "shared": max(choices, key=raw),
        "position": max(choices, key=local),
        "coverage": max(choices, key=fraction),
        "apart": max(choices, key=apart),
        "letters": max(choices, key=lambda c: (c.retains, *raw(c))),
    }
    safe = [c for c in choices if c.retains or not c.capital]
    if safe:
        picked["case"] = max(safe, key=raw)
        picked["case_apart"] = max(safe, key=apart)
        picked["case_coverage"] = max(safe, key=fraction)
        picked["letter_coverage"] = max(safe, key=lambda c: (c.retains, *fraction(c)))
    different_words = [c for c in choices if c.different and not c.capital]
    if different_words:
        picked["other_raw"] = max(different_words, key=raw)
        picked["other_position"] = max(different_words, key=local)
        picked["other_apart"] = max(different_words, key=apart)
        picked["other_coverage"] = max(different_words, key=fraction)
    return picked


def rank_optional(choices: list[Choice], main: Words) -> dict[str, Choice]:
    """Prefer frequent insertions, then check the actual position."""
    picked = {
        "optional": max(choices, key=local),
        "optional_global": max(choices, key=raw),
        "optional_count": max(choices, key=lambda c: c.frames),
        "optional_first": choices[0],
    }
    frequent = [c for c in choices if main in {c.edit.old, c.edit.new}]
    if frequent:
        picked["main"] = max(frequent, key=local)
    rest = [c for c in choices if main not in {c.edit.old, c.edit.new}]
    if rest:
        picked["rest"] = max(rest, key=local)
        picked["rest_global"] = max(rest, key=raw)
    return picked


def main() -> None:
    """Print the concrete revisions and each rule's evidence."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("text", nargs="+")
    args = parser.parse_args()
    table = Inventory()
    for text in args.text:
        row = tuple(tokenize(text).casefold().split())
        print(text)
        for method, c in table.proposals(row).items():
            print(method, " ".join(c.edit.apply(row)), c)


if __name__ == "__main__":
    main()
