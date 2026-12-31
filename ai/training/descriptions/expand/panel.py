"""Generate, deduplicate and privately assign readings of invented introductions."""

from __future__ import annotations

import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.expand import (
    cards,
    draft,
    inputs,
    ledger,
    longer,
    run,
    seat,
)

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.descriptions.expand.inputs import Words

READERS = 10
REPEATS = 2
PROMPTS = 152
LIMIT = 36
CONTROLS = inputs.HERE / "controls.tsv"
FOLDER = inputs.WORK / "invented"


def digest(text: str) -> str:
    """Keep all file encodings and assignments reproducible."""
    return hashlib.sha256(text.encode()).hexdigest()


def build(source: str) -> None:
    """Complete both paragraph and statement proposals before making packets."""
    folder = FOLDER
    index = inputs.index()
    data = inputs.invented()
    if len(data) != PROMPTS or len({r.key for r in data}) != PROMPTS:
        raise ValueError("Changed or missing questions")
    inputs.save(index / "words", data, folder)
    run.write(run.build("write", folder), index, folder, "primary")
    words = cards.vocabulary(index, folder)
    tables = seat.train(
        inputs.WORK, words, source, {len(r.opening) for r in data}, mask=False
    )
    seat.issue(tables, words, folder, source)


class Candidate(NamedTuple):
    """One answer to one of a pair of related questions."""

    request: inputs.Request
    rule: str
    text: Words
    source: int
    state: str

    def face(self) -> str:
        """Expose only the name, requested description and proposed sentence."""
        q = self.request
        return "\t".join(
            " ".join(words) for words in (q.opening, q.description, self.text)
        )

    def code(self) -> str:
        """Hide the source, original label, pairing, and writer identity."""
        return digest("read/intro/" + self.face())[:10]


def panelists() -> Iterator[str]:
    """Allocate two separate groups of blind readers."""
    for n in range(READERS * REPEATS):
        yield f"{n + 1:02d}"


def controls() -> Iterator[Candidate]:
    """Mix in separately authored questions with known answer properties."""
    for i, line in enumerate(CONTROLS.read_text(encoding="utf-8").splitlines()):
        expectation, name, short, answer = line.split("\t")
        record = inputs.Request(f"check{i}", tuple(short.split()), tuple(name.split()))
        yield Candidate(
            record, "check_" + expectation, tuple(answer.split()), -1, "end"
        )


def movement(
    words: list[str],
    q: cards.Prompt,
    first: ledger.Entry,
    index: longer.Rebuild,
    closing: int,
) -> tuple[str, Words]:
    """Stop the single donor at a learned closing Mass, its End or position 36."""
    response = first.answer(words, str(q.number), len(q.prefix))
    if first.donor == ledger.MISSING:
        return "pass", ()
    trace = draft.Trace(*first[:13])
    prose = index.material(q.description, trace)[first.cut : first.cut + LIMIT]
    if tuple(words[t] for t in prose[:6]) != response.tokens:
        raise ValueError("First proposal not preserved")
    if closing in prose:
        state = "closed"
        prose = prose[: prose.index(closing) + 1]
    else:
        state = "end" if len(prose) < LIMIT else "limit"
    return state, tuple(words[t] for t in prose)


def proposals(source: str, rule: str) -> Iterator[Candidate]:
    """Record the first donor of each proposed link or extension in a private key."""
    folder = FOLDER / source
    methods = ("common", "suffix", rule)
    index = longer.Rebuild(inputs.index())
    words = cards.vocabulary(inputs.index(), FOLDER)
    last = Counter(row.seat.right for row in seat.read(inputs.WORK / "closed"))
    closing = max(last, key=lambda i: (last[i], -i))
    statements = {m: cards.answers(folder / (m + ".tsv")) for m in methods}
    with (folder / "support.tsv").open(encoding="ascii") as stream:
        rows = zip(
            inputs.invented(),
            cards.requests(FOLDER / "input"),
            ledger.read(FOLDER / "primary.ledger"),
            csv.DictReader(stream, delimiter="\t"),
            strict=True,
        )
        for i, (prompt, query, decision, info) in enumerate(rows):
            name = tuple(words[t] for t in query.prefix)
            d = tuple(words[t] for t in query.description)
            if (query.number, decision.n, prompt.opening, prompt.description) != (
                i,
                i,
                name,
                d,
            ):
                raise ValueError("Unmatched prompts")
            for method, src in statements.items():
                output = next(src)
                if (output.page, output.cut, info["page"]) != (
                    prompt.key,
                    len(name),
                    prompt.key,
                ):
                    raise ValueError("Unaligned statement")
                yield Candidate(
                    prompt,
                    method,
                    name + output.tokens,
                    int(info[method]),
                    output.status,
                )
            for method in ("aligned", "reciprocal"):
                winner = decision.proposals[method]
                state, text = movement(words, query, winner, index, closing)
                yield Candidate(prompt, method, name + text, winner.donor, state)
        if any(next(src, None) for src in statements.values()):
            raise ValueError("Extra proposals")


def distribute(data: Iterable[Candidate]) -> dict[str, dict[str, str]]:
    """Show each distinct display exactly twice, never the same name twice to one reader."""
    faces = {}
    by_title: dict[Words, set[str]] = defaultdict(set)
    for sample in data:
        code = sample.code()
        text = sample.face()
        if faces.setdefault(code, text) != text:
            raise ValueError("Repeated display ID")
        by_title[sample.request.opening].add(code)
    decks: dict[str, dict[str, str]] = {key: {} for key in panelists()}
    for group in range(REPEATS):
        people = list(decks)[group * READERS : (group + 1) * READERS]
        for title in sorted(by_title, key=lambda t: digest(f"order/{group}/{t}")):
            keys = sorted(by_title[title], key=lambda x: digest(f"key/{group}/{x}"))
            order = sorted(
                people, key=lambda n: (len(decks[n]), digest(f"who/{title}/{n}"))
            )
            if len(keys) > len(order):
                raise ValueError("Too many distinct readings for one title")
            for reader, key in zip(order[: len(keys)], keys, strict=True):
                decks[reader][key] = faces[key]
    return {
        n: dict(sorted(deck.items(), key=lambda pair: digest(f"card/{n}/{pair[0]}")))
        for n, deck in decks.items()
    }


def show(deck: dict[str, str]) -> str:
    """Serialize a packet without source keys or control labels."""
    return "".join(f"{key}\t{text}\n" for key, text in deck.items())


def keyfile(data: Iterable[Candidate]) -> str:
    """Keep title IDs, donor addresses and method names separate from packets."""
    return "".join(
        f"{a.code()}\t{a.request.key}\t{a.rule}\t{a.source}\t{a.state}\n" for a in data
    )


def prepare(source: str, rule: str) -> None:
    """Distribute deterministic packets under the ignored work path."""
    build(source)
    items = [*proposals(source, rule), *controls()]
    decks = distribute(items)
    folder = FOLDER / "packets"
    folder.mkdir(exist_ok=True)
    (FOLDER / "responses").mkdir(exist_ok=True)
    (FOLDER / "assignment.tsv").write_text(keyfile(items), encoding="utf-8")
    for n, deck in decks.items():
        (folder / f"{n}.tsv").write_text(show(deck), encoding="utf-8")
    print("packets", len(decks), "readings", sum(map(len, decks.values())))


def main() -> None:
    """Issue the predeclared selection of statement and paragraph rules."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", choices=seat.BASES)
    parser.add_argument("rule", choices=("both", "return"))
    args = parser.parse_args()
    prepare(args.source, args.rule)


if __name__ == "__main__":
    main()
