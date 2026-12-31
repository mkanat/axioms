"""Validate complete response ledgers and replay a fixed selection through the public writer."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.live.engine import Reader
from ai.training.prose.live.write import Length, write
from ai.training.prose.prompts.issue import CONTACT, STUDIES, Rules
from ai.training.prose.prompts.prepare import cases
from ai.training.prose.prompts.source import key
from ai.training.prose.prompts.stream import (
    REQUESTS,
    TRACKS,
    WORK,
    Answer,
    Opening,
    Response,
    answers,
    digest,
    openings,
)

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

DIRECT = WORK / "issued"
REVERSE = WORK / "reverse"
type Replies = dict[str, Response]
type Book = dict[str, Replies]


class Bundle(NamedTuple):
    """The run and the spelling inventory are sealed alongside the answers."""

    directory: Path
    rules: Rules
    reverse: bool

    def rows(self) -> Iterator[tuple[Opening, Answer]]:
        """Check ID, order, coverage and the absence of hidden steps through End."""
        table = list(openings())
        if self.reverse:
            table.reverse()
        ledger = answers(self.directory / "answers.tsv")
        for item in table:
            k = item.code()
            methods = STUDIES[item.track]
            limit = TRACKS[item.track]
            for method in methods[::-1] if self.reverse else methods:
                a = next(ledger, None)
                if a is None or a.code != k or a.method != method:
                    raise ValueError((k, method, "ledger order"))
                response = a.response
                n = len(response.words)
                if n > limit or (response.stop == "limit") != (n == limit):
                    raise ValueError((k, method, "limit"))
                if method in CONTACT:
                    if len(a.via) != 1 or a.address != (0,):
                        raise ValueError((k, method, "contact"))
                else:
                    steps = len(a.via)
                    stride = self.rules.use(method)[1]
                    if not steps <= n + 1 or n > steps * stride:
                        raise ValueError((k, method, "steps"))
                yield item, a
        if next(ledger, None) is not None:
            raise ValueError("Unexpected responses after final request")

    def book(self, *tracks: str) -> Book:
        """Retain responses only for the desired tests."""
        if set(tracks) - TRACKS.keys():
            raise ValueError(tracks)
        result: Book = {}
        for q, a in self.rows():
            if not tracks or q.track in tracks:
                result.setdefault(a.code, {})[a.method] = a.response
        return result


def bundle(directory: Path = DIRECT) -> Bundle:
    """Gate every outcome analysis on an intact ledger."""
    record = json.loads((directory / "seal.json").read_text(encoding="utf-8"))
    expected = {"requests": digest(REQUESTS)}
    for file in ("answers.tsv", "spellings.tsv"):
        expected[file] = digest(directory / file)
    if any(record[k] != v for k, v in expected.items()):
        raise ValueError("A sealed file changed")
    return Bundle(directory, Rules(**record["rules"]), record["reverse"])


def input_audit() -> Counter[str]:
    """Ensure every released prompt comes solely from the promised material."""
    registered = {q.text.code(): q.text for q in cases()}
    if sorted(registered.values(), key=Opening.code) != list(openings()):
        raise ValueError("Different prompt material")
    return Counter(q.track for q in registered.values())


def contact(q: Opening, method: str) -> Answer:
    """Enumerate every matching suffix and compare the longest agreement."""
    cap = TRACKS[q.track]
    p = q.prompt.split()
    for size in range(len(p), 0, -1):
        tail = p[-size:]
        candidates = []
        for j, row in enumerate((*q.earlier, q.prompt)):
            source = row.split()
            kind = "prompt" if j == len(q.earlier) else "earlier"
            last = "abstain" if kind == "prompt" else "End"
            for start in range(size, len(source) + int(kind == "earlier")):
                if source[start - size : start] != tail:
                    continue
                end = start + cap
                reply = Response(
                    tuple(source[start:end]), "limit" if end <= len(source) else last
                )
                candidates.append(Answer(q.code(), method, reply, (kind,), (0,)))
        if candidates:
            return candidates[0 if method == "copy_first" else -1]
    return Answer(q.code(), method, Response((), "abstain"), ("abstain",), (0,))


def standard(reader: Reader, rules: Rules, q: Opening, method: str) -> Answer:
    """Use the standard public entry point without our shared-prefix cache."""
    name, stride = rules.use(method)
    encode = reader.names.encode
    d = write(
        reader,
        encode(q.prompt),
        name,
        earlier=tuple(encode(s) for s in q.earlier),
        length=Length(TRACKS[q.track], stride),
    )
    reply = Response(tuple(reader.names.spelling(w) for w in d.words), d.stop)
    via = tuple(x.decision.via for x in d.steps)
    origins = tuple(x.decision.origin for x in d.steps)
    return Answer(q.code(), method, reply, via, origins)


def replay(archive: Bundle) -> Counter[str]:
    """Preassign all new spellings in reverse lexical order, then write again."""
    count = Counter[str]()
    letters = (
        (archive.directory / "spellings.tsv").read_text(encoding="utf-8").splitlines()
    )
    with Reader() as reader:
        for s in reversed(letters):
            if reader.names.number(s) < reader.names.known:
                raise ValueError("Previously unseen spelling found")
        for q, a in archive.rows():
            if a.method in CONTACT:
                check = contact(q, a.method)
            elif (
                q.track in {"free", "pairs", "more", "control"}
                or int(key("replay", a.code), 16) % 97 == 0
            ):
                check = standard(reader, archive.rules, q, a.method)
            else:
                continue
            count[q.track] += 1
            if a != check:
                raise ValueError((a.code, a.method, "replay differs"))
        if sorted(reader.names.new) != letters:
            raise ValueError("Unexpected spelling")
    return count


def compare_forward_reverse() -> Counter[str]:
    """Use the reversed stream order to compare even the sources of each answer."""
    direct, reverse = bundle(), bundle(REVERSE)
    if direct.rules != reverse.rules or direct.reverse or not reverse.reverse:
        raise ValueError("Incorrect ledgers")
    if digest(DIRECT / "spellings.tsv") != digest(REVERSE / "spellings.tsv"):
        raise ValueError("Different inventories")
    first = list((DIRECT / "answers.tsv").read_bytes().splitlines())
    count = Counter[str]()
    for (q, a), row in zip(reverse.rows(), reversed(first), strict=True):
        if "\t".join(a.fields()).encode() != row:
            raise ValueError((a.code, a.method, "order dependent"))
        count[q.track] += 1
    return count


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", action="store_true")
    parser.add_argument("--reverse", action="store_true")
    args = parser.parse_args()
    print("requests", input_audit())
    run = bundle()
    print("answers", Counter(row.track for row, _ in run.rows()))
    if args.replay:
        print("replayed", replay(run))
    if args.reverse:
        print("order check", compare_forward_reverse())
