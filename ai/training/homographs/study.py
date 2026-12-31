"""Compare a choice of readings with the placement of a missing word."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from itertools import product
from statistics import mean
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import Index
from ai.training.homographs.evidence import (
    RADIUS,
    Contrast,
    Deck,
    borrow,
    compare,
    frame,
    same,
    visible,
)
from ai.training.homographs.panel import CAP, HERE, OUTPUT, ROOT, occurrences

if TYPE_CHECKING:
    from ai.training.homographs.evidence import Card, Frame, Matrix
    from ai.training.homographs.panel import Pair, Use


def judgments(keys: set[str], split: str) -> dict[str, int]:
    """Keep reader agreements on one of the two supplied meanings."""
    rows = (HERE / f"{split}.tsv").read_text(encoding="utf-8").splitlines()
    agreement = Counter[str]()
    result = {}
    for line in rows:
        key, a, b = line.split("\t")
        if (
            key in result
            or a not in {"A", "B", "O", "U"}
            or b not in {"A", "B", "O", "U"}
        ):
            raise ValueError("Invalid or duplicate judgment")
        label = a if a == b else "split"
        agreement[label] += 1
        result[key] = {"A": 1, "B": -1}.get(label, 0)
    if keys != result.keys():
        raise ValueError("Recreated panel differs from judged uses")
    print("Readings", dict(agreement))
    return result


class Choice(NamedTuple):
    """The tied highest counts for an alphabetic position."""

    words: frozenset[int]

    def credit(self, answer: int) -> float:
        """Share credit evenly among tied winners."""
        return 1 / len(self.words) if answer in self.words else 0.0

    def prefer(self, counts: Counter[int]) -> Choice:
        """Keep the current winners with the most supporting observations."""
        best = max((counts[w] for w in self.words), default=0)
        return Choice(frozenset(w for w in self.words if counts[w] == best))


def top(index: Index, counts: Counter[int]) -> Choice:
    """Retain every tied observed word."""
    eligible = {w: n for w, n in counts.items() if index.words[w].isalpha()}
    best = max(eligible.values(), default=0)
    return Choice(frozenset(w for w, n in eligible.items() if n == best))


class Writers:
    """Choose what to write from one part of the evidence or from both."""

    def __init__(self, index: Index, split: Contrast) -> None:
        """Prepare the unconditional and reading-specific answers."""
        self.index = index
        self.split = split
        self.counts = {
            -1: split.b.nexts,
            0: split.a.nexts + split.b.nexts,
            1: split.a.nexts,
        }
        self.tops = {
            1: top(index, split.a.nexts),
            -1: top(index, split.b.nexts),
            0: top(index, self.counts[0]),
        }

    def predict(self, side: int) -> Choice:
        """Use both sets on a tie."""
        return self.tops[compare(side, 0)]

    def cloze(self, left: int, right: int, side: int) -> Choice:
        """Ask for both neighboring positions, then either, then any row."""
        a = self.split.a.nearby(left, right)
        b = self.split.b.nearby(left, right)
        for x, y in zip(a, b, strict=True):
            direct = top(self.index, x if side > 0 else y if side < 0 else x + y)
            if direct.words:
                return direct
        return self.predict(side)


class Evidence:
    """Keep the two known descriptions separate from observations of later uses."""

    def __init__(self, deck: Deck, pair: Pair, *, redact: bool = False) -> None:
        """Build one complete observation table per spelling."""
        self.index = deck.index
        self.a, self.b = (deck.cards[t] for t in pair.titles())
        self.mass = self.a.mass
        self.both_qualified = pair.first != "-" and pair.second != "-"
        self.qualifiers = {
            w.casefold()
            for q in (pair.first, pair.second)
            for w in q.split()
            if w.isalpha()
        }
        self.excluded = self.a.origins | self.b.origins | {self.mass}
        if redact:
            hidden = set(self.index.encode(sorted(self.qualifiers)))
            self.a, self.b = self.a.without(hidden), self.b.without(hidden)
        self.pool, self.local = same(deck, self.a, self.b)
        self.all = top(self.index, self.pool.nexts)
        self.peers_a = deck.peers(self.a, self.b)
        self.peers_b = deck.peers(self.b, self.a)
        self.external = Contrast(
            borrow(self.index, self.peers_a, self.mass),
            borrow(self.index, self.peers_b, self.mass),
        )
        self.own = Writers(self.index, self.local)
        self.others = Writers(self.index, self.external)

    def align(self, context: Frame) -> dict[str, int]:
        """Hide the next word. Compare the remaining observations in both directions."""
        left = visible(context, self.excluded, prefix=True)
        available = visible(context, self.excluded)
        direct = {w for d, w in context if d != 1}
        return {
            "echo": len(direct & self.a.origins) - len(direct & self.b.origins),
            "same": self.local.margin(available),
            "same_bag": self.local.margin(available, "bag"),
            "same_side": self.local.margin(available, "side"),
            "same_opposite": self.local.margin(available, "opposite"),
            "same_reverse": self.local.margin(available, "reverse"),
            "same_left": self.local.margin(left),
            "other": self.external.margin(available),
            "other_bag": self.external.margin(available, "bag"),
            "other_side": self.external.margin(available, "side"),
            "other_opposite": self.external.margin(available, "opposite"),
            "other_reverse": self.external.margin(available, "reverse"),
            "other_left": self.external.margin(left),
        }

    def write(self, context: Frame, scores: dict[str, int]) -> dict[str, Choice]:
        """Read +1 without a supplied list of potential answers."""
        row = dict(context)
        left, right = row.get(-1, 0), row.get(2, 0)
        local, other = scores["same"], scores["other"]
        direct = self.all
        for witnesses in self.pool.nearby(left, right):
            choice = top(self.index, witnesses)
            if choice.words:
                direct = choice
                break
        return {
            "all": self.all,
            "pool": self.own.predict(0),
            "same": self.own.predict(local),
            "swap": self.own.predict(-local),
            "same_left": self.own.predict(scores["same_left"]),
            "joint": direct,
            "break_pool": direct.prefer(self.own.counts[0]),
            "break_same": direct.prefer(self.own.counts[compare(local, 0)]),
            "break_swap": direct.prefer(self.own.counts[compare(0, local)]),
            "joint_pool": self.own.cloze(left, right, 0),
            "joint_same": self.own.cloze(left, right, local),
            "joint_bag": self.own.cloze(left, right, scores["same_bag"]),
            "joint_swap": self.own.cloze(left, right, -local),
            "other_pool": self.others.cloze(left, right, 0),
            "other": self.others.cloze(left, right, other),
            "other_bag": self.others.cloze(left, right, scores["other_bag"]),
            "other_swap": self.others.cloze(left, right, -other),
            "same_to_other": self.others.cloze(left, right, local),
        }


class Report:
    """Count outcomes by Mass, preserving each spelling's contribution."""

    def __init__(self) -> None:
        """Keep the scores and group sizes separate."""
        self.counts: Counter[str] = Counter()
        self.totals: dict[str, dict[str, float]] = defaultdict(
            lambda: defaultdict(float)
        )
        self.ties: Counter[tuple[str, str]] = Counter()

    def add(self, name: str, answers: dict[str, float]) -> None:
        """Add one trial for all comparisons."""
        self.counts[name] += 1
        for k, v in answers.items():
            self.totals[k][name] += v
            self.ties[(k, name)] += 0 < v < 1

    def show(
        self, key: str, *, minimum: int = 0, spellings: set[str] | None = None
    ) -> None:
        """Optionally require and equally weight both readings of each Mass."""
        included = [
            g
            for g in self.counts
            if spellings is None or (g[:-1] if minimum else g) in spellings
        ]
        groups = [
            g
            for g in included
            if not minimum
            or min(self.counts[g[:-1] + "A"], self.counts[g[:-1] + "B"]) >= minimum
        ]
        count = sum(self.counts[g] for g in groups)
        print(
            key,
            len(groups),
            "groups",
            count,
            "items",
            sum(self.counts[g] for g in included),
            "before balancing",
        )
        for method, by_group in self.totals.items():
            if groups:
                macro = mean(by_group[g] / self.counts[g] for g in groups)
                tied = sum(self.ties[(method, g)] for g in groups)
                credit = sum(by_group[g] for g in groups)
                print(
                    f"  {method:15} {macro:6.2%} total {credit:.2f}/{count} partial {tied}"
                )


def peer_names(index: Index, cards: list[Card]) -> str:
    """List the alternate origins retained for a description."""
    return " ".join(index.words[c.mass] for c in cards)


def new_context(index: Index, mass: int, left: int, right: int) -> bool:
    """Require a new combination of the visible -1 and +2 positions."""
    if not left or not right:
        return False
    return not any(
        index.text[p + 1] and index.text[p + 2] == right
        for p in index.witnesses([left, mass], 2)
    )


class Trial:
    """One held-out occurrence. The encoded query omits the answer."""

    def __init__(self, e: Evidence, u: Use, truth: int) -> None:
        """Separate alignment and prediction from all checks of the answer."""
        self.use = u
        self.truth = truth
        self.side = "A" if truth > 0 else "B" if truth < 0 else "-"
        index = e.index
        context = frame(index.encode(u.left), [-1, *index.encode(u.right[1:])])
        self.before = dict(context).get(-1, 0)
        self.scores = e.align(context)
        self.answers = e.write(context, self.scores)
        self.answer = index.ids.get(u.right[0].casefold(), -1) if u.right else 0
        self.alpha = bool(u.right and u.right[0].isalpha())
        self.fresh = not index.contains([e.mass, self.answer])
        self.unseen = bool(self.before) and not index.contains(
            [self.before, e.mass, self.answer]
        )
        self.novel = new_context(index, e.mass, self.before, dict(context).get(2, 0))
        clue = {w.casefold() for w in u.left[-RADIUS:] + u.right[1:RADIUS]}
        self.clean = not e.qualifiers & clue and not (
            {w for d, w in context if d != 1} & e.excluded
        )

    def score(self, e: Evidence, name: str, reports: dict[str, Report]) -> None:
        """Compare balanced links and open choices on each subset."""
        if self.truth:
            results = {
                k: (1 + compare(v, 0) * self.truth) / 2 for k, v in self.scores.items()
            }
            reports["links"].add(name + self.side, results)
            if e.both_qualified:
                reports["two qualified links"].add(name + self.side, results)
            reports["exact links"].add(self.use.original + self.side, results)
            if self.clean:
                reports["clean links"].add(name + self.side, results)
                if self.novel:
                    reports["new clean links"].add(name + self.side, results)
        if not self.alpha:
            return
        credit = {k: v.credit(self.answer) for k, v in self.answers.items()}
        reports["word"].add(name, credit)
        inferred, pooled = credit["joint_same"], credit["joint_pool"]
        reports["change from pooling"].add(
            name,
            {"better": float(inferred > pooled), "worse": float(inferred < pooled)},
        )
        if self.novel:
            reports["new context"].add(name, credit)
        if self.unseen:
            reports["new triple"].add(name, credit)
        if self.fresh:
            credit["coverage"] = float(
                self.answer in e.external.a.nexts or self.answer in e.external.b.nexts
            )
            reports["new pair"].add(name, credit)
            del credit["coverage"]
        if (
            self.clean
            and self.answer not in e.excluded
            and self.use.right[0].casefold() not in e.qualifiers
        ):
            reports["clean word"].add(name, credit)
        if self.truth:
            credit["given"] = e.own.predict(self.truth).credit(self.answer)
            reports["judged word"].add(name, credit)

    def line(self, index: Index, name: str) -> dict[str, int | str]:
        """Show actual predicted words and every held-out alignment decision."""
        u = self.use
        return {
            "name": name,
            "original": u.original,
            "key": u.key,
            "row": u.row,
            "pos": u.pos,
            "truth": self.side,
            "clean": int(self.clean),
            "fresh": int(self.fresh),
            "novel": int(self.novel),
            "unseen": int(self.unseen),
            "alpha": int(self.alpha),
            "left": " ".join(u.left[-RADIUS:]),
            "target": " ".join(u.right[:1]),
            "right": " ".join(u.right[1:RADIUS]),
            **self.scores,
            **{
                f"write_{k}": " ".join(sorted(index.words[x] for x in v.words))
                for k, v in self.answers.items()
            },
        }


def crossing(split: Contrast, a: Trial, b: Trial) -> int:
    """Find which reading has a stronger relative preference for the first word."""
    x, y = a.answer, b.answer
    return (split.a.nexts[x] - split.a.nexts[y]) * split.b.count - (
        split.b.nexts[x] - split.b.nexts[y]
    ) * split.a.count


def direct(pool: Matrix, a: Trial, b: Trial) -> int:
    """Compare the counts of the observed and exchanged three-word sequences."""
    left = pool.by_left.get(a.before, Counter())
    right = pool.by_left.get(b.before, Counter())
    return left[a.answer] + right[b.answer] - left[b.answer] - right[a.answer]


def assignments(
    e: Evidence, name: str, trials: list[Trial], reports: dict[str, Report]
) -> None:
    """Give two words to two occurrences without revealing their order."""
    x = [t for t in trials if t.truth > 0 and t.alpha and t.before]
    y = [t for t in trials if t.truth < 0 and t.alpha and t.before]
    for a, b in product(x, y):
        if a.answer == b.answer or a.before == b.before:
            continue
        same_delta = crossing(e.local, a, b)
        other_delta = crossing(e.external, a, b)
        d = {k: a.scores[k] - b.scores[k] for k in a.scores}
        margins = {
            "direct": direct(e.pool, a, b),
            "same": d["same"] * same_delta,
            "same_bag": d["same_bag"] * same_delta,
            "prefix": d["same_left"] * same_delta,
            "same_given": same_delta,
            "other": d["other"] * other_delta,
            "other_bag": d["other_bag"] * other_delta,
            "other_given": other_delta,
            "same_to_other": d["same"] * other_delta,
        }
        scores = {k: (1 + compare(v, 0)) / 2 for k, v in margins.items()}
        reports["assign"].add(name, scores)
        if not any(
            e.index.contains([before, e.mass, w])
            for before, w in product([a.before, b.before], [a.answer, b.answer])
        ):
            reports["new assign"].add(name, scores)


def run(split: str, *, redact: bool = False) -> None:
    """Score independent article uses with the next word hidden."""
    data = occurrences(split)
    labels = judgments({u.key for uses in data.values() for u in uses[:CAP]}, split)
    index = Index(ROOT / "index")
    deck = Deck(index)
    reports: dict[str, Report] = defaultdict(Report)
    OUTPUT.mkdir(exist_ok=True, parents=True)
    log: list[str] = []
    evidence_rows: list[str] = []
    for pair, uses in data.items():
        e = Evidence(deck, pair, redact=redact)
        trials = [Trial(e, u, labels.get(u.key, 0)) for u in uses]
        print(
            pair.mass,
            e.pool.count,
            e.local.a.count,
            e.local.b.count,
            len(uses),
            sum(t.truth > 0 for t in trials),
            sum(t.truth < 0 for t in trials),
            flush=True,
        )
        evidence_rows.append(
            f"{pair.mass}\t{e.a.row}\t{e.b.row}\t{peer_names(index, e.peers_a)}\t{peer_names(index, e.peers_b)}"
        )
        assignments(e, pair.mass, trials, reports)
        for t in trials:
            t.score(e, pair.mass, reports)
            line = t.line(index, pair.mass)
            if not log:
                log.append("\t".join(line))
            log.append("\t".join(map(str, line.values())))
    suffix = "-redacted" if redact else ""
    (OUTPUT / f"{split}{suffix}.tsv").write_text(
        "\n".join(log) + "\n", encoding="utf-8"
    )
    (OUTPUT / f"peers{suffix}.tsv").write_text(
        "\n".join(evidence_rows) + "\n", encoding="utf-8"
    )
    for name, r in reports.items():
        r.show(name, minimum=int(name.endswith("links")))
    reports["links"].show("three per side", minimum=3)
    # Retrospective check using only the supplied titles after all decisions.
    personal = {p.mass for p in data if {p.first, p.second} & {"given name", "surname"}}
    rest = {p.mass for p in data} - personal
    for label, group in (("personal", personal), ("other titles", rest)):
        reports["clean links"].show(f"{label}, clean", minimum=1, spellings=group)
        reports["word"].show(f"{label}, write", spellings=group)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument(
        "--redact",
        action="store_true",
        help="Remove both title qualifiers' words from the two descriptions",
    )
    args = parser.parse_args()
    run(args.split, redact=args.redact)
