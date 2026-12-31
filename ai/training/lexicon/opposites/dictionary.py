"""Consult the dictionary only to score frozen position-based forecasts."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from fractions import Fraction
from itertools import combinations, starmap
from typing import TYPE_CHECKING, NamedTuple

from ai.training.bridges.frames import frames
from ai.training.corpus.entries.lookup import connect, relations
from ai.training.lexicon.opposites.blind import independent, key, smaller
from ai.training.lexicon.opposites.exclude import vocabulary
from ai.training.lexicon.opposites.inventory import MAX_SLOT
from ai.training.lexicon.opposites.screen import OUT
from ai.training.lexicon.opposites.write import SIMPLE, evidence

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence
    from pathlib import Path

    from ai.training.lexicon.opposites.exclude import Mass
    from ai.training.lexicon.opposites.inventory import Pair

type Source = tuple[str, int, int]
type Votes = dict[str, tuple[int | Fraction, ...]]
A = "antonyms"
S = "synonyms"
ANY = "all"
HALF = Fraction(1, 2)


def pair(x: str, y: str) -> Pair:
    """Use a canonical spelling order independently of source direction."""
    return (x, y) if x < y else (y, x)


@dataclass
class Link:
    """All supported labels for one unordered pair, preserving senses and directions."""

    direct: set[str] = field(default_factory=set)
    local: set[str] = field(default_factory=set)
    senses: set[Source] = field(default_factory=set)
    complete: set[str] = field(default_factory=set)

    def observe(self, origin: Source, kind: str, *, native: bool) -> None:
        """Keep nonlocal links and entry-level lists apart from the primary evidence."""
        self.complete.add(kind)
        if native:
            self.direct.add(kind)
            if origin[2] >= 0:
                self.local.add(kind)
                self.senses.add(origin)

    def label(self, level: str) -> str:
        """Return no decision for contradictions, including contrary whole-entry labels."""
        if level == "expanded":
            return next(iter(self.complete)) if len(self.complete) == 1 else ""
        if len(self.direct) != 1:
            return ""
        if level == "direct" or self.local:
            return next(iter(self.direct))
        return ""


def reference(words: dict[str, Mass]) -> dict[Pair, Link]:
    """Keep literal lowercase single-word links, dropping exact self-relations."""
    links: dict[Pair, Link] = defaultdict(Link)
    with connect() as db:
        for meaning in (A, S):
            for r in relations(db, kind=meaning):
                if r.head not in words or r.target not in words or r.head == r.target:
                    continue
                links[pair(r.head, r.target)].observe(
                    (r.head, r.entry, r.sense),
                    meaning,
                    native=r.entry_source == r.source == "",
                )
    return links


def residues(names: set[str]) -> set[str]:
    """Find possible reuses of any individual member of a discovery pair."""
    with (OUT / "signs").open() as f:
        numbers = {int(i) for i in next(f).split()[2:]}
    with (OUT / "words").open() as f:
        code = {int(row.split()[1]): row.split()[0] for row in f}
    result = set()
    with (OUT / "pairs").open() as f:
        for i, row in enumerate(f, 1):
            if i in numbers:
                result.update(code[int(w)] for w in row.split())
    return result & names


def shared(allowed: set[Pair]) -> dict[Pair, set[int]]:
    """Test whether both choices are witnessed in a single common utterance."""
    places: dict[Pair, set[int]] = defaultdict(set)
    for i, t in enumerate(frames()):
        if 3 <= len(t.words) <= MAX_SLOT:
            for p in combinations(t.words, 2):
                if p in allowed:
                    places[p].add(i)
    return places


class Question(NamedTuple):
    """An origin, its explicitly opposed alternative and its listed synonym."""

    x: str
    a: str
    s: str

    def edges(self) -> tuple[Pair, Pair]:
        """Return oriented alternatives in a fixed semantic order."""
        return pair(self.x, self.a), pair(self.x, self.s)


@dataclass
class Dataset:
    """Restrict lexical evidence to pairs that received a forecast."""

    words: dict[str, Mass]
    refs: dict[Pair, Link]
    data: dict[Pair, dict[str, int]]
    common: dict[Pair, set[int]]
    seed: set[str]

    def questions(self, level: str) -> Iterator[Question]:
        """Compare every eligible opposed term against every eligible synonym."""
        a: dict[str, list[str]] = defaultdict(list)
        s: dict[str, list[str]] = defaultdict(list)
        for p in self.data:
            flag = self.refs[p].label(level)
            if flag:
                x, y = p
                named = a if flag == A else s
                named[x].append(y)
                named[y].append(x)
        for x in sorted(a.keys() & s.keys()):
            for y in sorted(a[x]):
                for z in sorted(s[x]):
                    yield Question(x, y, z)

    def panels(self, t: Question) -> Iterator[str]:
        """Expose frequency, availability, spelling, context and ambiguity checks."""
        yield ANY
        a, s = t.edges()
        x, y, z = t
        if all(starmap(independent, combinations(t, 2))):
            yield "no_letters"
        if self.seed.isdisjoint(t):
            yield "no_seed"
        if self.common[a] & self.common[s]:
            yield "one_frame"
        aa, ss = self.refs[a].senses, self.refs[s].senses
        if any(i[0] == x for i in aa & ss):
            yield "one_sense"
        if len({u[0] for u in aa}) == len({u[0] for u in ss}) == 2:
            yield "reciprocal"
        v, w = self.data[a], self.data[s]
        if min(v["joint_books"], w["joint_books"]):
            yield "both"
        elif not max(v["joint_books"], w["joint_books"]):
            yield "neither"
        if min(v["inside_books"], w["inside_books"]):
            yield "inside"
        if min(v["all_books"], w["all_books"]):
            yield "near"
        if smaller(self.words[y].book_tokens, self.words[z].book_tokens, 2) and smaller(
            v["all_books"], w["all_books"], 2
        ):
            yield "balanced"
            if smaller(v["inside_books"], w["inside_books"], 2):
                yield "balanced_gap"
                if smaller(v["slots"], w["slots"], 2):
                    yield "balanced_slot"


def load(links: dict[Pair, Link], words: dict[str, Mass]) -> Dataset:
    """Intersect existing judgments with the active exchange population."""
    cells = {(x, y): d for x, y, d in evidence() if (x, y) in links}
    return Dataset(words, links, cells, shared(set(cells)), residues(set(words)))


def parity(odd: int, even: int) -> Fraction:
    """Count different third-word routes, leaving a missing comparison undecided."""
    return Fraction(odd, odd + even) if odd + even else HALF


def ranks(m: Mass, d: dict[str, int]) -> Votes:
    """Never supply any dictionary information to these orders."""
    marked, near = d["joint_books"], d["all_books"]
    scores = {
        "joint": marked,
        "ordinary": near,
        "gap": d["inside_books"],
        "earlier": d["left_books"],
        "split": min(d["inside_books"], d["left_books"]),
        "after": d["after_books"],
        "punct": d["punct_books"],
        "tight": d["tight_books"],
        "dense": d["dense_books"],
        "first": d["first_books"],
        "second": d["second_books"],
        "prefix": d["prefix_books"],
        "suffix": d["suffix_books"],
        "distinct": d["distinct"],
        "reversal": d["reversed"],
        "repeated": d["repeated"],
        "far": d["distance_books"],
        "two": d["alphabetic_books"],
        "joint_n": d["joint"],
        "narrow": -d["narrow"],
        "slots": -d["slots"],
        "popular": m.book_tokens,
        "mixed": d["mixed"],
        "shared": -d["same"],
        "one": d["one"],
        "middle": d["other"],
        "strict": d["two"],
        "mixed_gap": d["mixed_inside"],
        "mixed_left": d["mixed_left"],
    }
    result: Votes = {k: (v,) for k, v in scores.items()}
    result.update(
        {
            "relative": (Fraction(marked, near or 1),),
            "relative_gap": (Fraction(d["inside_books"], near or 1),),
            "parity": (parity(d["mixed"], d["same"]),),
            "parity_gap": (parity(d["mixed_inside"], d["same_inside"]),),
            "retry": (marked if marked >= 2 else 0, d["mixed"]),
            "then": (marked, d["mixed"]),
            "then_gap": (marked, d["inside_books"]),
        }
    )
    return result


def outcome(q: Question, study: Dataset) -> dict[str, int]:
    """Give two units to a win and one to a tie."""
    a, s = q.edges()
    left = ranks(study.words[q.a], study.data[a])
    right = ranks(study.words[q.s], study.data[s])
    return {k: 1 + (v > right[k]) - (v < right[k]) for k, v in left.items()}


def disjoint(data: Sequence[Question]) -> set[Question]:
    """Choose disjoint spellings without inspecting evidence or candidate order."""
    used: set[str] = set()
    result = set()
    for t in sorted(data, key=lambda q: key("disjoint", q.x, *sorted((q.a, q.s)))):
        if used.isdisjoint(t):
            used.update(t)
            result.add(t)
    return result


@dataclass
class Series:
    """Group the dependent choices around the shared origin."""

    per_word: dict[str, Counter[str]] = field(
        default_factory=lambda: defaultdict(Counter)
    )
    total: Counter[str] = field(default_factory=Counter)
    wins: Counter[str] = field(default_factory=Counter)
    ties: Counter[str] = field(default_factory=Counter)
    gain: Counter[str] = field(default_factory=Counter)
    loss: Counter[str] = field(default_factory=Counter)

    def add(self, x: str, scores: dict[str, int]) -> None:
        """Compare joint decisions with every control on the same item."""
        self.per_word[x].update(scores)
        self.total[x] += 1
        for k, score in scores.items():
            self.wins[k] += score == 2
            self.ties[k] += score == 1
            self.gain[k] += scores["joint"] > score
            self.loss[k] += scores["joint"] < score

    def rows(self, name: str) -> Iterator[str]:
        """Weight all origins equally and give the raw per-comparison counts."""
        for k in self.wins:
            macro = sum(
                Fraction(by[k], self.total[x] * 2) for x, by in self.per_word.items()
            ) / len(self.total)
            plus = sum(by["joint"] > by[k] for by in self.per_word.values())
            minus = sum(by["joint"] < by[k] for by in self.per_word.values())
            fields = (
                name,
                k,
                len(self.total),
                self.total.total(),
                self.wins[k],
                self.ties[k],
                f"{100 * float(macro):.4f}",
                self.gain[k],
                self.loss[k],
                plus,
                minus,
            )
            yield " ".join(map(str, fields))


def pairwise(study: Dataset, destination: Path) -> None:
    """Keep local senses primary and two progressively broader readings separate."""
    output: dict[str, Series] = defaultdict(Series)
    for level in ("local", "direct", "expanded"):
        questions = list(study.questions(level))
        subset = disjoint(questions)
        for q in questions:
            score = outcome(q, study)
            if level == "local":
                for name in study.panels(q):
                    output[name].add(q.x, score)
                if q in subset:
                    output["disjoint"].add(q.x, score)
            else:
                output[level].add(q.x, score)
    with destination.open("w", encoding="utf-8") as f:
        print(
            "panel method heads comparisons wins ties head_percent joint_wins joint_losses heads_plus heads_minus",
            file=f,
        )
        for panel, data in output.items():
            for line in data.rows(panel):
                print(line, file=f)


def open_questions(study: Dataset, destination: Path) -> None:
    """Use the frozen choice among all slotmates, giving no alternatives to the writer."""
    ids = {m.code: x for x, m in study.words.items()}
    both = {t.x for t in study.questions("local")}
    opposed = {w for p in study.data if study.refs[p].label("local") == A for w in p}
    book: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    with (OUT / "forecast").open() as f:
        names = next(f).split()
        for line in f:
            row = dict(zip(names, map(int, line.split()), strict=True))
            if row["channel"] != 2:
                break
            x = ids[row["x"]]
            for origin, include in (
                (ANY, True),
                ("opposed", x in opposed),
                ("both", x in both),
                ("strong", row["joint_support"] >= 2),
            ):
                if include:
                    for method in SIMPLE:
                        p = pair(x, ids[row[method]])
                        result = study.refs[p].label("local") if p in study.data else ""
                        book[(origin, method)][result] += 1
    with destination.open("w", encoding="utf-8") as f:
        print("panel method origins opposite synonym unknown", file=f)
        for (origin, k), counts in book.items():
            print(origin, k, counts.total(), counts[A], counts[S], counts[""], file=f)


def report(study: Dataset, label: str) -> None:
    """Record the availability and ambiguity of the lexical source."""
    for level in ("local", "direct", "expanded"):
        counts = Counter(study.refs[p].label(level) for p in study.data)
        print(label, level, counts[A], counts[S])
    print("direct ambiguity", sum(len(study.refs[p].direct) > 1 for p in study.data))
    pairwise(study, OUT / f"{label}.txt")
    open_questions(study, OUT / f"{label}.open")


if __name__ == "__main__":
    vocab = vocabulary()
    report(load(reference(vocab), vocab), "lexical")
