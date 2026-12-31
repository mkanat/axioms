"""Ask two fresh readers how well each heading describes the opening that follows."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from pathlib import Path
from typing import NamedTuple

from ai.training.completion.evaluate import key
from ai.training.corpus.articles.lookup import Articles
from ai.training.corpus.prepare import number
from ai.training.heading.score import records
from ai.training.heading.validation import WORK
from ai.training.heading.writer import Writer
from ai.training.interiors.display import parse

BLIND = WORK / "blind"
SAVED = Path(__file__).with_name("grades.tsv")
LABELS = ("prior", "linked", "rotate", "author")
READERS = ("a", "b")
LETTERS = "SBNX"
type Sheet = dict[str, tuple[str, str]]


class Candidate(NamedTuple):
    """Keep only what we need to retrieve a fresh display after selection."""

    page: str
    cut: int
    index: int
    lines: dict[str, str]


class Display(NamedTuple):
    """The excerpt is identical across methods for the same article."""

    page: str
    index: int
    region: str
    texts: dict[str, str]

    def code(self, method: str) -> str:
        """Give identical texts the same label."""
        return key(self.texts[method])


def select(split: str) -> list[Display]:
    """Sample one disagreement per page, first positions and then later ones."""
    pool: dict[str, list[tuple[int, Candidate]]] = {"first": [], "later": []}
    eligible: Counter[str] = Counter()
    w = Writer()
    for t, g in records(w, split):
        if not t.outcome.line or t.outcome.repeated_span or not t.prompt.prior:
            continue
        region = "later" if t.prompt.depth else "first"
        eligible[region] += 1
        if not (g["linked"] and g["prior"] and g["rotate"]):
            continue
        if g["linked"] == g["prior"]:
            continue
        rank = number(f"heading-review/{t.page}/{t.cut}")
        lines = {k: t.outcome.line if k == "author" else g[k] for k in LABELS}
        item = Candidate(t.page, t.cut, t.cut + t.outcome.gap, lines)
        pool[region].append((rank, item))
    return examples(Articles(split), pool, eligible)


def examples(
    a: Articles, pool: dict[str, list[tuple[int, Candidate]]], eligible: Counter[str]
) -> list[Display]:
    """Recover the excerpts only after sampling distinct pages."""
    result: list[Display] = []
    used: set[str] = set()
    for region, candidates in pool.items():
        print(region, "eligible", eligible[region], "disagreements", len(candidates))
        n = 0
        for _, chosen in sorted(candidates):
            page = chosen.page
            if page in used:
                continue
            used.add(page)
            n += 1
            rows = a.paragraphs(a.by_id(page))
            i = chosen.index
            if rows[i] != chosen.lines["author"]:
                raise ValueError("Unexpected article order")
            lead = " ".join(rows[0].split()[:32])
            body = " ".join(rows[i + 1].split()[:72])
            texts = {k: f"{lead}\t{line}\t{body}" for k, line in chosen.lines.items()}
            result.append(Display(page, i, region, texts))
            if n == 64:
                break
        if n != 64:
            raise ValueError("Insufficient pages")
    return result


def panels(rows: list[Display], reader: str) -> dict[str, list[str]]:
    """Vary the order, separating all variants of a display across readers."""
    files: dict[str, list[str]] = defaultdict(list)
    seen: set[str] = set()
    for i, trial in enumerate(rows):
        texts = sorted(set(trial.texts.values()), key=lambda x: key(f"{reader}/{x}"))
        order = sorted(
            range(10),
            key=lambda j: (len(files[f"h{reader}{j:02d}"]), key(f"{reader}/{i}/{j}")),
        )
        for j, text in zip(order, texts, strict=False):
            code = key(text)
            if code in seen:
                raise ValueError("Nonunique display")
            seen.add(code)
            files[f"h{reader}{j:02d}"].append(f"{code}\t{text}")
    for name, lines in files.items():
        lines.sort(key=lambda x: key(f"{name}/{x}"))
    return dict(sorted(files.items()))


def packets(rows: list[Display]) -> None:
    """Only release the masked data locally."""
    BLIND.mkdir(exist_ok=True, parents=True)
    for reader in READERS:
        for name, lines in panels(rows, reader).items():
            (BLIND / f"{name}.tsv").write_text(
                "\n".join(lines) + "\n", encoding="utf-8"
            )
            print(name, len(lines))


def collect(rows: list[Display]) -> None:
    """Save the two ratings for each label, without saving the original text."""
    columns = []
    for reader in READERS:
        answers: dict[str, str] = {}
        for name, lines in panels(rows, reader).items():
            expected = {s.split("\t", 1)[0] for s in lines}
            data = (BLIND / f"{name}.ratings").read_text(encoding="utf-8")
            answers.update(parse(data.splitlines(), expected, LETTERS))
        columns.append(answers)
    a, b = columns
    if a.keys() != b.keys():
        raise ValueError("Unequal coverage")
    saved = "".join(f"{code}\t{a[code]}\t{b[code]}\n" for code in sorted(a))
    SAVED.write_text(saved, encoding="utf-8")


def grades(rows: list[Display]) -> Sheet:
    """Check the recorded labels against every displayed heading."""
    result: Sheet = {}
    for row in SAVED.read_text(encoding="utf-8").splitlines():
        code, a, b = row.split("\t")
        if code in result or any(len(x) != 1 or x not in LETTERS for x in (a, b)):
            raise ValueError("Invalid reader score")
        result[code] = (a, b)
    if result.keys() != {r.code(m) for r in rows for m in LABELS}:
        raise ValueError("Different displays")
    return result


def report(rows: list[Display]) -> None:
    """Treat any abstention as a miss and count agreement before splitting by method."""
    scores = grades(rows)
    print("pairs", len(scores), dict(Counter(a + b for a, b in scores.values())))
    for group in ("first", "later", "all"):
        counts: Counter[str] = Counter()
        for r in rows:
            if group not in {"all", r.region}:
                continue
            counts["n"] += 1
            for method in LABELS:
                counts[method + "_exact"] += r.code(method) == r.code("author")
            for label, yes in (("fit", "SB"), ("specific", "S")):
                outcomes = {}
                for method in LABELS:
                    passed = all(letter in yes for letter in scores[r.code(method)])
                    counts[method + "_" + label] += passed
                    outcomes[method] = passed
                linked = outcomes["linked"]
                if r.code("linked") != r.code("author"):
                    counts["linked_other_" + label] += linked
                for other in ("prior", "rotate"):
                    prior = outcomes[other]
                    counts[label + "_won_" + other] += linked and not prior
                    counts[label + "_lost_" + other] += prior and not linked
                    if r.code("author") not in {r.code("linked"), r.code(other)}:
                        counts["neither_" + label + "_" + other] += 1
                        counts["neither_" + label + "_won_" + other] += (
                            linked and not prior
                        )
                        counts["neither_" + label + "_lost_" + other] += (
                            prior and not linked
                        )
        print(group, dict(counts))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("packets", "collect", "report"))
    action = parser.parse_args().action
    displays = select("test")
    if action == "packets":
        packets(displays)
    else:
        if action == "collect":
            collect(displays)
        report(displays)
