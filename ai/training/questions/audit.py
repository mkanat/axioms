"""Check whole strings, repeated templates, shared training forms and paired tests."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.corpus.tatoeba import DEST, words
from ai.training.questions.interior import locations
from ai.training.questions.panel import fingerprint
from ai.training.questions.run import Observations
from ai.training.questions.score import directions, methods, scores

if TYPE_CHECKING:
    from ai.training.questions.panel import Words
    from ai.training.questions.score import Request


def normalized(source: str) -> Words:
    """Use the same punctuation and case handling as the Tatoeba split."""
    return tuple(words(source).split())


def beginning(source: Words, target: Words) -> Words:
    """Keep the changed section, one common following word and at least three words."""
    n = 0
    for a, b in zip(reversed(source), reversed(target), strict=False):
        if a != b:
            break
        n += 1
    return target[: max(3, len(target) - n + 1)]


class Lookup:
    """Look up short queries in long training text, without retaining training rows."""

    def __init__(self) -> None:
        """Keep exact word tuples including the position of a missing word."""
        self.required: set[Words] = set()
        self.full: set[Words] = set()
        self.contained: set[Words] = set()
        self.near: set[Words] = set()
        self.starts: dict[str, set[int]] = defaultdict(set)
        self.whole: set[Words] = set()
        self.less: dict[Words, set[Words]] = defaultdict(set)
        self.replace: dict[tuple[Words, int], set[Words]] = defaultdict(set)

    def add(self, seq: Words, *, complete: bool = True) -> None:
        """Register whole inputs, outputs and shorter beginnings."""
        if not seq:
            return
        self.required.add(seq)
        self.starts[seq[0]].add(len(seq))
        if complete:
            self.whole.add(seq)
            for i in range(len(seq)):
                key = seq[:i] + seq[i + 1 :]
                self.less[key].add(seq)
                self.replace[(key, i)].add(seq)

    def check(self, train: Words) -> None:
        """Search contiguous phrases and full-row distance of at most one word."""
        if train in self.whole:
            self.full.add(train)
            self.near.add(train)
        if train in self.less:
            self.near.update(self.less[train])
        for i, w in enumerate(train):
            key = train[:i] + train[i + 1 :]
            if key in self.whole:
                self.near.add(key)
            if (key, i) in self.replace:
                self.near.update(self.replace[(key, i)])
            for n in self.starts.get(w, ()):
                if i + n > len(train):
                    continue
                phrase = train[i : i + n]
                if phrase in self.required:
                    self.contained.add(phrase)

    def scan(self) -> None:
        """Compare against all training rows, including ineligible ones."""
        n = 0
        with (DEST / "train.txt").open(encoding="utf-8") as data:
            for line in data:
                n += 1
                self.check(normalized(line))
        print("training rows scanned", n)


def forms(q: Request, method: str) -> tuple[Words, Words, Words]:
    """Identify the two full forms and the beginning of the result."""
    original = normalized(q.row["source"])
    answer = normalized(q.row[method])
    return original, answer, beginning(original, answer)


def novelty(reference: Lookup, cases: list[Request], method: str) -> None:
    """Count exact rewrites after removing several kinds of repetitions."""
    keys = Counter[str]()
    for q in cases:
        a, b, c = forms(q, method)
        keys["requests"] += 1
        keys["source in train"] += a in reference.full
        keys["source part of train"] += a in reference.contained
        keys["source near train"] += a in reference.near
        if not q.accepted:
            continue
        keys["agreed"] += 1
        keys["source far"] += a not in reference.near
        clean = a not in reference.near and a not in reference.contained
        keys["clean source"] += clean
        names = bool({"tom", "mary"}.intersection(a))
        keys["no Tom or Mary"] += not names
        if not q.matches(method):
            continue
        keys["exact"] += 1
        keys["exact with no Tom or Mary"] += not names
        keys["exact on far sources"] += a not in reference.near
        keys["exact on clean sources"] += clean
        keys["exact output uncopied"] += b not in reference.full
        keys["exact output absent throughout"] += b not in reference.contained
        keys["exact beginning absent throughout"] += c not in reference.contained
        keys["exact with both clean"] += (
            clean and b not in reference.contained and b not in reference.near
        )
    print(dict(keys))


def disagreement(items: list[Request]) -> None:
    """Locate changed answers at joined words or at separately written words."""
    classes: dict[str, list[Request]] = defaultdict(list)
    for q in items:
        row = q.row
        if row["joint"] == row["again"]:
            raise ValueError("Unchanged prediction in disagreement panel")
        if row["joint"] == row["attached"]:
            classes["separate"].append(q)
        elif row["attached"] == row["again"]:
            classes["joined"].append(q)
        else:
            classes["mixed"].append(q)
    for key, cases in sorted(classes.items()):
        agreed = [q for q in cases if q.accepted]
        print(
            key,
            len(cases),
            "agreed",
            len(agreed),
            {
                m: sum(q.matches(m) for q in agreed)
                for m in ("joint", "attached", "same", "again", "checked")
            },
        )


def reachable(q: Request) -> bool:
    """Check the reference against every allowed interior position after prediction."""
    h, *body = q.row["source"].casefold().split()[:-1]
    return q.accepted and any(
        fingerprint((*body[:i], h, *body[i:], ".")) == q.a for i in range(1, len(body))
    )


def fresh(items: list[Request]) -> None:
    """Inspect paired gains, contributor concentration and the return ceiling."""
    for direction, batch in directions(items):
        accepted = [q for q in batch if q.accepted]
        selected = "peak" if direction == "tell" else "letters"
        for ck in (True, False):
            rows = [q for q in accepted if (q.row["owner"] == "CK") == ck]
            print(
                "fresh",
                selected,
                "CK" if ck else "other",
                sum(q.matches(selected) for q in rows),
                len(rows),
            )
        if direction == "tell":
            possible = [q for q in accepted if reachable(q)]
            multiple = [q for q in possible if len(q.row["source"].split()) > 4]
            print("reachable", len(possible), "with a choice", len(multiple))
            for method in methods(batch):
                print(
                    method,
                    "reachable",
                    sum(q.matches(method) for q in possible),
                    "choice",
                    sum(q.matches(method) for q in multiple),
                    "peak only",
                    sum(
                        q.matches(selected) and not q.matches(method) for q in accepted
                    ),
                    "other only",
                    sum(
                        q.matches(method) and not q.matches(selected) for q in accepted
                    ),
                )


def paired_movements(items: list[Request]) -> None:
    """Separate cases with two eligible movers from those with one."""
    book = Observations("full")
    groups: dict[str, list[Request]] = defaultdict(list)
    for q in items:
        if q.row["direction"] == "ask":
            groups[q.row["component"]].append(q)
    counts = Counter[tuple[int, str]]()
    for group in groups.values():
        first, second = group
        sizes = [
            len(locations(tuple(q.row["source"].casefold().split()[:-1]), book.mobile))
            for q in (first, second)
        ]
        for method in ("earliest", "last", "inside"):
            counts[(min(sizes), method)] += first.matches(method) and second.matches(
                method
            )
        counts[(min(sizes), "paired")] += 1
    print("both under each minimum number of movers", counts)


def main() -> None:
    """Scan all text once, then inspect incoming and outgoing forms separately."""
    rules = {
        "test": "again",
        "challenge": "again",
        "revision": "limited",
        "fresh": "peak",
        "changes": "again",
        "series": "inside",
    }
    reports = {split: scores(split) for split in rules}
    fresh(reports["fresh"])
    paired_movements(reports["series"])
    reference = Lookup()
    groups = set()
    for name, cases in reports.items():
        method = rules[name]
        for q in cases:
            a, b, c = forms(q, method)
            reference.add(a)
            reference.add(b)
            reference.add(c, complete=False)
            if name not in {"changes", "series"}:
                if q.row["component"] in groups:
                    raise ValueError("Repeated component")
                groups.add(q.row["component"])
    print("distinct held-out components", len(groups))
    reference.scan()
    for name, cases in reports.items():
        for direction, sample in directions(cases):
            print(name, direction, rules[name])
            novelty(reference, sample, rules[name])
            if name == "challenge":
                disagreement(sample)


if __name__ == "__main__":
    main()
