"""Continue a prompt from the signed positions witnessed in earlier writing."""

from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass, replace
from typing import TYPE_CHECKING

from ai.training.completion.index import END, ROOT, Index

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence

# The cap limits the work for a single common origin. Keep a deterministic
# spread across its previous positions, including the first and last.
LIMIT = 1024


@dataclass(frozen=True)
class Evidence:
    """A possible next Mass and the row and position that license it."""

    word: int
    row: int
    pos: int
    aligned: int
    shared: int


@dataclass(frozen=True)
class Step:
    """Record the witnesses that selected a completion, including ties."""

    word: int
    support: tuple[Evidence, ...]
    ties: int | None


def aligned_rows(
    index: Index, prefix: list[int], themes: set[int]
) -> Iterator[Evidence]:
    """Find the nearest known origin and align its observed Collections."""
    gap = next((i for i, x in enumerate(reversed(prefix)) if x > 0), len(prefix))
    if gap == len(prefix):
        return
    visible = prefix[: len(prefix) - gap]
    selected: dict[int, None] = {}
    for width in range(min(len(visible), 3), 0, -1):
        positions = index.witnesses(visible, width)
        if len(positions) > LIMIT:
            selected.update(
                dict.fromkeys(
                    positions[i * (len(positions) - 1) // (LIMIT - 1)]
                    for i in range(LIMIT)
                )
            )
        else:
            selected.update(dict.fromkeys(positions))
        if len(positions) >= 8:
            break
    t = index.text
    left = list(reversed(prefix[-12:]))
    for at in selected:
        pos = at + 1 + gap
        row = index.row(at)
        first, stop = index.starts[row : row + 2]
        if pos >= stop:
            continue
        aligned = sum(
            t[pos - i] == x for i, x in enumerate(left, 1) if pos - i >= first
        )
        shared = len(themes.intersection(t[first:stop])) if themes else 0
        yield Evidence(t[pos], row, pos, aligned, shared)


def choose(rows: Sequence[Evidence], blocked: set[int], method: str) -> Step | None:
    """Keep groups of rows with independent corroboration for the next Mass."""
    options: dict[int, dict[int, Evidence]] = defaultdict(dict)
    for obs in rows:
        if obs.word in blocked:
            continue
        existing = options[obs.word].get(obs.row)
        if not existing or obs.aligned > existing.aligned:
            options[obs.word][obs.row] = obs
    if not options:
        return None

    def quality(obs: Evidence) -> int:
        return obs.aligned + (obs.shared if method in {"paragraph", "close"} else 0)

    def support(word: int) -> tuple[int, int, int]:
        evidence = options[word].values()
        if method == "count":
            return (len(evidence), 0, 0)
        values = sorted(map(quality, evidence), reverse=True)
        if method in {"single", "close"}:
            return (values[0], values.count(values[0]), len(values))
        threshold = values[1] if len(values) > 1 else 0
        return (threshold, sum(x >= threshold for x in values), values[0])

    scores = {word: support(word) for word in options}
    best = max(scores.values())
    winners = [word for word, s in scores.items() if s == best]

    # Earliest source occurrence breaks remaining ties for actual generation.
    def earliest(word: int) -> int:
        return min(o.pos for o in options[word].values())

    chosen = min(winners, key=earliest)
    top = sorted(options[chosen].values(), key=lambda e: (-quality(e), e.pos))
    return Step(chosen, tuple(top[:2]), len(winners))


def trim(index: Index, tail: list[int]) -> list[int]:
    """Strip exterior punctuation before checking for a new Collection."""
    lexical = [
        i for i, x in enumerate(tail) if any(c.isalnum() for c in index.words[x])
    ]
    return tail[lexical[0] : lexical[-1] + 1] if lexical else []


def seen(index: Index, tail: list[int]) -> bool:
    """Count a punctuation-only ending as offering no new words."""
    body = trim(index, tail)
    return not body or index.contains(body)


def _closing(
    index: Index, start: list[int], themes: set[int], limit: int, method: str
) -> list[Step]:
    """Consider closing each provisional continuation with an observed Collection."""
    prefix = start.copy()
    trail: list[Step] = []
    best: list[Step] = []
    score: tuple[int, ...] = ()
    stops = {index.ids[x] for x in (".", "!", "?") if x in index.ids}
    for _ in range(min(1 if method == "row" else 9, limit)):
        rows = list(aligned_rows(index, prefix, themes))
        for obs in rows:
            # A position supplied by the same row cannot independently
            # corroborate itself on the next pass.
            echoes = sum(
                step.support[0].row == obs.row
                and obs.pos - i >= index.starts[obs.row]
                and index.text[obs.pos - i] == step.word
                for i, step in enumerate(reversed(trail), 1)
            )
            for k in range(min(13 if method == "row" else 7, limit - len(trail))):
                word = index.text[obs.pos + k]
                if word == END:
                    break
                if word not in stops:
                    continue
                if not k and not trail:
                    break
                # Count positional agreements, then charge one for each Mass
                # that only the proposed closing Collection supplies.
                rank = (
                    obs.aligned + obs.shared - echoes - (0 if method == "row" else k),
                    obs.aligned - echoes,
                    -len(trail) - k,
                    -obs.pos,
                )
                if rank <= score:
                    break
                tail = prefix[len(start) :] + list(index.text[obs.pos : obs.pos + k])
                if method == "new" and seen(index, tail):
                    break
                score = rank
                best = trail + [
                    Step(x, (replace(obs, word=x, pos=obs.pos + j),), None)
                    for j, x in enumerate(index.text[obs.pos : obs.pos + k + 1])
                ]
                break
        if method == "row":
            break
        step = choose(rows, stops | {END}, "close")
        if not step:
            break
        trail.append(step)
        prefix.append(step.word)
    return best


def complete(index: Index, words: list[str], method: str, limit: int) -> Iterator[Step]:
    """No right context or prescribed length. Stop at a boundary or the cap."""
    if not words:
        return
    prefix = index.encode(words)
    if method == "nearest" and prefix[-1] <= 0:
        return
    if method in {"close", "row", "new"}:
        known = set(prefix) - {END, -1}
        distinct = sorted(known, key=lambda w: (index.frequency(w), w))
        yield from _closing(
            index, prefix, set(distinct[: min(4, len(known) // 2)]), limit, method
        )
        return
    prior = set(prefix[:-3]) - {END, -1}
    rare = sorted(prior, key=lambda w: (index.frequency(w), w))[:5]
    themes = set(rare) if method == "paragraph" else set()
    used: dict[tuple[int, int], set[int]] = defaultdict(set)
    for _ in range(limit):
        pair = (prefix[-2] if len(prefix) > 1 else END, prefix[-1])
        visible = prefix[-3:] if method == "nearest" else prefix
        rows = list(aligned_rows(index, visible, themes))
        step = choose(rows, used[pair], method)
        if not step:
            return
        yield step
        if step.word == END or index.words[step.word] in {".", "?", "!"}:
            return
        used[pair].add(step.word)
        prefix.append(step.word)


def main() -> None:
    """Show an auditable completion of each space-tokenized prompt."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prompts", nargs="+")
    parser.add_argument(
        "--corpus",
        choices=["brown", "books", "wiki", "pg19", "encyclopedia", "structured"],
        default="wiki",
    )
    parser.add_argument(
        "--method",
        choices=[
            "close",
            "row",
            "new",
            "nearest",
            "paragraph",
            "paired",
            "single",
            "count",
        ],
        default="close",
    )
    parser.add_argument("--limit", type=int, default=24)
    parser.add_argument("--explain", action="store_true")
    args = parser.parse_args()
    index = Index(ROOT / args.corpus / "index")
    for prompt in args.prompts:
        steps = list(complete(index, prompt.split(), args.method, args.limit))
        print(
            prompt,
            "→",
            " ".join(index.words[s.word] or "[end]" for s in steps) or "[no evidence]",
        )
        if args.explain:
            for step in steps:
                print(
                    index.words[step.word] or "[end]",
                    f"{step.ties} tied" if step.ties else "part of closing Collection",
                )
                for obs in step.support:
                    offset = obs.pos - index.starts[obs.row]
                    print(
                        "  row",
                        obs.row,
                        "at",
                        offset,
                        "aligned",
                        obs.aligned,
                        "shared",
                        obs.shared,
                    )


if __name__ == "__main__":
    main()
