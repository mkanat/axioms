"""Score exact future positions in both article directions after outputs are sealed."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import Articles
from ai.training.initials.realign.inverse import qualifies, reverse
from ai.training.initials.realign.learn import HALVES
from ai.training.initials.realign.paths import portion
from ai.training.initials.realign.transfer.build import DEST, METHODS, blocked
from ai.training.initials.realign.transfer.predict import HEADER
from ai.training.initials.score import Comparison

if TYPE_CHECKING:
    from collections.abc import Iterator


ENDINGS = ("z", "pair", "vote_z", "vote_pair")
type Heads = tuple[str, str]
type Trial = dict[str, str]


class Answer(NamedTuple):
    """Record observed text without truncating a full expansion to the first pair."""

    one: str
    pair: str
    name: str


def records() -> Iterator[tuple[Trial, Answer]]:
    """Verify all eligible openings and every independent rightward mark."""
    raw = {(r, c): (s, n) for r, c, s, n in reverse("train")}
    prohibited = blocked(Articles("train"))
    with (
        (DEST / "outputs.tsv").open(encoding="utf-8") as outputs,
        (DEST / "right.tsv").open(encoding="utf-8") as right,
    ):
        if tuple(outputs.readline().split()) != HEADER or len(set(HEADER)) != len(
            HEADER
        ):
            raise ValueError("Inconsistent outputs")
        for line, truth in zip(outputs, right, strict=True):
            d = dict(zip(HEADER, line.removesuffix("\n").split("\t"), strict=True))
            row, col, z, pair = truth.removesuffix("\n").split("\t")
            if row != d["row"] or col != d["column"]:
                raise ValueError("Wrong location")
            short, name = raw.pop((int(row), int(col)), (d["short"], ""))
            if short != d["short"] or (name and " ".join(name.split()[:2]) != pair):
                raise ValueError("Wrong previous or subsequent spelling")
            if d["source"] == HALVES[portion(d["page_id"]) // 2]:
                raise ValueError("Reused source page")
            if (d["source"], short) in prohibited and any(d[m] for m in METHODS):
                raise ValueError("Literal alternative available")
            yield d, Answer(z, pair, name)
    if raw:
        raise ValueError("Unaccounted rightward mark")


def previous(articles: Articles, d: Trial) -> bool:
    """Search for a complete earlier S or name without case in the target article."""
    r, c = int(d["row"]), int(d["column"])
    p = articles.by_row(r)
    lines = articles.paragraphs(p)
    before = lines[: r - p.first]
    current = lines[r - p.first].split()
    if current[c - 1 : c + 1] != [d["short"], "("]:
        raise ValueError("Misidentified opening")
    prior = " " + " ".join((*before, *current[: c - 1])).casefold() + " "
    return any(f" {d[k].casefold()} " in prior for k in ("short", "near"))


class Groups:
    """Group opportunities by source exposure and the author's actual continuation."""

    def __init__(self) -> None:
        """Keep the earliest applicable occurrence in each direction."""
        self.articles = Articles("train")
        self.visited: set[tuple[str, str]] = set()

    def select(self, d: Trial, answer: Answer) -> list[str]:
        """Assign the original near writer's subsets to all alternatives uniformly."""
        groups = ["all", d["source"]]
        if not d["near"]:
            return groups
        groups.extend(("eligible", "eligible." + d["source"]))
        if d["cross"]:
            groups.append("common")
        if d["rotate"] == d["near"]:
            groups.append("unmoved")
        key = d["source"], d["short"]
        if key not in self.visited:
            groups.append("first")
            self.visited.add(key)
        if d["seen"] == "0":
            groups.append("unseen")
            if not previous(self.articles, d):
                groups.append("no_prior")
        else:
            groups.append("once" if d["seen"] == "1" else "repeated")
        groups.extend(
            (
                "one_page" if d["pages"] == "1" else "more_pages",
                "one_name" if d["names"] == "1" else "competing",
            )
        )
        if answer.name and qualifies(d["short"], answer.name):
            groups.extend(
                (
                    "expanded",
                    "extra"
                    if len(answer.name.split()) > len(d["short"])
                    else "adjacent",
                )
            )
        else:
            groups.append("other")
        return groups


class Count:
    """Compare an extension against both the parent writer and the indirect near writer."""

    def __init__(self) -> None:
        """Accumulate paired differences, with methods and heads kept separate."""
        self.changed = 0
        self.gained = 0
        self.lost = 0
        self.against = 0
        self.won = 0
        self.missed = 0

    def add(self, new: str, base: str, near: str, target: str) -> None:
        """Count a different miss with neither a gain nor a loss."""
        if new != base:
            self.changed += 1
            self.gained += new == target
            self.lost += base == target
        if new != near:
            self.against += 1
            self.won += new == target
            self.missed += near == target

    def values(self, before: int) -> tuple[int, ...]:
        """Recover exact totals against the unmodified parent writer."""
        return (
            before,
            before + self.gained - self.lost,
            self.changed,
            self.gained,
            self.lost,
            self.against,
            self.won,
            self.missed,
        )


class Results:
    """Tabulate the whole extension and shorter substitutions on the same trials."""

    def __init__(self) -> None:
        """Count the baseline on every position, including those without substitutions."""
        self.n = 0
        self.baseline: Counter[str] = Counter()
        self.output: Counter[str] = Counter()
        self.exact: Counter[str] = Counter()
        self.folded: Counter[str] = Counter()
        self.check: dict[tuple[str, str], Count] = defaultdict(Count)

    def add(self, d: Trial, answer: Answer, phrases: dict[str, Heads]) -> None:
        """Use the original response unchanged whenever an extension is unavailable."""
        self.n += 1
        for i, label in enumerate(ENDINGS):
            self.baseline[label] += d[label] == answer[i % 2]
        if not phrases:
            return
        for m in METHODS:
            if m in phrases:
                self.output[m] += 1
                self.exact[m] += d[m] == answer.name
                self.folded[m] += d[m].casefold() == answer.name.casefold()
            for i, label in enumerate(ENDINGS):
                j = i % 2
                new = phrases[m][j] if m in phrases else d[label]
                near = phrases["near"][j] if "near" in phrases else d[label]
                self.check[(m, label)].add(new, d[label], near, answer[j])

    def rows(self) -> Iterator[str]:
        """Give denominators, exact continuations and two paired comparisons."""
        for m in METHODS:
            for label in ENDINGS:
                counts = self.check[(m, label)].values(self.baseline[label])
                data = (
                    m,
                    label,
                    self.n,
                    self.output[m],
                    self.exact[m],
                    self.folded[m],
                    *counts,
                )
                yield "\t".join(map(str, data))


def leading(d: Trial) -> dict[str, Heads]:
    """Use exactly the first and first two tokens of each proposed literal name."""
    selected = {}
    for m in METHODS:
        if d[m]:
            tokens = d[m].split()
            if len(tokens) < 2 or set(tokens) & {"(", ")"}:
                raise ValueError("Malformed expansion")
            selected[m] = (tokens[0], " ".join(tokens[:2]))
    return selected


class Clusters:
    """Check whether a repeated label or page dominates the primary comparison."""

    def __init__(self) -> None:
        """Include pages and spellings with a proposed name, even on ties."""
        self.pairs: dict[tuple[str, str], Comparison] = defaultdict(Comparison)

    def add(self, d: Trial, groups: list[str], pair: str, goal: str) -> None:
        """Preserve the two directions separately, then pool by spelling."""
        for group in groups:
            if group in {
                "eligible",
                "eligible.01",
                "eligible.23",
                "first",
                "unseen",
                "no_prior",
            }:
                for key in ("short", "page_id"):
                    self.pairs[(group, key)].add(d[key], pair, d["vote_pair"], goal)

    def report(self) -> None:
        """Record the remaining net gain after deleting any one eligible cluster."""
        print("group by changed gained lost net ahead tied behind omit_min omit_max")
        for key, delta in sorted(self.pairs.items()):
            print(*key, *delta.totals())


def run() -> None:
    """Write all comparisons to scratch before publishing the aggregate tables."""
    grouping = Groups()
    clusters = Clusters()
    results: dict[str, Results] = defaultdict(Results)
    for d, actual in records():
        labels = grouping.select(d, actual)
        phrases = leading(d)
        for group in labels:
            results[group].add(d, actual, phrases)
        if "near" in phrases:
            clusters.add(d, labels, phrases["near"][1], actual.pair)
    with (DEST / "counts.tsv").open("w", encoding="utf-8") as f:
        f.write(
            "group\tmethod\thead\tn\tproposals\tcomplete\tfolded\tbase\tnew\tchanged\tgain\tloss\tvs_near\twon\tlost\n"
        )
        for g, out in sorted(results.items()):
            for row in out.rows():
                f.write(g + "\t" + row + "\n")
    clusters.report()


if __name__ == "__main__":
    run()
