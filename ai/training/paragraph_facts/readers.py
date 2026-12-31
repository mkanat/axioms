"""Read the local evidence for each sampled assertion without reference answers."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.evaluate import key
from ai.training.corpus.articles.lookup import Articles
from ai.training.interiors.display import parse
from ai.training.paragraph_facts.learn import HERE, OUT, STOP
from ai.training.paragraph_facts.run import results_path
from ai.training.paragraph_facts.score import cases, recover

if TYPE_CHECKING:
    from ai.training.paragraph_facts.run import Request
    from ai.training.paragraph_facts.write import Offer

PACKS = OUT / "readers"
READINGS = HERE / "readings.tsv"
MARKS = "AIUX"
JUDGES = ("a", "b")


class Display(NamedTuple):
    """A named proposal with its entire local sentence or a marked excerpt."""

    code: str
    side: int
    method: str
    agreement: bool
    text: str

    def label(self) -> str:
        """Generate an identifier depending on every displayed position."""
        return key(self.text)

    def line(self) -> str:
        """Hide the source of the prediction and sampling decision."""
        return self.label() + "\t" + self.text


def render(q: Request, row: str, candidate: Offer) -> str:
    """Print the observed sentence and mark any clipping of a long span."""
    span = candidate.name
    tokens = row.split()
    i = span.token
    j = i + span.stop - span.start
    if " ".join(tokens[i:j]) != span.name:
        raise ValueError("Name at a different position")
    while i > 0 and tokens[i - 1] not in STOP:
        i -= 1
    while j < len(tokens) and tokens[j - 1] not in STOP:
        j += 1
    a = max(i, span.token - 60)
    b = min(j, span.token + span.stop - span.start + 60)
    sentence = ("… " if i < a else "") + " ".join(tokens[a:b]) + (" …" if b < j else "")
    return f"{q.title}\t{q.prompt}\t{span.name}\t{sentence}"


def sample() -> list[Display]:
    """Take up to 48 answered questions from each request by agreement stratum."""
    books = Articles("train")
    groups: dict[tuple[int, bool], list[tuple[str, list[Display]]]] = defaultdict(list)
    with results_path("title", 1).open(encoding="utf-8") as stream:
        for i, line in enumerate(stream):
            code, page, q, ans = recover(line)
            main = ans.choices.get("both")
            word = ans.choices.get("word")
            if i % 4 >= 2 or not main:
                continue
            same = (
                word is not None
                and word.name.name.casefold() == main.name.name.casefold()
            )
            rows = books.paragraphs(books.by_id(page))
            displays = []
            for m, p in (("both", main), ("word", word)):
                if p is not None and (m == "both" or not same):
                    text = render(q, rows[p.name.paragraph], p)
                    displays.append(Display(code, i % 2, m, same, text))
            groups[(i % 2, same)].append(
                (key("local/" + code + "/" + q.prompt), displays)
            )
    return [
        v for group in groups.values() for _, items in sorted(group)[:48] for v in items
    ]


def packets(items: list[Display], judge: str) -> dict[str, list[Display]]:
    """Give each judge at most one judgment for any person."""
    result: dict[str, list[Display]] = {f"{judge}{i}": [] for i in range(8)}
    people: dict[str, list[Display]] = defaultdict(list)
    for x in items:
        people[x.code].append(x)
    for code in sorted(people, key=lambda p: (-len(people[p]), key(p + judge))):
        order = sorted(result, key=lambda p: (len(result[p]), key(p + code)))
        for name, x in zip(order, people[code], strict=False):
            result[name].append(x)
    if sum(map(len, result.values())) != len(items):
        raise ValueError("Insufficient readers")
    for name, group in result.items():
        group.sort(key=lambda x: key(name + x.label()))
    return result


def prepare(items: list[Display]) -> None:
    """Make masked groups for two new readers per comparison."""
    PACKS.mkdir(parents=True, exist_ok=True)
    for judge in JUDGES:
        for name, pack in packets(items, judge).items():
            body = "".join(x.line() + "\n" for x in pack)
            (PACKS / f"{name}.tsv").write_text(body, encoding="utf-8")
            print(name, len(pack))


def gather(items: list[Display]) -> None:
    """Verify each label against the masked assignments before combining."""
    results = []
    for judge in JUDGES:
        scores: dict[str, str] = {}
        for name, pack in packets(items, judge).items():
            raw = (PACKS / f"{name}.ratings").read_text(encoding="utf-8")
            scores.update(parse(raw.splitlines(), {x.label() for x in pack}, MARKS))
        if len(scores) != len(items):
            raise ValueError("Repeated item")
        results.append(scores)
    a, b = results
    READINGS.write_text(
        "".join(f"{v}\t{a[v]}\t{b[v]}\n" for v in sorted(a)), encoding="utf-8"
    )


def report(items: list[Display]) -> None:
    """Show two-reader counts and agreement with the independent city labels."""
    ratings = {
        k: (x, y)
        for line in READINGS.read_text(encoding="utf-8").splitlines()
        for k, x, y in [line.split()]
    }
    if len(ratings) != len(items) or any(
        not set(v) <= set(MARKS) for v in ratings.values()
    ):
        raise ValueError("Changed readings")
    indexed = {
        (x.code, x.side): x for i, x in enumerate(cases("title", 1)) if i % 4 < 2
    }
    print("agreed", sum(a == b for a, b in ratings.values()), len(items))
    by: dict[tuple[int, str, bool], Counter[str]] = defaultdict(Counter)
    for x in items:
        result = by[(x.side, x.method, x.agreement)]
        correct = indexed[(x.code, x.side)].correct(x.method)
        votes = ratings[x.label()]
        result["items"] += 1
        result["exact"] += correct
        result["both_A"] += votes == ("A", "A")
        result["both_AI"] += set(votes) <= set("AI")
        result["exact_A"] += correct and votes == ("A", "A")
        result["either_X"] += "X" in votes
    for name, metric in sorted(by.items()):
        print(name, dict(metric))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepare", action="store_true")
    parser.add_argument("--gather", action="store_true")
    args = parser.parse_args()
    records = sample()
    print("groups", Counter((x.side, x.method, x.agreement) for x in records))
    if args.prepare:
        prepare(records)
    else:
        if args.gather:
            gather(records)
        report(records)
