"""Keep the proposed beginning fixed while varying where a Collection ends."""

from __future__ import annotations

import argparse
import csv
from hashlib import sha256
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT
from ai.training.corpus.encyclopedia import tokenize
from ai.training.definitions.run import WIDTH, Corpus
from ai.training.subjects.run import Text, query, select
from ai.training.subjects.study import PANEL as DEVELOPMENT
from ai.training.subjects.study import response

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

    from ai.training.completion.index import Index

HERE = Path(__file__).parent
OUT = ROOT / "whole_names"
WRITERS = ("paintings", "birthplaces", "orbits", "geography")
SOURCES = ("structured", "encyclopedia")


class Evidence(NamedTuple):
    """Count occurrences of both endpoints and independent witnesses of the span."""

    value: str
    width: int
    whole: int
    backward: int
    starts: int
    ends: int
    capitals: bool
    initial: bool
    heading: bool

    def meets(self, factor: int, *, flip: bool = False, both: bool = False) -> bool:
        """Ask if either endpoint often occupies this position in this Collection."""
        count = self.backward if flip else self.whole
        total = (max if both else min)(self.starts, self.ends)
        return count >= 2 and factor * count >= total


def elsewhere(table: Index, values: list[int], row: int) -> int:
    """Count other rows containing a span of two to four known Masses."""
    width = len(values)
    places = table.witnesses(values, min(3, width))
    witnesses: set[int] = set()
    for pos in places:
        if width == 4 and table.text[pos - 3] != values[0]:
            continue
        witnesses.add(table.row(pos))
    witnesses.discard(row)
    return len(witnesses)


def possible(book: Corpus, lead: list[str], row: int, at: int) -> Iterator[Evidence]:
    """Lengthen the same span one alphanumeric Mass at a time."""
    table = book.table
    for size in range(2, min(WIDTH, len(lead) - at) + 1):
        words = lead[at : at + size]
        if not all(w.isalnum() for w in words):
            return
        phrase = " ".join(words).casefold()
        ids = table.encode(words)
        yield Evidence(
            value=phrase,
            width=size,
            whole=elsewhere(table, ids, row),
            backward=elsewhere(table, ids[::-1], row),
            starts=table.frequency(ids[0]),
            ends=table.frequency(ids[-1]),
            capitals=all(w[0].isupper() for w in words),
            initial=words[-1][0].isupper(),
            heading=phrase in book.pages,
        )


def decisions(obs: Evidence) -> dict[str, bool]:
    """Compare the independent observations to simply taking more words."""
    return {
        "all": True,
        "capital": obs.capitals,
        "final": obs.initial,
        "title": obs.heading,
        "again": obs.whole >= 2,
        "half": obs.meets(2),
        "tenth": obs.meets(10),
        "hundredth": obs.meets(100),
        "both": obs.meets(10, both=True),
        "backward": obs.meets(10, flip=True),
        "capital_end": obs.initial and obs.meets(10),
        "title_end": obs.heading and obs.meets(10),
    }


NAMES = tuple(
    decisions(Evidence("", 0, 0, 0, 0, 0, capitals=False, initial=False, heading=False))
)


def complete(book: Corpus, text: Text, prompt: str) -> dict[str, str]:
    """Expand a winning name in place without moving its first Mass."""
    base = response(book, text, prompt)
    answer = base["primary"]
    extensions = dict.fromkeys(NAMES, answer)
    result = {
        "base": answer,
        "one": answer.split(" ")[0],
        "switch": base["switch"],
        "subject": base["subject"],
        "row": base["row"],
        "at": "-1",
    }
    if base["switch"] == "1":
        focus, candidates = query(book, text, prompt)
        choice = select(candidates)["after"]
        if not focus or choice.title != answer:
            raise ValueError("Changed original proposal")
        lead = text.row(focus.row)
        result["at"] = str(choice.at)
        for obs in possible(book, lead, focus.row, choice.at):
            if obs.width <= choice.size:
                continue
            for method, ok in decisions(obs).items():
                if ok:
                    extensions[method] = obs.value
    return {**result, **extensions}


def prompts(*, dev: bool, blind: bool) -> Iterator[str]:
    """Only the visible prefix enters the procedure."""
    paths = [HERE / "questions.tsv"]
    if dev:
        paths = [DEVELOPMENT / "atlas.tsv"]
    elif blind:
        paths = [OUT / w / "visible.tsv" for w in WRITERS]
    for path in paths:
        for line in path.read_text(encoding="utf-8").splitlines():
            yield line.split("\t")[1]


def write(book: Corpus, text: Text, path: Path, queries: Sequence[str]) -> None:
    """Freeze each method's response to each prompt as well as the chosen place."""
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        for i, question in enumerate(queries):
            result = complete(book, text, question)
            if not i:
                writer.writerow(["prompt", *result])
            writer.writerow([question, *result.values()])
            if (i + 1) % 40 == 0:
                print(path, i + 1, flush=True)
    print(path, sha256(path.read_bytes()).hexdigest(), flush=True)


def show(book: Corpus, text: Text, prompt: str) -> None:
    """Display evidence and all competing completions of one prefix."""
    print(tokenize(prompt))
    choices = complete(book, text, prompt)
    if choices["switch"] == "1":
        row, at = int(choices["row"]), int(choices["at"])
        for obs in possible(book, text.row(row), row, at):
            print(obs)
    print(choices)


def main() -> None:
    """Run a full panel or a few user-supplied prompts."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", choices=SOURCES, default="structured")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dev", action="store_true")
    mode.add_argument("--blind", action="store_true")
    mode.add_argument("--ask", nargs="+")
    args = parser.parse_args()
    corpus = ROOT / args.source
    book = Corpus(corpus)
    text = Text(corpus / "train.txt", book)
    if args.ask:
        for prompt in args.ask:
            show(book, text, prompt)
        return
    OUT.mkdir(exist_ok=True)
    label = "dev" if args.dev else "blind" if args.blind else "test"
    queries = list(prompts(dev=args.dev, blind=args.blind))
    write(book, text, OUT / f"{args.source}-{label}.tsv", queries)


if __name__ == "__main__":
    main()
