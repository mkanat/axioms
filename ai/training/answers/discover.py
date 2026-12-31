"""Find two changing columns, one repeated from a complete question."""

from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.encyclopedia import tokenize
from ai.training.corpus.prepare import ROOT

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

type Words = tuple[str, ...]
X = "<X>"
Y = "<Y>"
START = "<Start>"
END = "<End>"
OUT = ROOT / "answers"
CORPUS = ROOT / "tatoeba"


def fold(words: Words) -> Words:
    """Fold words only, leaving slot annotations distinct."""
    return tuple(w if w in {X, Y} else w.casefold() for w in words)


class Exchange(NamedTuple):
    """An observed pair of quoted turns, before case folding."""

    question: Words
    answer: Words
    row: int


class Example(NamedTuple):
    """The two words at the three positions that change together."""

    echo: str
    new: str
    row: int


class Frame(NamedTuple):
    """The constant Masses of the question and answer, with three positions marked."""

    question: Words
    answer: Words

    def match(self, prompt: Words) -> Words:
        """Return the entire interval between the two unchanged ends."""
        i = self.question.index(X)
        j = i + 1 + len(prompt) - len(self.question)
        if j <= i or fold((*prompt[:i], X, *prompt[j:])) != fold(self.question):
            return ()
        return prompt[i:j] if all(w[0].isalpha() for w in prompt[i:j]) else ()

    def neighbors(self) -> tuple[str, str]:
        """Find the positions either side of Y, with Start or End when appropriate."""
        i = self.answer.index(Y)
        words = (START, *fold(self.answer), END)
        return words[i], words[i + 2]

    def reply(self, echo: Words, new: Words) -> Words:
        """Preserve the observed answer order and all punctuation."""
        pieces = {X: echo, Y: new}
        return tuple(w for m in self.answer for w in pieces.get(m, (m,)))


type Frames = dict[Frame, list[Example]]


def exchange(text: str, row: int) -> Exchange | None:
    """Recognize the boundary in a pair of fully quoted English turns."""
    line = text.rstrip().replace("“", '"').replace("”", '"')
    if not (line.startswith('" ') and line.endswith(' "') and line.count('"') == 4):
        return None
    left, mark, right = line[2:-2].partition(' ? " " ')
    if not mark or not left or not right:
        return None
    return Exchange((*left.split(), "?"), tuple(right.split()), row)


def observations() -> Iterator[Exchange]:
    """Read English training rows without any owner or translation labels."""
    with (CORPUS / "train.txt").open(encoding="utf-8") as stream:
        for row, line in enumerate(stream):
            if " ? " in line and (found := exchange(line, row)):
                yield found


def positions(item: Exchange) -> Iterator[tuple[Frame, Example]]:
    """Try every single word in the question and two distinct answer words."""
    q, a, row = item
    for i, echo in enumerate(q):
        if not echo[0].isalpha():
            continue
        for j, word in enumerate(a):
            if echo.casefold() != word.casefold():
                continue
            for k, new in enumerate(a):
                if new.casefold() == echo.casefold() or not new[0].isalpha():
                    continue
                answer = list(a)
                answer[j], answer[k] = X, Y
                frame = Frame((*q[:i], X, *q[i + 1 :]), tuple(answer))
                yield frame, Example(echo, new, row)


def discover(rows: Iterable[Exchange]) -> Frames:
    """Keep groups with multiple distinct fillers in both positions."""
    seen: dict[Frame, Frame] = {}
    samples: Frames = defaultdict(list)
    for row in rows:
        for frame, example in positions(row):
            key = Frame(fold(frame.question), fold(frame.answer))
            samples[seen.setdefault(key, frame)].append(example)
    return {
        frame: items
        for frame, items in samples.items()
        if len({e.echo.casefold() for e in items}) > 1
        and len({e.new.casefold() for e in items}) > 1
    }


def recognize(frames: Frames, prompt: str) -> tuple[Frame, Words]:
    """Choose the longest matching question ends. Break ties by training order."""
    tokens = tuple(tokenize(prompt).split())
    for frame in sorted(frames, key=lambda f: -len(f.question)):
        if echo := frame.match(tokens):
            return frame, echo
    raise ValueError(f"No witnessed question order for {prompt!r}")


def main() -> None:
    """Display the changing words and contributor IDs for each observed frame."""
    rows = list(observations())
    frames = discover(rows)
    print(len(rows), "exchanges", len(frames), "orders")
    keep = {e.row for items in frames.values() for e in items}
    with (
        (CORPUS / "train.ids").open(encoding="utf-8") as ids,
        (CORPUS / "train.owners").open(encoding="utf-8") as owners,
    ):
        credit = {
            i: (uid.strip(), owner.strip())
            for i, (uid, owner) in enumerate(zip(ids, owners, strict=True))
            if i in keep
        }
    for frame, items in frames.items():
        print(*frame.question, "→", *frame.answer)
        for item in items:
            print("  ", item.echo, item.new, *credit[item.row])


if __name__ == "__main__":
    main()
