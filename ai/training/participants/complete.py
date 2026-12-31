"""Use the learned change of order to complete real prefixes in other articles."""

from __future__ import annotations

import argparse
import re
from collections import Counter, defaultdict
from hashlib import sha256
from typing import TYPE_CHECKING, NamedTuple

from ai.training.participants.cross import records
from ai.training.participants.extract import NAMES, OUT, ROOT
from ai.training.participants.positions import learn

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.participants.positions import Positions

type Prefix = tuple[bool, bytes, bytes]
type Counts = dict[Prefix, Counter[bytes]]
CORPUS = "structured"
FOLDER = ROOT / CORPUS
QUERIES = OUT / "queries.tsv"
SHORT = re.compile(rb" ([a-z]+)(?!\S)")
MODES = (
    "direct",
    "swap",
    "reverse",
    "interior",
    "role",
    "direct_then_swap",
    "direct_then_interior",
    "direct_then_reverse",
    "direct_then_role",
)


class Query(NamedTuple):
    """The answer is visible only at evaluation, once the prefix is fixed."""

    row: int
    visible: Prefix
    next_word: bytes
    span: bytes


def locations(
    p: Positions, text: bytes, wide: re.Pattern[bytes]
) -> Iterator[tuple[int, Prefix]]:
    """Find endings selected only by words already inside the prefix."""
    for name in NAMES.finditer(text):
        if name.group().count(b" ") >= 4:
            continue
        for expanded, pattern in [(False, SHORT), (True, wide)]:
            end = pattern.match(text, name.end())
            if not end:
                continue
            word = end.group(1)
            if p.group(word) != "other":
                yield end.end(), (expanded, name.group(), word)


def targets(text: bytes, at: int) -> tuple[bytes, bytes]:
    """Observe the next token and any full capitalized run, even if too long."""
    first = text.find(b" ", at + 1)
    word = text[at + 1 : first if first >= 0 else len(text)]
    next_run = NAMES.match(text, at + 1)
    return word, next_run.group() if next_run else b""


def expanded_pattern(p: Positions) -> re.Pattern[bytes]:
    """Capture just the origin inside the learned markers."""
    return re.compile(
        rb" "
        + re.escape(p.order.before)
        + rb" ([a-z]+) "
        + re.escape(p.order.after)
        + rb"(?!\S)"
    )


def prepare(p: Positions) -> None:
    """Cache the evaluation rows, including punctuation, End and lower case targets."""
    wide = expanded_pattern(p)
    with (
        (FOLDER / "train.txt").open("rb") as src,
        QUERIES.with_suffix(".partial").open("wb") as out,
    ):
        for n, line in enumerate(src):
            text = line.removesuffix(b"\n")
            for at, (expanded, x, m) in locations(p, text, wide):
                first, span = targets(text, at)
                out.write(
                    b"%d\t%d\t%s\t%s\t%s\t%s\n" % (n, expanded, x, m, first, span)
                )
    QUERIES.with_suffix(".partial").replace(QUERIES)


def tests() -> Iterator[Query]:
    """Read all eligible cuts without examining multiplicity or answer shape."""
    with QUERIES.open("rb") as rows:
        for line in rows:
            n, form, x, m, nxt, answer = line.rstrip(b"\n").split(b"\t")
            yield Query(int(n), (form == b"1", x, m), nxt, answer)


def halves() -> bytes:
    """Keep the entire source row in a single half."""
    with (FOLDER / "train.ids").open("rb") as stream:
        return bytes(sha256(page.strip()).digest()[0] % 2 for page in stream)


def inventories(p: Positions, fold: bytes, held: int) -> tuple[Counts, Counts]:
    """Count each distinct triple at most once per training article."""
    after: Counts = defaultdict(Counter)
    before: Counts = defaultdict(Counter)
    previous = -1
    seen: set[tuple[bool, bytes, bytes, bytes]] = set()
    for row, expanded, (x, m, y) in records(p, CORPUS):
        if fold[row] == held:
            continue
        if row != previous:
            seen.clear()
            previous = row
        if (expanded, x, m, y) in seen:
            continue
        seen.add((expanded, x, m, y))
        after[(expanded, x, m)][y] += 1
        before[(expanded, y, m)][x] += 1
    return after, before


def choose(
    p: Positions, visible: Prefix, after: Counts, before: Counts
) -> dict[str, list[bytes]]:
    """Predict the whole next Collection with no access to the following text."""
    wide, x, m = visible
    counts: dict[str, dict[bytes, int]] = {
        "direct": after.get((wide, x, m), {}),
        "swap": before.get((wide, x, m), {}),
        "interior": after.get((not wide, x, m), {}),
        "reverse": before.get((not wide, x, m), {}),
    }
    counts["role"] = {w: v for w, v in counts["reverse"].items() if not p.blocked(w)}
    selections: dict[str, list[bytes]] = {}
    for name, options in counts.items():
        best = max(options.values(), default=0)
        selections[name] = sorted(w for w, n in options.items() if n == best)
    for name in ("swap", "interior", "reverse", "role"):
        selections["direct_then_" + name] = selections["direct"] or selections[name]
    return selections


def evaluate(p: Positions) -> None:
    """Count fractional hits and keep reproducible traces including every success."""
    fold = halves()
    counts: dict[tuple[bool, str], dict[str, float]] = defaultdict(
        lambda: defaultdict(float)
    )
    with (OUT / "answers.tsv").open("wb") as out:
        for held in (0, 1):
            after, before = inventories(p, fold, held)
            for q in tests():
                if fold[q.row] != held:
                    continue
                outcomes = choose(p, q.visible, after, before)
                wide, x, m = q.visible
                for method in MODES:
                    answer = outcomes[method]
                    c = counts[(wide, method)]
                    c["n"] += 1
                    c["name"] += bool(q.span)
                    if not answer:
                        continue
                    c["answered"] += 1
                    c["first"] += sum(
                        v.split()[0] == q.next_word for v in answer
                    ) / len(answer)
                    if q.span in answer:
                        c["whole"] += 1 / len(answer)
                        c["unique"] += len(answer) == 1
                        out.write(
                            b"%s\t%d\t%d\t%d\t%s\t%s\t%s\t%d\n"
                            % (
                                method.encode(),
                                held,
                                q.row,
                                wide,
                                x,
                                m,
                                q.span,
                                len(answer),
                            )
                        )
            print("held", held, flush=True)
            del after, before
    for label, c in sorted(counts.items()):
        print(label, dict(c))


def prompt(p: Positions, held: int, prompts: list[str]) -> None:
    """Show a prefix lookup using only the opposite half of the article IDs."""
    after, before = inventories(p, halves(), held)
    wide = expanded_pattern(p)
    for line in prompts:
        text = line.strip().encode()
        print("Input", line)
        suffixes = [v for at, v in locations(p, text, wide) if at == len(text)]
        if not suffixes:
            print("No eligible suffix")
        for v in suffixes:
            result = choose(p, v, after, before)
            for method in ("direct", "swap", "interior", "reverse", "role"):
                top = result[method]
                print(method, len(top), [y.decode() for y in top[:10]])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", action="store_true")
    parser.add_argument("--prompt", nargs="+")
    parser.add_argument("--held", type=int, choices=[0, 1], default=0)
    args = parser.parse_args()
    positions = learn()
    if args.cache:
        prepare(positions)
    if args.prompt:
        prompt(positions, args.held, args.prompt)
    else:
        evaluate(positions)
