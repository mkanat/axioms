"""Compare direct and indirect evidence for paired completions."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from fractions import Fraction
from heapq import nlargest
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.corpus.prepare import ROOT, number

if TYPE_CHECKING:
    from collections.abc import Iterable
    from typing import BinaryIO

HERE = Path(__file__).parent
NEAR = (-2, -1, 1, 2)


@dataclass(frozen=True)
class Probe:
    """The template changes in just one coordinate, at the clue."""

    group: str
    x: str
    y: str
    u: str
    v: str
    delta: int
    agreement: str
    fixed: tuple[tuple[int, str], ...] = ()

    @property
    def links(self) -> tuple[tuple[str, str], ...]:
        """Put the preferred assignment first, followed by the crossed one."""
        return ((self.x, self.u), (self.y, self.v), (self.x, self.v), (self.y, self.u))


def probes(*, replication: bool = False) -> list[Probe]:
    """Read prompts and independent judgments, checking their alignment."""
    file = "replication.txt" if replication else "probes.txt"
    prompts = [s for s in (HERE / file).read_text(encoding="utf-8").splitlines() if s]
    audit = (
        [""] * len(prompts)
        if replication
        else (HERE / "audit.txt").read_text(encoding="utf-8").splitlines()
    )
    result: list[Probe] = []
    for row, code in zip(prompts, audit, strict=True):
        group, x, y, u, v, *template = row.split()
        if (code and code.split()[:3] != [group, x, y]) or len({x, y, u, v}) != 4:
            raise ValueError(row)
        hole = template.index("_")
        delta = hole - template.index("*")
        # Skip over the changing clue if it directly borders the blank.
        sides = (-2 if delta == 1 else -1, 2 if delta == -1 else 1)
        fixed = tuple((d, template[hole + d]) for d in sides)
        result.append(
            Probe(group, x, y, u, v, delta, code.split()[-1] if code else "", fixed)
        )
    return result


@dataclass
class Index:
    """Row offsets for the terms under test and row counts of all Masses."""

    hits: dict[str, set[int]]
    rows: Counter[str]
    tokens: int = 0
    source: dict[int, str] = field(default_factory=dict)
    documents: dict[str, list[int]] = field(default_factory=lambda: defaultdict(list))

    def withheld(self, p: Probe) -> set[int]:
        """Exclude entire rows or entire documents at a time."""
        left = self.hits[p.x] | self.hits[p.y]
        right = self.hits[p.u] | self.hits[p.v]
        if not self.source:
            return left & right
        docs = {self.source[i] for i in left} & {self.source[i] for i in right}
        return {i for doc in docs for i in self.documents[doc]}


def index(
    corpus: Path, terms: set[str], *, documents: bool = False, percent: int = 100
) -> Index:
    """Store only file offsets, even when running on 99 million tokens."""
    data = Index({w: set() for w in terms}, Counter())
    offset = 0
    with (
        corpus.open("rb") as stream,
        corpus.with_suffix(".ids").open(encoding="utf-8") as ids,
    ):
        for row, doc in zip(stream, ids, strict=True):
            # Same nested article samples as the independent scale_meaning study.
            if percent < 100 and number(doc.strip()) // 2 % 100 >= percent:
                offset += len(row)
                continue
            tokens = row.decode().casefold().split()
            data.tokens += len(tokens)
            words = set(tokens)
            data.rows.update(words)
            for word in words.intersection(terms):
                data.hits[word].add(offset)
            if documents:
                data.source[offset] = doc
                data.documents[doc].append(offset)
            offset += len(row)
    return data


@dataclass
class Profile:
    """A row of the Mobility matrix with the tested links withheld."""

    columns: dict[int, set[str]] = field(default_factory=lambda: defaultdict(set))
    rows: Counter[str] = field(default_factory=Counter)
    total: int = 0

    def record(
        self, words: list[str], word: str, columns: set[int], exclude: set[str]
    ) -> None:
        """Keep other origins once per row and at each requested offset."""
        self.total += 1
        self.rows.update(set(words) - exclude)
        for i, current in enumerate(words):
            if current == word:
                for d in columns:
                    if 0 <= i + d < len(words) and words[i + d] not in exclude:
                        self.columns[d].add(words[i + d])


def read_row(stream: BinaryIO, offset: int) -> list[str]:
    """Recover a casefolded sentence or paragraph."""
    stream.seek(offset)
    return stream.readline().decode().casefold().split()


def observe(
    stream: BinaryIO, data: Index, p: Probe
) -> tuple[dict[str, Profile], list[int], list[int], Counter[str]]:
    """Count direct evidence, keeping those rows out of every indirect test."""
    hits = data.hits
    origins = {p.x, p.y, p.u, p.v}
    profiles = {word: Profile() for word in origins}
    shared = data.withheld(p)
    exact: list[int] = []
    anywhere: list[int] = []
    for t, cue in p.links:
        together = hits[t] & hits[cue]
        anywhere.append(len(together))
        matches = 0
        for offset in together:
            words = read_row(stream, offset)
            matches += any(
                w == cue and 0 <= i + p.delta < len(words) and words[i + p.delta] == t
                for i, w in enumerate(words)
            )
        exact.append(matches)
    for word, profile in profiles.items():
        shifts = (0,) if word in {p.x, p.y} else (-p.delta, 0, p.delta)
        columns = {d + s for d in NEAR for s in shifts}
        for offset in sorted(hits[word] - shared):
            profile.record(read_row(stream, offset), word, columns, origins)
    removed: Counter[str] = Counter()
    for offset in sorted(shared):
        removed.update(set(read_row(stream, offset)))
    return profiles, exact, anywhere, removed


def closest(
    profile: Profile, rows: Counter[str], removed: Counter[str]
) -> dict[str, set[str]]:
    """Find common origins and reciprocally specific origins, keeping cutoff ties."""
    common = {r: n for r, n in profile.rows.items() if n >= 2}
    mutual = {
        r: Fraction(n, max(profile.total, rows[r] - removed[r]))
        for r, n in common.items()
    }

    def top[T: (int, Fraction)](scores: dict[str, T], k: int) -> set[str]:
        if len(scores) <= k:
            return set(scores)
        threshold = nlargest(k, scores.values())[-1]
        return {r for r, score in scores.items() if score >= threshold}

    return {
        "common64": top(common, 64),
        **{f"mutual{k}": top(mutual, k) for k in (16, 64, 256)},
    }


def rank(a: int, b: int) -> tuple[int, int, int]:
    """Compare link coverage, then number of joint and separate witnesses."""
    return (int(a > 0) + int(b > 0), a * b, a + b)


def assignment(counts: list[int]) -> int:
    """Return 1, 0 or -1 according to which arrangement has better evidence."""
    a, b, c, d = counts
    target, swapped = rank(a, b), rank(c, d)
    return (target > swapped) - (target < swapped)


def separate(counts: list[int], sizes: list[int]) -> tuple[int, int]:
    """Choose each completion alone by coverage of its candidate's profile."""

    def decide(i: int, j: int) -> int:
        first = counts[i] * max(1, sizes[j])
        second = counts[j] * max(1, sizes[i])
        return (first > second) - (first < second)

    return decide(0, 3), decide(1, 2)


@dataclass
class Result:
    """Evidence and decisions in the order of Probe.links."""

    probe: Probe
    counts: dict[str, list[int]]
    single: dict[str, tuple[int, int]]
    seen: bool
    matched: bool
    witnesses: list[list[str]]

    def choose(self, method: str) -> int:
        """Resolve only ties as the sequence of tests advances."""
        for stage in method.split("+"):
            chosen = assignment(self.counts[stage])
            if chosen:
                return chosen
        return 0


def evaluate(stream: BinaryIO, data: Index, p: Probe) -> Result:
    """Reuse the same retained observations for every indirect control."""
    hits = data.hits
    profiles, exact, anywhere, removed = observe(stream, data, p)
    counts = {
        "offset": [int(n > 0) for n in exact],
        "exact": exact,
        "row": [int(n > 0) for n in anywhere],
        "any": anywhere,
    }
    sizes = [len(hits[t]) for t, _ in p.links]
    single = {key: separate(counts[key], sizes) for key in ("exact", "any")}
    for key, shift in (("same", 0), ("shift", p.delta), ("reverse", -p.delta)):
        counts[key] = [
            sum(
                len(profiles[t].columns[d] & profiles[c].columns[d + shift])
                for d in NEAR
            )
            for t, c in p.links
        ]
    ranks = {w: closest(profile, data.rows, removed) for w, profile in profiles.items()}
    for w, profile in profiles.items():
        ranks[w]["shared"] = set(profile.rows)
        ranks[w]["repeat"] = {r for r, n in profile.rows.items() if n >= 2}
    for key in ranks[p.x]:
        pools = {w: by_key[key] for w, by_key in ranks.items()}
        counts[key] = [len(pools[t] & pools[c]) for t, c in p.links]
        single[key] = separate(counts[key], [len(pools[t]) for t, _ in p.links])
    matched = all(r in profiles[w].columns[d] for w in (p.x, p.y) for d, r in p.fixed)
    witnesses = [
        sorted(ranks[t]["mutual64"] & ranks[c]["mutual64"]) for t, c in p.links
    ]
    return Result(p, counts, single, all(hits[w] for w in profiles), matched, witnesses)


type Neighbors = tuple[set[str], set[str], set[tuple[str, str]]]


def neighbors(
    stream: BinaryIO, data: Index, result: Result
) -> dict[tuple[str, str], Neighbors]:
    """Collect left, right and joint neighbors for each use of a shared origin."""
    p = result.probe
    removed = data.withheld(p)
    needed: dict[str, set[str]] = defaultdict(set)
    for (t, c), witness in zip(p.links, result.witnesses, strict=True):
        needed[t].update(witness)
        needed[c].update(witness)

    uses: dict[tuple[str, str], Neighbors] = defaultdict(lambda: (set(), set(), set()))
    for word, origins in needed.items():
        if not origins:
            continue
        for offset in sorted(data.hits[word] - removed):
            row = read_row(stream, offset)
            for i, r in enumerate(row):
                if r not in origins:
                    continue
                before, after, both = uses[(word, r)]
                left = row[i - 1] if i else ""
                right = row[i + 1] if i + 1 < len(row) else ""
                if left and left not in needed:
                    before.add(left)
                if right and right not in needed:
                    after.add(right)
                if left and right and left not in needed and right not in needed:
                    both.add((left, right))

    return uses


def realign(
    stream: BinaryIO, data: Index, result: Result
) -> dict[str, list[list[str]]]:
    """Use each shared origin in turn as a new center of alignment."""
    p = result.probe
    uses = neighbors(stream, data, result)
    retained: dict[str, list[list[str]]] = {
        key: [] for key in ("side", "opposite", "both")
    }
    for (t, c), witness in zip(p.links, result.witnesses, strict=True):
        for groups in retained.values():
            groups.append([])
        for r in witness:
            a, b, ab = uses[(t, r)]
            x, y, xy = uses[(c, r)]
            if a & x or b & y:
                retained["side"][-1].append(r)
            if a & y or b & x:
                retained["opposite"][-1].append(r)
            if ab & xy:
                retained["both"][-1].append(r)
    for key, groups in retained.items():
        result.counts[key] = [len(g) for g in groups]
    return retained


def stats(values: Iterable[int]) -> str:
    """Report wins, losses, ties and half-credit percentage."""
    counts = Counter(values)
    if not counts:
        return "-"
    credit = 100 * (counts[1] + counts[0] / 2) / counts.total()
    return f"{counts[1]}/{counts[-1]}/{counts[0]} ({credit:.1f})"


def report(items: list[Result]) -> None:
    """Summarize all cases, evidence gaps and individual choices."""
    methods = [*items[0].counts, "exact+any+repeat", "exact+any+mutual64"]
    groups = {
        "all": items,
        "agreed": [r for r in items if r.probe.agreement == "++"],
        "seen": [r for r in items if r.seen],
        "matched": [r for r in items if r.matched],
        "no offset": [r for r in items if not any(r.counts["exact"])],
        "no row": [r for r in items if not any(r.counts["any"])],
    }
    for group in ("actor", "quality", "distant", "pivot"):
        groups[group] = [r for r in items if r.probe.group == group]
    print("wins/losses/ties (% with half ties)", *groups, sep="\t")
    for method in methods:
        print(
            method,
            *(stats(r.choose(method) for r in rows) for rows in groups.values()),
            sep="\t",
        )
    if "both" in methods:
        for key in ("mutual64", "side", "opposite", "both"):
            preferred = sum(sum(r.counts[key][:2]) for r in items)
            crossed = sum(sum(r.counts[key][2:]) for r in items)
            print(key, "origins on preferred and crossed links", preferred, crossed)
    for method in items[0].single:
        print("single", method, stats(i for r in items for i in r.single[method]))


def main() -> None:
    """Evaluate any of the three training collections."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", choices=("brown", "books", "wiki"))
    parser.add_argument(
        "--pairs", action="store_true", help="show link counts for each probe"
    )
    parser.add_argument(
        "--replication", action="store_true", help="use a second author's 64 pairs"
    )
    parser.add_argument(
        "--documents",
        action="store_true",
        help="withhold whole documents for indirect tests",
    )
    parser.add_argument(
        "--percent",
        type=int,
        choices=(1, 10, 100),
        default=100,
        help="retain a nested percentage of documents",
    )
    parser.add_argument(
        "--realign",
        action="store_true",
        help="check the adjacent positions of each shared origin",
    )
    args = parser.parse_args()
    items = probes(replication=args.replication)
    corpus = ROOT / args.corpus / "train.txt"
    data = index(
        corpus,
        {w for p in items for pair in p.links for w in pair},
        documents=args.documents,
        percent=args.percent,
    )
    if args.percent < 100:
        print("Training tokens", data.tokens)
    results: list[Result] = []
    with corpus.open("rb") as stream:
        for p in items:
            r = evaluate(stream, data, p)
            retained = realign(stream, data, r) if args.realign else {}
            if args.pairs:
                print(
                    p.group,
                    p.x,
                    p.y,
                    p.u,
                    p.v,
                    p.delta,
                    r.counts,
                    r.witnesses,
                    *([retained] if retained else []),
                    flush=True,
                )
            results.append(r)
    report(results)


if __name__ == "__main__":
    main()
