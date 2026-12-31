"""Complete a question with one whole answer from repeated English positions."""

from __future__ import annotations

import argparse
from collections import Counter
from math import sqrt
from typing import TYPE_CHECKING, NamedTuple

from ai.training.answers.discover import (
    CORPUS,
    X,
    Y,
    discover,
    fold,
    observations,
    recognize,
)
from ai.training.answers.links import Links, shorten
from ai.training.answers.roles import (
    CONTROLS,
    occurrences,
    omit_dialogues,
    table,
)
from ai.training.completion.index import ROOT, Index

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.training.answers.discover import Exchange, Frame, Words
    from ai.training.answers.links import Witnesses
    from ai.training.answers.roles import Table


def farther(
    index: Index, frame: Frame, choices: Table, skip: set[int]
) -> Counter[Words]:
    """Count witnesses with one more fixed word before the observed Y."""
    i = frame.answer.index(Y)
    answer = fold(frame.answer)
    counts: Counter[Words] = Counter()
    if i >= 2 and i + 1 < len(answer) and X not in answer[i - 2 : i + 2]:
        for word in choices.options:
            sequence = (*answer[i - 2 : i], *word, answer[i + 1])
            for p in occurrences(index, tuple(index.encode(sequence))):
                if p not in skip:
                    counts[word] += 1
    return counts


class Choice(NamedTuple):
    """Keep one output and the evidence behind it."""

    word: Words
    score: float
    ties: int


class Rank:
    """Allow abstentions. Choose the commoner filling in ties, then later spelling."""

    def __init__(self, options: Table, longer: Counter[Words], *, capital: bool):
        """Set up constant priorities only once for a family of questions."""
        self.items = options.options
        self.longer = longer
        self.capital = capital
        fixed: dict[str, Choice] = {}
        for key, offer in self.items.items():
            self.take(fixed, "slot", key, offer.witnesses)
            if len(key) == 1:
                self.take(fixed, "common", key, longer[key])
            self.take(fixed, "role", key, offer.normal)
            self.take(fixed, "fixed", key, longer[key] * offer.normal)
        self.fixed = fixed

    def take(
        self, best: dict[str, Choice], rule: str, key: Words, score: float
    ) -> None:
        """Update the strongest observed alternative and retain the tie size."""
        if score <= 0:
            return
        old = best.get(rule)
        if old is None or old.score < score:
            best[rule] = Choice(key, score, 1)
        elif old.score == score:
            a = (self.items[key].witnesses, key)
            b = (self.items[old.word].witnesses, old.word)
            best[rule] = Choice(key if a > b else old.word, score, old.ties + 1)

    def choose(self, seen: Witnesses) -> dict[str, Choice]:
        """Vary just the evidence used to rank the same available Y Collections."""
        best = self.fixed.copy()
        for key, counts in seen.items.items():
            item = self.items[key]
            n = 1 + item.size
            close = counts.together
            r = item.normal
            adjusted = close / sqrt(n)
            self.take(best, "combined", key, adjusted * r)
            self.take(best, "raw", key, close)
            self.take(best, "adjusted", key, adjusted)
            self.take(best, "unscaled", key, close * r)
            self.take(best, "divide", key, close * r / n)
            self.take(best, "reflect", key, adjusted * item.reflected)
            self.take(best, "gap", key, counts.same)
            self.take(best, "reverse", key, counts.flipped)
            self.take(best, "aligned", key, counts.same * r / sqrt(n))
            self.take(best, "long", key, self.longer[key] * r * close / n)
            if self.capital == any(w[0].isupper() for w in item.words):
                self.take(best, "case", key, close)
                self.take(best, "case_adjusted", key, adjusted)
                self.take(best, "case_gap", key, counts.same)
            if len(key) == 1:
                self.take(best, "single", key, adjusted * r)
            for j in range(CONTROLS):
                self.take(best, f"shift{j}", key, adjusted * item.displaced[j])
        return best


class Request(NamedTuple):
    """Keep the complete prompt and echoed Collection separate from the lookup."""

    prompt: str
    echo: Words
    witnesses: Witnesses
    chosen: dict[str, Choice]


class Writer:
    """One changing question-and-answer order."""

    def __init__(
        self,
        dialogue: Index,
        text: Index,
        rows: Sequence[Exchange],
        frame: Frame,
        *,
        wide: bool = False,
    ) -> None:
        """Infer candidate roles and align the examples in a second set of rows."""
        samples = discover(rows)[frame]
        self.frame = frame
        self.options = table(dialogue, rows, frame, samples, wide=wide)
        skip = omit_dialogues(dialogue, rows)
        wider: Counter[Words] = (
            Counter() if wide else farther(dialogue, frame, self.options, skip)
        )
        self.rank = Rank(self.options, wider, capital=samples[0].new[0].isupper())
        self.links = Links(
            text,
            self.options,
            samples,
            skip if text is dialogue else set(),
            punctuation=text is not dialogue,
        )

    def ask(self, prompt: str, echo: Words) -> Request:
        """Select an answer for one opening, with no access to other requests."""
        short = shorten(self.links.index, echo)
        seen = self.links.observe(short)
        answers = self.rank.choose(seen)
        if short == echo:
            literal = answers
        else:
            literal = self.rank.choose(self.links.observe(echo))
        if "combined" in literal:
            answers["entire"] = literal["combined"]
        return Request(prompt, echo, seen, answers)

    def render(self, echo: Words, key: Words) -> str:
        """Restore observed spelling and display the terminal mark without a space."""
        parts = self.frame.reply(echo, self.options.options[key].words)
        return " ".join(parts[:-1]) + parts[-1]

    def explain(self, result: Request, rule: str) -> str:
        """Display the relevant counts for a winning proposal."""
        if rule not in result.chosen:
            return "No positive evidence."
        answer = result.chosen[rule]
        key = answer.word
        offer = self.options.options[key]
        counts = result.witnesses.items.get(key)
        support = counts.together if counts else 0
        return (
            f"{self.render(result.echo, key)}  "
            f"({support} joint rows, overlaps {offer.shared}, "
            f"{offer.size} positions, {answer.ties} tied)"
        )


def main() -> None:
    """Answer complete questions read from the command line."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("questions", nargs="+")
    parser.add_argument("--text", choices=["tatoeba", "structured"], default="tatoeba")
    parser.add_argument("--controls", action="store_true")
    args = parser.parse_args()
    rows = list(observations())
    frames = discover(rows)
    english = Index(CORPUS / "index")
    text = english if args.text == "tatoeba" else Index(ROOT / args.text / "index")
    writers = {}
    for prompt in args.questions:
        try:
            frame, echo = recognize(frames, prompt)
        except ValueError as e:
            print(e)
            continue
        if frame not in writers:
            writers[frame] = Writer(english, text, rows, frame)
        writer = writers[frame]
        request = writer.ask(prompt, echo)
        print(prompt)
        print("Position evidence from", *request.witnesses.origin)
        for rule in sorted(request.chosen) if args.controls else ["combined"]:
            print(rule, writer.explain(request, rule))


if __name__ == "__main__":
    main()
