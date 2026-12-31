"""Sample page-level disagreements, hide the writers, then compare blind labels."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.spell import displacement, panels
from ai.training.revisions.spell.initials import Alphabet
from ai.training.revisions.spell.produce import SPLITS, files

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.revisions.spell.panels import Cut
    from ai.training.revisions.spell.produce import Files
    from ai.training.revisions.spell.seams import Replies
    from ai.training.revisions.spell.spelling import Words

LIMIT = 20
LABELS = ("=", "T", "C", "S", "L", "F", "U")


def digest(*parts: str | int) -> str:
    """Use a published order to sample pages and positions, separately."""
    code = "/".join(["spelling", "blind", "1", *(str(w) for w in parts)])
    return sha256(code.encode()).hexdigest()


class Contrast(NamedTuple):
    """One announced comparison between two actual answers."""

    key: str
    q: Cut
    answers: Replies
    trial: str
    base: str


class Ticket(NamedTuple):
    """Store only the references and already issued answers during selection."""

    key: str
    page: int
    row: int
    i: int
    j: int
    predict_at: int
    trial: str
    base: str
    trial_word: str
    base_word: str

    @property
    def card(self) -> str:
        """Reuse a card when two contrasts involve exactly the same words."""
        return digest("card", self.page, self.row, self.i, self.j)[:14]


def first(words: Words) -> str:
    """Represent abstention and End differently."""
    return words[0] if words else "<abstain>"


def contrasts(paths: Files) -> Iterator[Contrast]:
    """Separate different opportunities before deciding whether to sample a page."""
    alphabet = Alphabet(paths.catalog)
    ledgers = [
        panels.Ledger(paths.dest / (k + ".tsv"))
        for k in ("initial", "boundary", "split", "join", "partial")
    ]
    a, b, c, d, e = ledgers
    for row in panels.rows(paths):
        for q in a.for_row(row):
            yield Contrast(
                "initial", q, panels.initial(q, alphabet), "combined_run", "follow"
            )
        for q in b.for_row(row):
            yield Contrast("repeat", q, panels.boundary(q), "strict", "copy")
        for q in c.for_row(row):
            replies = displacement.answers(q, split=True)
            sym = row.old[q.i][len(q.body[0])]
            yield Contrast(
                "letter" if sym.isalpha() else "symbol", q, replies, "once", "skip"
            )
            yield Contrast("adapt", q, replies, "once", "mark")
        for q in d.for_row(row):
            yield Contrast(
                "join", q, displacement.answers(q, split=False), "apply", "common"
            )
        for q in e.for_row(row):
            replies = panels.partial(q)
            if len(q.body[0]) <= len(row.old[q.i]):
                yield Contrast("partial", q, replies, "applied", "common")
            yield Contrast("reuse", q, replies, "applied", "long")


def choose(paths: Files) -> list[Ticket]:
    """Keep one disagreement per page per comparison. Truncate by page hash."""
    per: dict[str, dict[int, tuple[str, Ticket]]] = defaultdict(dict)
    totals: Counter[str] = Counter()
    for key, q, replies, trial, base in contrasts(paths):
        x, y = first(replies[trial]), first(replies[base])
        if x == y:
            continue
        totals[key] += 1
        page = q.row.page
        rank = digest("cut", key, page, q.row.old_row, q.j)
        stored = per[key].get(page)
        if stored and stored[0] <= rank:
            continue
        j = q.j - int(key in {"letter", "symbol", "adapt"})
        per[key][page] = (
            rank,
            Ticket(key, page, q.row.r, q.i, j, q.j, trial, base, x, y),
        )
    selected: list[Ticket] = []
    with (paths.dest / "population.tsv").open("w", encoding="utf-8") as out:
        print("contrast", "cuts", "pages", "sampled", sep="\t", file=out)
        for key, group in sorted(per.items()):
            keep = sorted(group, key=lambda p, k=key: digest("page", k, p))[:LIMIT]
            print(key, totals[key], len(group), len(keep), sep="\t", file=out)
            selected.extend(group[p][1] for p in keep)
    return selected


def excerpt(sentence: Words, i: int) -> tuple[str, str, str]:
    """Show at most five preceding and six succeeding Masses."""
    return (
        " ".join(sentence[max(0, i - 5) : i]),
        sentence[i] if i < len(sentence) else "∅",
        " ".join(sentence[i + 1 : i + 7]),
    )


def prepare(paths: Files) -> None:
    """Only after sampling, read the corresponding new passages and conceal methods."""
    chosen: dict[int, list[Ticket]] = defaultdict(list)
    for t in choose(paths):
        chosen[t.row].append(t)
    cards: dict[str, tuple[str, ...]] = {}
    with (paths.dest / "assignments.tsv").open("w", encoding="utf-8") as records:
        for row in panels.rows(paths):
            for t in chosen.get(row.r, ()):
                a, b = excerpt(row.old, t.i), excerpt(row.new, t.j)
                if cards.setdefault(t.card, (*a, *b)) != (*a, *b):
                    raise ValueError("Card collision")
                target = row.new[t.predict_at] if t.predict_at < len(row.new) else ""
                print(
                    t.card,
                    *t,
                    row.revision,
                    row.old_row,
                    row.new_row,
                    target,
                    sep="\t",
                    file=records,
                )
    with (paths.dest / "cards.tsv").open("w", encoding="utf-8") as out:
        print(
            "card",
            "before_old",
            "focus_old",
            "after_old",
            "before_new",
            "focus_new",
            "after_new",
            sep="\t",
            file=out,
        )
        for card, text in sorted(cards.items()):
            print(card, *text, sep="\t", file=out)


def read(path: Path) -> dict[str, str]:
    """Accept only a single decision per card and the published set of labels."""
    labels = {}
    with path.open(encoding="utf-8") as src:
        for row in src:
            card, label = row.split()
            if card in labels or label not in LABELS:
                raise ValueError((path, card, label))
            labels[card] = label
    return labels


def agreement(paths: Files, ratings: tuple[dict[str, str], dict[str, str]]) -> None:
    """Count how often two independent labels agree over distinct cards."""
    with (paths.dest / "cards.tsv").open(encoding="utf-8") as stream:
        next(stream)
        ids = {row.split("\t", 1)[0] for row in stream}
    for votes in ratings:
        if set(votes) != ids:
            raise ValueError(set(votes) ^ ids)
    with (paths.dest / "agreement.tsv").open("w", encoding="utf-8") as out:
        print("a", "b", "cards", sep="\t", file=out)
        histogram = Counter((ratings[0][k], ratings[1][k]) for k in ids)
        for (x, y), n in sorted(histogram.items()):
            print(x, y, n, sep="\t", file=out)


def summarize(paths: Files, a: Path, b: Path) -> None:
    """Count disagreements explicitly. Do not resolve them using the outcomes."""
    ratings = read(a), read(b)
    agreement(paths, ratings)
    results: dict[tuple[str, str], list[int]] = defaultdict(lambda: [0, 0, 0])
    with (paths.dest / "assignments.tsv").open(encoding="utf-8") as records:
        for row in records:
            card, key, *_, trial, base, _rev, _old, _new, target = row.rstrip(
                "\n"
            ).split("\t")
            u, v = ratings[0][card], ratings[1][card]
            label = u if u == v else "disagree"
            verdict = 0 if trial == target else 1 if base == target else 2
            results[(key, label)][verdict] += 1
    with (paths.dest / "blind.tsv").open("w", encoding="utf-8") as out:
        print("contrast", "label", "gain", "loss", "neither", sep="\t", file=out)
        for key, counts in sorted(results.items()):
            print(*key, *counts, sep="\t", file=out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=SPLITS)
    parser.add_argument("--labels", nargs=2, type=Path)
    args = parser.parse_args()
    pairs = files(args.split, "pairs")
    if args.labels:
        summarize(pairs, args.labels[0], args.labels[1])
    else:
        prepare(pairs)
