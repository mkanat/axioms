"""Write and seal anonymous responses before comparing to the withheld material."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.combined.live import selected
from ai.training.prose.live.engine import Reader
from ai.training.prose.prompts.stream import (
    REQUESTS,
    TRACKS,
    WORK,
    Answer,
    Response,
    digest,
    openings,
)

if TYPE_CHECKING:
    from ai.training.prose.live.engine import Evidence
    from ai.training.prose.live.names import Words
    from ai.training.prose.prompts.stream import Opening

MAIN = (
    "literal",
    "history",
    "combined",
    "word_literal",
    "word_history",
    "word_combined",
)
CONTACT = ("copy_first", "copy_last")
EXTRA = ("one", "confirmed", "whole_each", "column_six")
STUDIES = {
    "free": (*MAIN, *CONTACT, *EXTRA),
    "control": ("history", "combined", "word_history", "word_combined"),
    "sweep": (*MAIN, "one", *CONTACT),
    "roles": (*MAIN, *CONTACT),
    "labels": (*MAIN, *CONTACT),
    "pairs": (*MAIN, *EXTRA),
    "more": (*MAIN, *EXTRA),
}


class Rules(NamedTuple):
    """Names come from the independent article experiments, prior to generation."""

    literal: str
    word_literal: str
    combined: str
    word_combined: str

    def use(self, method: str) -> tuple[str, int]:
        """Preserve separate choices of ballot and new origin."""
        if method == "whole_each":
            return self.combined, 1
        if method == "column_six":
            return self.word_combined, 6
        rule = {
            "literal": self.literal,
            "word_literal": self.word_literal,
            "combined": self.combined,
            "word_combined": self.word_combined,
            "word_history": "history_col",
        }.get(method, method)
        return rule, (1 if method.startswith("word_") else 6)


def copy(item: Opening, method: str) -> Answer:
    """Use a single supplied span from the same last Mass onward.

    Take the widest exact visible agreement. A finished earlier paragraph
    can supply End. The current row cannot supply a target beyond its cut.
    """
    if method not in CONTACT:
        raise ValueError(method)
    prompt = item.prompt.split()
    limit = TRACKS[item.track]
    best = 0
    chosen = Response((), "abstain")
    via = "abstain"
    for r, line in enumerate((*item.earlier, item.prompt)):
        current = r == len(item.earlier)
        row = line.split()
        for i in range(len(row) - int(current)):
            if row[i] != prompt[-1]:
                continue
            d = 1
            while d <= i and d < len(prompt) and row[i - d] == prompt[-d - 1]:
                d += 1
            if d < best or (d == best and method == "copy_first"):
                continue
            best = d
            span = tuple(row[i + 1 : i + 1 + limit])
            end = "abstain" if current else "End"
            chosen = Response(span, "limit" if len(span) == limit else end)
            via = "prompt" if current else "earlier"
    return Answer(item.code(), method, chosen, (via,), (0,))


class Trial:
    """Cache answers to identical requests with a single unchanging history."""

    def __init__(self, reader: Reader, item: Opening) -> None:
        """Encode supplied words, never a list of candidates."""
        self.reader = reader
        self.item = item
        self.prefix = reader.names.encode(item.prompt)
        self.earlier = tuple(reader.names.encode(x) for x in item.earlier)
        self.evidence: dict[Words, Evidence] = {}
        for s, t in zip(
            (*item.earlier, item.prompt), (*self.earlier, self.prefix), strict=True
        ):
            if reader.names.show(t) != s:
                raise ValueError("Opening changed during encoding")

    def inspect(self, words: Words) -> Evidence:
        """Reusing an identical cache within a single request is optional."""
        if words not in self.evidence:
            self.evidence[words] = self.reader.inspect(words)
        return self.evidence[words]

    def write(self, method: str, rules: Rules) -> Answer:
        """Consume only the earlier decisions of the same method and opening."""
        if method in CONTACT:
            return copy(self.item, method)
        rule, stride = rules.use(method)
        budget = TRACKS[self.item.track]
        written: Words = ()
        via: list[str] = []
        source: list[int] = []
        stop = "limit"
        while len(written) < budget:
            item = self.inspect(self.prefix + written)
            decision = self.reader.decide(item, rule, self.earlier)
            via.append(decision.via)
            source.append(decision.origin)
            words = decision.reply[: min(stride, budget - len(written))]
            if not words:
                stop = "abstain"
                break
            if words[-1] == 0:
                written += words[:-1]
                stop = "End"
                break
            if 0 in words:
                raise ValueError("Words followed an End")
            written += words
        result = Response(tuple(self.reader.names.spelling(w) for w in written), stop)
        return Answer(self.item.code(), method, result, tuple(via), tuple(source))


def stream(
    reader: Reader, rules: Rules, source: Path, folder: Path, *, reverse: bool = False
) -> None:
    """Write the full ledger, including every refusal and unsupported word."""
    n = 0
    with (folder / "answers.tsv").open("w", encoding="utf-8") as out:
        table = list(openings(source))
        if reverse:
            table.reverse()
        for i, question in enumerate(table, 1):
            state = Trial(reader, question)
            methods = STUDIES[question.track]
            for k in methods[::-1] if reverse else methods:
                answer = state.write(k, rules)
                print(*answer.fields(), sep="\t", file=out)
                n += 1
            if i % 1000 == 0:
                print(i, "openings,", n, "outputs", flush=True)
    with (folder / "spellings.tsv").open("w", encoding="utf-8") as f:
        for word in sorted(reader.names.new):
            print(word, file=f)
    print(n, "sealed answers")


def issue(rules: Rules, *, reverse: bool = False) -> None:
    """Store a checksum of the anonymous input and both complete outputs."""
    dest = WORK / ("reverse" if reverse else "issued")
    dest.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=dest) as temp:
        stage = Path(temp)
        with Reader() as reader:
            stream(reader, rules, REQUESTS, stage, reverse=reverse)
        record = {
            "requests": digest(REQUESTS),
            "rules": rules._asdict(),
            "reverse": reverse,
        }
        for f in ("answers.tsv", "spellings.tsv"):
            record[f] = digest(stage / f)
            (stage / f).replace(dest / f)
        (stage / "seal.json").write_text(
            json.dumps(record, sort_keys=True, indent=2) + "\n", encoding="utf-8"
        )
        (stage / "seal.json").replace(dest / "seal.json")
    print(record)


def main() -> None:
    """Use the named combined choice and automatically load the two literal choices."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--combined", default="combined")
    parser.add_argument("--word-combined", default="combined_col")
    parser.add_argument("--reverse", action="store_true")
    args = parser.parse_args()
    names = selected()
    issue(
        Rules(names["six"], names["next"], args.combined, args.word_combined),
        reverse=args.reverse,
    )


if __name__ == "__main__":
    main()
