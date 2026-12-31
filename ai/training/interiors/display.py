"""Prepare two independent, masked readings of each distinct display."""

from __future__ import annotations

from collections import defaultdict
from typing import NamedTuple

from ai.training.completion.evaluate import key
from ai.training.interiors.run import OUT
from ai.training.interiors.study import HERE, METHODS, Output, prompts, read

BLIND = OUT / "blind"
JUDGES = ("a", "b")
TASKS = {"fluency": "012", "matching": "AB?"}
type Record = dict[str, Output]
type Ratings = dict[str, tuple[str, str]]


def trials() -> list[tuple[str, Record]]:
    """Collect every trial in paired order."""
    return [(p, read(i, p)) for i, p in enumerate(prompts())]


class Match(NamedTuple):
    """Order the two distinct tails independently of their origins."""

    x: str
    y: str
    a: str
    b: str

    def standard(self) -> str:
        """Give reversed assignments the same identifier."""
        return "\t".join((self.x, self.y, *sorted((self.a, self.b))))

    def correct(self) -> str:
        """Express the source assignment in the standard order."""
        return "A" if self.a < self.b else "B"


def full(prompt: str, output: Output) -> str:
    """Remove the explicit join."""
    return f"{prompt} {output.body}"


def items(task: str) -> list[set[str]]:
    """Group by pair to prevent repeated exposure within a reading."""
    result = []
    all_rows = trials()
    for (p, u), (q, v) in zip(all_rows[::2], all_rows[1::2], strict=True):
        if task == "fluency":
            rows = {full(t, r) for t, d in ((p, u), (q, v)) for r in d.values()}
        else:
            rows = {
                Match(p, q, u[m].body, v[m].body).standard()
                for m in METHODS
                if m in u and m in v and u[m].body != v[m].body
            }
        result.append(rows)
    return result


def reversed_tails(label: str, judge: str) -> bool:
    """Show the second reader the opposite left/right assignment."""
    return int(key("reverse" + label), 16) % 2 == JUDGES.index(judge)


def reverse(entry: str) -> str:
    """Swap which ending is listed first."""
    p, q, a, b = entry.split("\t")
    return f"{p}\t{q}\t{b}\t{a}"


def panels(task: str, judge: str) -> dict[str, list[str]]:
    """Distribute each pair's displays across different readers."""
    result: dict[str, list[str]] = defaultdict(list)
    rows = items(task)
    n = max(map(len, rows))
    for i, variants in enumerate(rows):
        by_id = sorted(variants, key=lambda s: key(f"task/{judge}/{s}"))
        order = sorted(range(n), key=lambda j: key(f"panel/{judge}/{i}/{j}"))
        for j, entry in zip(order, by_id, strict=False):
            code = key(entry)
            name = f"{task}-{judge}-{j:02d}"
            flip = task == "matching" and reversed_tails(code, judge)
            text = reverse(entry) if flip else entry
            result[name].append(f"{code}\t{text}")
    for name, lines in result.items():
        lines.sort(key=lambda s: key(f"order/{name}/{s}"))
    return dict(sorted(result.items()))


def make() -> None:
    """Prepare files for readers. Keep all displays in local workspace storage."""
    BLIND.mkdir(exist_ok=True, parents=True)
    for task in TASKS:
        for judge in JUDGES:
            files = panels(task, judge)
            for name, lines in files.items():
                (BLIND / f"{name}.tsv").write_text(
                    "\n".join(lines) + "\n", encoding="utf-8"
                )
            print(task, judge, len(files), sum(map(len, files.values())))


def parse(lines: list[str], expected: set[str], alphabet: str) -> dict[str, str]:
    """Catch missing, duplicate, invalid or extra labels."""
    results = {}
    for line in lines:
        code, answer = line.split("\t")
        if code in results or len(answer) != 1 or answer not in alphabet:
            raise ValueError(f"Unexpected rating {line}")
        results[code] = answer
    if results.keys() != expected:
        raise ValueError(f"Missing or extra items {results.keys() ^ expected}")
    return results


def gather(task: str, judge: str) -> dict[str, str]:
    """Recover labels in the same canonical order, retaining abstentions."""
    result = {}
    for name, lines in panels(task, judge).items():
        data = (BLIND / f"{name}.ratings").read_text(encoding="utf-8")
        expected = {line.split("\t")[0] for line in lines}
        marked = parse(data.splitlines(), expected, TASKS[task])
        for code, answer in marked.items():
            flip = task == "matching" and reversed_tails(code, judge)
            standard = {"A": "B", "B": "A", "?": "?"}[answer] if flip else answer
            if code in result:
                raise ValueError("Repeated display")
            result[code] = standard
    return result


def collect() -> None:
    """Run once to freeze both sets of decisions for later replay."""
    for task in TASKS:
        left, right = (gather(task, judge) for judge in JUDGES)
        if left.keys() != right.keys():
            raise ValueError("Different coverage")
        rows = [f"{code}\t{left[code]}\t{right[code]}\n" for code in sorted(left)]
        (HERE / f"{task}.tsv").write_text("".join(rows), encoding="utf-8")


def ratings(task: str) -> Ratings:
    """Read frozen decisions and require exactly the original displays."""
    data = (HERE / f"{task}.tsv").read_text(encoding="utf-8").splitlines()
    expected = {key(x) for subset in items(task) for x in subset}
    labels = []
    for col in (1, 2):
        rows = [s.split("\t") for s in data]
        labels.append(parse([f"{r[0]}\t{r[col]}" for r in rows], expected, TASKS[task]))
    return {k: (labels[0][k], labels[1][k]) for k in expected}


if __name__ == "__main__":
    make()
