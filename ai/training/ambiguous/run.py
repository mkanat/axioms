"""Use a second visible word to choose among continuations of an ambiguous noun."""

from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from typing import TYPE_CHECKING, NamedTuple, override

from ai.training.ambiguous.openings import FOLDER, PANELS, openings
from ai.training.beyond.run import (
    DISTINCTIVE,
    LIMIT,
    MINIMUM,
    Attempt,
    Frame,
    Window,
    Writer,
    sample,
)
from ai.training.beyond.study import record
from ai.training.completion.evaluate import key

if TYPE_CHECKING:
    from collections.abc import Callable, Iterator

    from ai.training.ambiguous.openings import Opening
    from ai.training.beyond.run import Sentence, Words
    from ai.training.beyond.study import Record

RULES = ("noun", "cue", "shared", "together", "displaced", "shift")


class Prompt(NamedTuple):
    """Only the current opening and two explicitly identified words."""

    case: str
    x: str
    cue: str
    text: str


@dataclass
class Focus(Window):
    """Keep candidate sites from the noun, comparing several origins."""

    other: Window
    joint: Counter[int]
    rows: int
    rule: str


def prompts(items: list[Opening]) -> Iterator[tuple[Prompt, str]]:
    """Rotate cue pairs to unrelated nouns, preserving their frequency exactly."""
    pairs = list(zip(items[::2], items[1::2], strict=True))
    for offset in range(1, len(pairs)):
        donors = pairs[offset:] + pairs[:offset]
        if all(
            {u.cue, v.cue}.isdisjoint((a.text + " " + b.text).casefold().split())
            for (a, b), (u, v) in zip(pairs, donors, strict=True)
        ):
            break
    else:
        raise ValueError("No valid displacement")
    for pair, other in zip(pairs, donors, strict=True):
        ordered = other[::-1] if int(key(pair[0].case), 16) % 2 else other
        for item, donor in zip(pair, ordered, strict=True):
            yield Prompt(item.case, item.x, item.cue, item.text), donor.cue


def together(writer: Writer, x: int, z: int) -> tuple[int, Counter[int]]:
    """Count following words on rows where the cue lies within 40 places of x."""
    table = writer.table
    seen: set[int] = set()
    count = 0
    support: Counter[int] = Counter()
    for pos in sample(table.witnesses((x,), 1), LIMIT):
        row = table.row(pos)
        if row in seen:
            continue
        seen.add(row)
        a, b = table.starts[row : row + 2]
        stop = min(b - 1, pos + 41)
        if z in table.text[max(a, pos - 40) : stop]:
            count += 1
            support.update(set(table.text[pos + 1 : stop]))
    return count, support


class Reader(Writer):
    """Compare projected words while keeping the same four-piece constructor."""

    @override
    def related(self, window: Window, v: int) -> float:
        """Prefer a connection to the noun, cue, or both as specified."""
        if not isinstance(window, Focus) or window.rule == "noun":
            return super().related(window, v)
        if not MINIMUM <= self.table.frequency(v) <= DISTINCTIVE:
            return 0.0
        cue = super().related(window.other, v)
        if window.rule == "cue":
            return cue
        if window.rule == "together" and window.joint[v] > 1:
            return 1.0 + (window.joint[v] - 1) / (window.rows + self.table.frequency(v))
        return min(super().related(window, v), cue)

    def first(self, window: Window, words: Words, blocked: set[int]) -> Sentence | None:
        """Require the noun only in A, with neither marked word in B."""
        return self.join(
            window,
            Frame(words, blocked, set(), mobile=True, align_first=False),
            named=True,
            priority="front",
        )

    def continue_one(self, window: Window, words: Words, blocked: set[int]) -> Attempt:
        """Use the same marking and evidence in both sentences."""
        one = self.first(window, words, blocked)
        two = self.last(window, one, blocked) if one else None
        return Attempt(window.x, 0, one, two)

    def last(self, window: Window, one: Sentence, blocked: set[int]) -> Sentence | None:
        """Carry over only the previous piece and the usual exclusions."""
        frame = Frame(
            one.words[one.words.index(self.comma) + 2 :],
            blocked | self.distinctive(one.words),
            {self.book(s) for s in one.sites},
            mobile=True,
        )
        return self.join(window, frame, named=False, priority="front")


def generate(
    writer: Reader, prompt: Prompt, foreign: str, context: Callable[[int], Window]
) -> Iterator[Record]:
    """Use a designated noun and cue, without seeing the labels or alternative."""
    table = writer.table
    words = tuple(table.encode(prompt.text.split()[:-1]))
    x, z = table.encode((prompt.x, prompt.cue))
    if x <= 0 or z <= 0 or words.count(x) != 1 or words.count(z) != 1 or x == z:
        raise ValueError(
            f"Expected known, distinct marked words once each in {prompt.case}"
        )
    main = context(x)
    cue = context(z)
    wrong = context(table.ids[foreign]) if foreign else None
    n, joint = together(writer, x, z)
    blocked = writer.distinctive(words) | {x, z}
    shared = None
    for rule in RULES:
        if rule == "displaced" and not wrong:
            continue
        other = wrong if rule == "displaced" and wrong else cue
        if rule == "shift":
            trial = Attempt(
                x, z, shared, writer.last(cue, shared, blocked) if shared else None
            )
        else:
            focus = Focus(x, main.support, main.left, main.right, other, joint, n, rule)
            trial = writer.continue_one(focus, words, blocked)
            trial.y = other.x
            if rule == "shared":
                shared = trial.first
        if trial.first and (trial.first.words.count(x) != 1 or z in trial.first.words):
            raise ValueError("Unexpected noun or cue use in the first addition")
        if trial.second and not {x, z}.isdisjoint(trial.second.words):
            raise ValueError("Literal noun or cue in the second addition")
        result = record(
            writer, prompt.case, prompt.text, "move" if rule == "shift" else rule, trial
        )
        yield result._replace(method=rule)


def study(writer: Reader, panel: str) -> None:
    """Freeze every row, including failures, without looking at the ratings."""
    items = [p for p in openings() if p.case.startswith(panel + "/")]
    pairs = list(prompts(items))
    context = lru_cache(maxsize=7)(writer.context)
    FOLDER.mkdir(parents=True, exist_ok=True)
    with (FOLDER / (panel + ".tsv.out")).open("w", encoding="utf-8") as out:
        for item, foreign in pairs:
            records = list(generate(writer, item, foreign, context))
            for row in records:
                print(*row, sep="\t", file=out)
            out.flush()
            print(
                item.case,
                sum(bool(r.first) for r in records),
                sum(bool(r.second) for r in records),
                flush=True,
            )


def arguments(description: str | None) -> argparse.Namespace:
    """Use the same marked-opening interface for both experiments."""
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("panel", choices=(*PANELS, "example"))
    parser.add_argument("--prompt", default="The bark of the oak has many uses.")
    parser.add_argument("--noun", default="bark")
    parser.add_argument("--cue", default="oak")
    return parser.parse_args()


def display(records: Iterator[Record]) -> None:
    """Show each attempt followed by the positions that supplied its pieces."""
    for row in records:
        print(
            row.method,
            row.first or "[no first sentence]",
            row.second or "[no second sentence]",
        )
        print(" ", row.sites)


def main() -> None:
    """Run a panel or try a single marked opening."""
    args = arguments(__doc__)
    writer = Reader.open()
    if args.panel != "example":
        study(writer, args.panel)
        return
    item = Prompt("example", args.noun, args.cue, args.prompt.rstrip(". ") + " .")
    display(generate(writer, item, "", writer.context))


if __name__ == "__main__":
    main()
