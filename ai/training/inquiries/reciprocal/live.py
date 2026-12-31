"""Run the reciprocal answer comparison on one supplied English paragraph."""

from __future__ import annotations

import argparse
from contextlib import ExitStack
from typing import TYPE_CHECKING, Self

from ai.training.inquiries.data import Prompt, tokenize
from ai.training.inquiries.positions.live import Reader as Answers
from ai.training.inquiries.reciprocal.ask import Questioner
from ai.training.inquiries.reciprocal.axis import Origin
from ai.training.inquiries.reciprocal.compose import complete
from ai.training.inquiries.reciprocal.decision import choose, examine
from ai.training.inquiries.reciprocal.rows import STORE

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path
    from types import TracebackType

    from ai.training.inquiries.data import Example, Words
    from ai.training.inquiries.reciprocal.decision import Trial


class Reader:
    """Keep one independent reader in each direction. Neither receives test metadata."""

    def __init__(
        self, folder: Path = STORE, examples: Iterable[Example] | None = None
    ) -> None:
        """Load two teaching arrangements for the questions and the answer writer."""
        self.stack = ExitStack()
        try:
            self.ask = self.stack.enter_context(Questioner(folder))
            self.answer = self.stack.enter_context(Answers(examples))
        except BaseException:
            self.stack.close()
            raise

    def __enter__(self) -> Self:
        """Share training observations across independent prompts."""
        return self

    def __exit__(
        self,
        typ: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        """Shut down the two readers."""
        self.stack.close()

    def compare(self, prompt: Prompt) -> tuple[Trial, Trial]:
        """Return all counts for the unchanged top two answers."""
        x, y = self.answer.pick(prompt)
        return examine(self.ask, prompt, x), examine(self.ask, prompt, y)

    def predict(self, prompt: Prompt) -> dict[str, Words]:
        """Give a single answer from each comparison, using only the supplied rows."""
        return choose(*self.compare(prompt))


def main() -> None:
    """Give an answer, or ask for a continuation of a question about an answer."""
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("passage")
    p.add_argument(
        "question", help="complete question, or just an opening with --answer"
    )
    p.add_argument("--answer", help="visible answer only for writing a question")
    p.add_argument("--trace", action="store_true")
    args = p.parse_args()
    q = Prompt(tokenize(args.passage), tokenize(args.question))
    with Reader() as r:
        if args.answer is None:
            left, right = r.compare(q)
            for name, out in choose(left, right).items():
                if name in {"original", "reciprocal"} or args.trace:
                    print(name, " ".join(out) if out else "(no answer)", sep="\t")
            if args.trace:
                for v in (left, right):
                    print(" ".join(v.answer), v.counts)
                    print(
                        *(
                            x if b else "_"
                            for x, b in zip(
                                (*q.question, "End"), v.exact["supply"], strict=True
                            )
                        )
                    )
        else:
            a = Origin.around(q.passage, tokenize(args.answer))
            for name, d in complete(r.ask, a, q.question).items():
                question = Prompt(q.passage, q.question + d.words)
                back = r.answer.pick(question)[0] if d.stop == "End" else ()
                print(name, " ".join(d.words), f"[{d.stop}]", " ".join(back), sep="\t")
                if args.trace:
                    for v in r.ask.lookup(a, question.question, sweep=True)[
                        len(q.question) :
                    ]:
                        print(v.longer())


if __name__ == "__main__":
    main()
