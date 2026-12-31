"""Test recurrence of an observed first-letter change in another word."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.revisions.spell.columns import parse
from ai.training.revisions.spell.echo import Tally
from ai.training.revisions.spell.prefix import HORIZON
from ai.training.revisions.spell.spelling import visible

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.revisions.spell.prefix import Cursor
    from ai.training.revisions.spell.spelling import Words

type Relation = dict[str, str]
type Counts = dict[str, Counter[str]]
type Key = tuple[str, str, str]


def relations(folder: Path) -> dict[str, Counts]:
    """Try one changed character at Start, in the middle and at End separately."""
    counts: dict[str, Counts] = {
        k: defaultdict(Counter) for k in ("start", "middle", "end")
    }
    with (folder / "rules.tsv").open(encoding="utf-8") as f:
        for line in f:
            _, *fields, pages = line.rstrip("\n").split("\t")
            r = parse(fields)
            if r.old == r.new == len(r.gone) == len(r.made) == 1:
                place = "start" if r.start else "end" if r.end else "middle"
                counts[place][r.gone][r.made] = int(pages)
    return counts


def strongest(counts: Counts) -> Relation:
    """Choose a different letter only with a unique leader among the observations."""
    directed: Relation = {}
    for a, choices in counts.items():
        best = choices.most_common(2)
        if best and (len(best) == 1 or best[0][1] > best[1][1]):
            directed[a] = best[0][0]
    return directed


def reciprocal(edges: Relation) -> Relation:
    """Ask for the same choice in reverse."""
    return {a: b for a, b in edges.items() if edges.get(b) == a}


class Location(NamedTuple):
    """Count the same code point at every occurrence and at the two ends."""

    total: int
    first: int
    last: int


def inside(folder: Path) -> None:
    """Observe letter positions in the older paragraphs of the training pairs."""
    relevant = set(reciprocal(strongest(relations(folder)["start"])))
    first: Counter[str] = Counter()
    last: Counter[str] = Counter()
    total: Counter[str] = Counter()
    with (folder / "counts.tsv").open(encoding="utf-8") as f:
        for row in f:
            w, s, _ = row.split("\t")
            if n := int(s):
                first[w[0]] += n
                last[w[-1]] += n
                for c in w:
                    if c in relevant:
                        total[c] += n
    with (folder / "inside.tsv").open("w", encoding="utf-8") as dest:
        for a in sorted(relevant):
            print(a, total[a], first[a], last[a], sep="\t", file=dest)


class Alphabet:
    """A relation between characters discovered through their positions."""

    def __init__(self, folder: Path) -> None:
        """Retain the observed counts behind both shifts and their direction."""
        self.edits = relations(folder)["start"]
        self.forward = strongest(self.edits)
        self.link = reciprocal(self.forward)
        self.positions: dict[str, Location] = {}
        with (folder / "inside.tsv").open(encoding="utf-8") as f:
            for line in f:
                a, *n = line.strip("\n").split("\t")
                self.positions[a] = Location(*map(int, n))
        if set(self.positions) != set(self.link):
            raise ValueError("The first-letter positions and pairs do not match")

    def mark(self, a: str) -> int:
        """Choose the direction where the partner occurs less often at Start."""
        x, y = self.positions[a], self.positions[self.link[a]]
        diff = x.first * y.total - y.first * x.total
        return (diff > 0) - (diff < 0)

    def end(self, a: str) -> bool:
        """Make the same comparison using End."""
        x, y = self.positions[a], self.positions[self.link[a]]
        return x.last * y.total > y.last * x.total

    def rare(self, a: str) -> bool:
        """Compare overall frequency, without position."""
        return self.positions[a].total < self.positions[self.link[a]].total

    def exchange(self, word: str) -> str:
        """Project a known pair onto the beginning of another word."""
        return self.link[word[0]] + word[1:] if word and word[0] in self.link else ""

    def counterpart(self, x: str, y: str) -> bool:
        """Require one change at the initial position, with both directions witnessed."""
        return bool(y) and self.exchange(x) == y

    def keys(self, x: str, z: str) -> tuple[Key, ...]:
        """Try ordered movements of the first letters and of the whole words."""
        a, b = x[0], z[0]
        return (
            ("ordered", a, b),
            ("role", str(self.mark(a)), str(self.mark(b))),
            ("word", "", z),
            ("pair", x, z),
        )


def inner(folder: Path, alphabet: Alphabet) -> dict[Key, list[int]]:
    """Ask the corresponding question between adjacent characters of one word."""
    votes: dict[Key, list[int]] = defaultdict(lambda: [0, 0, 0])
    seen: set[Key] = set()
    prior = ""
    with (folder / "intervals.tsv").open(encoding="utf-8") as f:
        for row in f:
            page, _, _, _, _, x, y, _ = row.rstrip("\n").split("\t")
            if " " in x or " " in y:
                continue
            p = visible(x, y)
            h = len(p)
            if (
                not h
                or h >= len(x)
                or alphabet.link.get(x[h - 1]) != p[-1]
                or x[h] not in alphabet.link
            ):
                continue
            if page != prior:
                prior = page
                seen.clear()
            target = y[h : h + 1]
            choice = 0 if alphabet.link[x[h]] == target else 1 if x[h] == target else 2
            a, b = x[h - 1], x[h]
            roles = str(alphabet.mark(a)), str(alphabet.mark(b))
            for k in [
                ("inner", *roles),
                ("first" if h == 1 else "subsequent", *roles),
                ("glyphs", a, b),
            ]:
                if k not in seen:
                    votes[k][choice] += 1
                    seen.add(k)
    return votes


def learn(folder: Path) -> None:
    """Count the next Mass, even if it changes to a completely different word."""
    inside(folder)
    alphabet = Alphabet(folder)
    votes: dict[Key, list[int]] = defaultdict(lambda: [0, 0, 0])
    seen: set[Key] = set()
    prior = ""
    with (folder / "next.tsv").open(encoding="utf-8") as src:
        for line in src:
            page, _, _, _, x, y, z, t = line.rstrip("\n").split("\t")
            if not alphabet.counterpart(x, y) or not (
                candidate := alphabet.exchange(z)
            ):
                continue
            if page != prior:
                seen.clear()
                prior = page
            choice = 0 if t == candidate else 1 if t == z else 2
            for k in alphabet.keys(x, z):
                if k not in seen:
                    votes[k][choice] += 1
                    seen.add(k)
    votes.update(inner(folder, alphabet))
    with (folder / "initials.tsv").open("w", encoding="utf-8") as dest:
        for k, n in sorted(votes.items()):
            print(*k, *n, sep="\t", file=dest)


class Direction(NamedTuple):
    """The same candidate in each method, decided at different positions."""

    answer: str
    signals: dict[str, bool]


BASIC = ("every", "unmarked", "either", "start", "end", "rare")
GROUPS = ("ordered", "role", "word", "pair")
SIGNALS = (*BASIC, *GROUPS, "inner", "glyphs", "combined")
STRINGS = ("start", "combined")
WITHIN = ("single", "all_letters", "inward", "outward", "located")
EMPTY = Tally(0, 0, 0)


class Follow(NamedTuple):
    """A new visible last Mass was an observed initial shift of an old one."""

    pos: int
    before: str
    after: str
    moves: Direction | None
    runs: dict[str, int]


class Initials:
    """The visible prefix includes a changed letter. Predict what comes next."""

    def __init__(self, folder: Path) -> None:
        """Read first-letter partners and recurrent placements."""
        self.alphabet = Alphabet(folder)
        self.votes: dict[Key, Tally] = {}
        with (folder / "initials.tsv").open(encoding="utf-8") as f:
            for row in f:
                a, b, c, *n = row.rstrip("\n").split("\t")
                self.votes[(a, b, c)] = Tally(*map(int, n))

    def use(self, x: str, z: str) -> Direction | None:
        """Decide whether to change the first Mass after a changed word."""
        a = self.alphabet
        candidate = a.exchange(z)
        if not candidate:
            return None
        left, right = x[0], z[0]
        p, q = a.mark(left), a.mark(right)
        votes = {
            "every": True,
            "unmarked": p == q == -1,
            "either": p == q != 0,
            "start": p == q == 1,
            "end": a.end(left) and a.end(right),
            "rare": a.rare(left) and a.rare(right),
            "inner": self.votes.get(("inner", str(p), str(q)), EMPTY).transfer,
            "glyphs": self.votes.get(("glyphs", left, right), EMPTY).transfer,
        }
        choose = votes["start"]
        for k in a.keys(x, z):
            ballot = self.votes.get(k, Tally(0, 0, 0))
            votes[k[0]] = ballot.transfer
            if k[0] in {"word", "pair"} and sum(ballot) >= 3:
                choose = ballot.yes > ballot.copy + ballot.neither
        votes["combined"] = choose
        return Direction(candidate, votes)

    def within(self, x: str, p: str) -> dict[str, str]:
        """Reapply a decision within the word, moving the origin one character."""
        if len(p) >= len(x) or self.alphabet.link.get(x[len(p) - 1]) != p[-1]:
            return {}
        out: dict[str, str] = {}
        for method in WITHIN:
            draft = p
            for j in range(len(p), len(x)):
                a, b = x[j - 1], x[j]
                if b not in self.alphabet.link or method == "single":
                    break
                labels = {
                    "located": "first" if j == 1 else "subsequent",
                    "inward": "inner",
                    "outward": "role",
                }
                if method in labels:
                    key = (
                        labels[method],
                        str(self.alphabet.mark(a)),
                        str(self.alphabet.mark(b)),
                    )
                    if not self.votes.get(key, EMPTY).transfer:
                        break
                draft += self.alphabet.link[b]
            out[method] = draft + x[len(draft) :]
        return out

    def _length(self, old: Words, i: int, method: str) -> int:
        for n in range(HORIZON):
            j = i + n
            if j >= len(old):
                return n
            d = self.use(old[j - 1], old[j])
            if not d or not d.signals[method]:
                return n
        return HORIZON

    def after(self, c: Cursor, word: str) -> Follow | None:
        """Observe this word and issue the answer before seeing the next one."""
        s = c.site
        if not s.anchored or s.pos >= len(c.old):
            return None
        x = c.old[s.pos]
        if not self.alphabet.counterpart(x, word):
            return None
        i = s.pos + 1
        d = self.use(x, c.old[i]) if i < len(c.old) else None
        runs = {k: self._length(c.old, i, k) for k in STRINGS}
        return Follow(i, x, word, d, runs)
