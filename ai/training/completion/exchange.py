"""Propose a new ending with two overlapping Collections and a displaced origin."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.evaluate import OUT, key, longest
from ai.training.completion.index import ROOT, Index

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

type Words = tuple[int, ...]
type Rank = tuple[int | float, ...]
SAMPLE = 4096
PANEL = Path(__file__).with_name("starts.tsv")
DIR = OUT / "exchange"


class Opening(NamedTuple):
    """Evidence for the first part of a proposed continuation."""

    aligned: int
    width: int
    count: int
    negative_position: int
    words: Words


class Proposal(NamedTuple):
    """Join after a shared interval, or keep a whole observed ending."""

    words: Words
    first: int
    second: int
    overlap: int
    rank: Rank


def sample(items: Sequence[int]) -> Iterator[int]:
    """Spread observations across a column when it exceeds the sample limit."""
    if len(items) <= SAMPLE:
        yield from items
    else:
        for i in range(SAMPLE):
            yield items[i * (len(items) - 1) // (SAMPLE - 1)]


def opening(
    table: Index, prompt: list[int]
) -> tuple[dict[Words, list[Opening]], list[Proposal]]:
    """Align on the end of the prompt and retain continuations up to eight words."""
    positions: dict[int, int] = {}
    for width in range(1, min(len(prompt), 3) + 1):
        for pos in sample(table.witnesses(prompt, width)):
            positions[pos] = width
    counts: Counter[Words] = Counter()
    best: dict[Words, tuple[int, int, int]] = {}
    whole: list[Proposal] = []
    for pos, width in positions.items():
        row = table.row(pos)
        first, stop = table.starts[row : row + 2]
        aligned = sum(
            table.text[pos - j] == x
            for j, x in enumerate(reversed(prompt))
            if pos - j >= first
        )
        for size in range(1, min(10, stop - pos)):
            word = table.words[table.text[pos + size]]
            if not word.isalpha():
                if word == "." and size >= 7:
                    words = tuple(table.text[pos + 1 : pos + size])
                    if len(set(words)) == len(words):
                        whole.append(
                            Proposal(words, pos, -1, 0, (aligned, width, -pos))
                        )
                break
            if 3 <= size <= 6:
                words = tuple(table.text[pos + 1 : pos + size + 1])
                counts[words] += 1
                best[words] = max(best.get(words, (0, 0, 0)), (aligned, width, -pos))
    by_end: dict[Words, list[Opening]] = defaultdict(list)
    for words, (a, w, p) in best.items():
        for k in range(1, len(words) - 1):
            by_end[words[-k:]].append(Opening(a, w, counts[words], p, words))
    for group in by_end.values():
        group.sort(reverse=True)
        del group[6:]
    return by_end, whole


def origins(table: Index, prompt: list[int]) -> list[int]:
    """Select up to four rare alphabetic prompt Masses as additional origins."""
    known = {x for x in prompt if x > 0 and table.words[x].isalpha()}
    return sorted(known, key=lambda x: (table.frequency(x), x))[:4]


def endings(table: Index, pos: int, stop: int) -> Iterator[tuple[Words, int]]:
    """Return alphabetic Collections immediately before the first full stop."""
    for end in range(pos + 1, min(stop, pos + 32)):
        word = table.words[table.text[end]]
        if word not in {".", "!", "?"}:
            continue
        if word == ".":
            for n in range(1, min(end - pos, 7)):
                if not table.words[table.text[end - n]].isalpha():
                    break
                if n >= 3:
                    words = tuple(table.text[end - n : end])
                    yield words, end - pos
        break


def closing(
    table: Index, cues: list[int]
) -> tuple[dict[Words, tuple[int, int]], dict[int, float]]:
    """Find final Collections and their support near a set of possible origins."""
    ends: dict[Words, tuple[int, int]] = {}
    strength: dict[int, float] = defaultdict(float)
    for cue in cues:
        seen: set[int] = set()
        support: Counter[int] = Counter()
        for pos in sample(table.witnesses([cue], 1)):
            row = table.row(pos)
            first, stop = table.starts[row : row + 2]
            if row not in seen:
                support.update(
                    set(table.text[max(first, pos - 24) : min(stop - 1, pos + 25)])
                )
                seen.add(row)
            for words, distance in endings(table, pos, stop):
                ends[words] = min(ends.get(words, (32, 0)), (distance, pos))
        for other, n in support.items():
            if n >= 2 and other not in cues:
                strength[other] += (n - 1) / (
                    len(seen) * (1 + table.frequency(other) / table.frequency(cue))
                )
    return ends, strength


def join(
    table: Index,
    prefix: list[int],
    left: dict[Words, list[Opening]],
    closing_evidence: tuple[dict[Words, tuple[int, int]], dict[int, float]],
    *,
    method: str,
) -> Iterator[Proposal]:
    """Align the two Collections on at least one Mass and retain both outer parts."""
    right, strength = closing_evidence
    blocked = set(origins(table, prefix))
    for w in prefix:
        strength[w] = 0
    for words, (distance, pos) in right.items():
        for k in range(1, len(words) - 1):
            for a, w, count, p, opening_words in left.get(words[:k], []):
                body = opening_words + words[k:]
                if not (
                    6 <= len(body) <= 8
                    and len(set(body)) == len(body)
                    and body[0] != prefix[-1]
                    and blocked.isdisjoint(body)
                ):
                    continue
                link = max(strength[x] for x in words[k:])
                if method == "aligned":
                    rank: Rank = (a + k, min(w, k), w, k, count)
                elif method == "early":
                    rank = (min(w, k, 2), link, count, a, k)
                else:
                    rank = (min(w, k, 2), count, a, k, link)
                yield Proposal(body, -p, pos, k, (*rank, -distance, p, -pos))


def select(table: Index, candidates: Iterator[Proposal]) -> Proposal | None:
    """Forbid a contiguous copy longer than three quarters anywhere in training."""
    for proposal in sorted(candidates, key=lambda x: x.rank, reverse=True):
        if 4 * longest(table, list(proposal.words)) <= 3 * len(proposal.words):
            return proposal
    return None


def complete(table: Index, prompt: str, other: str = "") -> dict[str, Proposal | None]:
    """Construct an ending from the prompt. An optional displaced prompt is a control."""
    ids = table.encode(prompt.split())
    left, whole = opening(table, ids)
    cues = origins(table, ids)
    results = {"row": max(whole, key=lambda x: x.rank, default=None)}
    evidence = closing(table, cues)
    for method in ("aligned", "repeated", "displaced"):
        if method == "displaced" and not other:
            continue
        if method == "displaced":
            evidence = closing(table, origins(table, table.encode(other.split())))
        results[method] = select(table, join(table, ids, left, evidence, method=method))
    return results


def study(table: Index) -> None:
    """Save one display per distinct sentence with a separate key for scoring."""
    DIR.mkdir(parents=True, exist_ok=True)
    rows = [row.split("\t") for row in PANEL.read_text(encoding="utf-8").splitlines()]
    displays: dict[str, str] = {}
    records: list[str] = []
    for i, (style, prompt) in enumerate(rows):
        other = rows[30 * (i // 30) + (i + 11) % 30][1]
        for method, item in complete(table, prompt, other).items():
            tag = "none"
            if item:
                suffix = " ".join(table.words[x] for x in item.words)
                sentence = f"{prompt} {suffix} ."
                tag = key(sentence)
                if displays.setdefault(tag, sentence) != sentence:
                    raise ValueError("ID collision")
                details = (
                    item.first,
                    item.second,
                    item.overlap,
                    len(item.words),
                    longest(table, list(item.words)),
                )
            else:
                details = (-1, -1, 0, 0, 0)
            records.append("\t".join(map(str, (i, style, method, tag, *details))))
        print(i + 1, len(displays), flush=True)
    (DIR / "key.tsv").write_text("\n".join(records) + "\n", encoding="utf-8")
    (DIR / "blind.tsv").write_text(
        "".join(f"{k}\t{v}\n" for k, v in sorted(displays.items())), encoding="utf-8"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prompt")
    args = parser.parse_args()
    index = Index(ROOT / "pg19" / "index")
    if args.prompt:
        for rule, proposal in complete(index, args.prompt).items():
            if proposal:
                print(
                    rule,
                    " ".join(index.words[x] for x in proposal.words) + ".",
                    proposal,
                )
            else:
                print(rule, "[no evidence]")
    else:
        study(index)
