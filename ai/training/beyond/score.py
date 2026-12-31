"""Generate anonymous displays and score independent readings of exact text."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
from typing import NamedTuple

from ai.training.beyond.study import METHODS, OUT, PAIRED, PANELS, Record
from ai.training.completion.evaluate import key

type Scores = dict[str, tuple[str, str]]
type Rows = dict[str, list[Record]]


def rows(panel: str) -> Rows:
    """Pair an intact first sentence with a displaced second as a control."""
    found: Rows = defaultdict(list)
    for raw in (OUT / (panel + ".tsv")).read_text(encoding="utf-8").splitlines():
        row = Record(*raw.split("\t"))
        found[row.method].append(row)
    if tuple(found) != METHODS or len({len(v) for v in found.values()}) != 1:
        raise ValueError("Incomplete methods")
    originals = found["hold"]
    if panel in PAIRED and len(originals) != 40:
        raise ValueError("Expected twenty pairs of openings")
    if panel != "dev":
        extra = (OUT / f"length-{panel}.tsv").read_text(encoding="utf-8").splitlines()
        for original, raw in zip(originals, extra, strict=True):
            control = Record(*raw.split("\t"))
            if (control.case, control.prompt, control.method) != (
                original.case,
                original.prompt,
                "length",
            ):
                raise ValueError("Mismatched length control")
            if control.second:
                for a, b in zip(
                    (control.first, control.second),
                    (original.first, original.second),
                    strict=True,
                ):
                    if len(a.split()) != len(b.split()) or a.split().index(
                        ","
                    ) != b.split().index(","):
                        raise ValueError("Incorrect piece lengths")
            found["length"].append(control)
    for j, row in enumerate(originals):
        pos = j + 11
        if panel in PAIRED:
            flip = int(key(f"{panel}/{j // 2}"), 16) % 2
            pos = (j + 14) ^ flip
        other = originals[pos % len(originals)]
        found["swap"].append(
            row._replace(
                method="swap",
                second=other.second if row.second else "",
                sites="",
                reuse="",
            )
        )
    return found


class Question(NamedTuple):
    """A display and its correct assignment or a reason to exclude it."""

    text: str
    answer: str


def changed(a: Record, b: Record) -> tuple[str, str]:
    """Recover the single manipulated Mass for scoring only."""
    (pair,) = [
        (x, y)
        for x, y in zip(
            a.prompt.casefold().split(), b.prompt.casefold().split(), strict=True
        )
        if x != y
    ]
    return pair


def question(a: Record, b: Record) -> Question:
    """Withhold sentence one and reject even accidental copies of a changed Mass."""
    if not a.second or not b.second:
        return Question("", "missing")
    if a.second == b.second:
        return Question("", "identical")
    if set(changed(a, b)).intersection((a.second + " " + b.second).split()):
        return Question("", "literal")
    prompts = sorted((a.prompt, b.prompt))
    tails = sorted((a.second, b.second))
    identity = key("\t".join([*prompts, *tails]))
    if int(key("first" + identity), 16) % 2:
        prompts.reverse()
    if int(key("second" + identity), 16) % 2:
        tails.reverse()
    direct = (prompts[0] == a.prompt) == (tails[0] == a.second)
    return Question("\t".join([*prompts, *tails]), "S" if direct else "X")


def register(displays: dict[str, str], text: str) -> None:
    """Deduplicate text across prompts and methods."""
    if text and displays.setdefault(key(text), text) != text:
        raise ValueError("ID collision")


def displays() -> tuple[dict[str, str], dict[str, str]]:
    """Keep the two tasks separate."""
    whole: dict[str, str] = {}
    match: dict[str, str] = {}
    for panel in PANELS:
        for records in rows(panel).values():
            for row in records:
                register(whole, row.display)
            if panel in PAIRED:
                for a, b in zip(records[::2], records[1::2], strict=True):
                    register(match, question(a, b).text)
    return whole, match


def blind() -> None:
    """Split the sorted displays into reading sets, with no keys alongside."""
    whole, match = displays()
    for task, values, batches in (("whole", whole, 8), ("match", match, 1)):
        print(task, len(values))
        for n in range(batches):
            (OUT / f"{task}{n}.tsv").write_text(
                "".join(f"{k}\t{values[k]}\n" for k in sorted(values)[n::batches]),
                encoding="utf-8",
            )


def valid(code: str) -> bool:
    """Require the component judgments for a positive whole-passage reading."""
    return (
        len(code) == 5
        and set(code) <= {"0", "1"}
        and code[2] <= code[0]
        and code[3] <= min(code[:2])
        and code[4] <= min(code[:4])
    )


def ratings(task: str, expected: dict[str, str]) -> Scores:
    """Require an exact correspondence between displayed texts and ratings."""
    result: Scores = {}
    path = Path(__file__).with_name(task + ".tsv")
    for raw in path.read_text(encoding="utf-8").splitlines():
        label, a, b, *reasons = raw.split("\t")
        if task.endswith("whole"):
            for code, reason in zip((a, b), reasons, strict=True):
                if not valid(code) or (code[4] == "1" and reason in {"-", ""}):
                    raise ValueError(f"Invalid reading of {label}")
        elif task == "carry":
            for code, reason in zip((a, b), reasons, strict=True):
                if (
                    code not in {"000", "010", "100", "110", "111"}
                    or (code == "111" and not 4 <= len(reason.split()) <= 16)
                    or (code != "111" and reason != "-")
                ):
                    raise ValueError(f"Invalid local reading of {label}")
        elif task == "order-strict":
            if (
                not {a, b} <= {"Y", "N"}
                or len(reasons) != 2
                or not all(4 <= len(reason.split()) <= 18 for reason in reasons)
            ):
                raise ValueError(f"Invalid audit of {label}")
        elif not {a, b} <= {"S", "X", "?"} or reasons:
            raise ValueError("Invalid match")
        if label in result:
            raise ValueError("Duplicate rating")
        result[label] = a, b
    if result.keys() != expected.keys():
        raise ValueError(f"Displays differ from {path}")
    print(task, len(result), "exact agreement", sum(a == b for a, b in result.values()))
    return result


def evaluate(records: list[Record], whole: Scores) -> Counter[str]:
    """Use both readings for credit. Count any failure to construct separately."""
    counts: Counter[str] = Counter()
    for row in records:
        counts["n"] += 1
        counts["origin"] += bool(row.x)
        counts["next"] += bool(row.y)
        counts["first"] += bool(row.first)
        if not row.second:
            continue
        counts["full"] += 1
        a, b = whole[key(row.display)]
        for name, u, v in zip(
            ("s1", "s2", "prefix", "follow", "all"), a, b, strict=True
        ):
            counts[name] += u == v == "1"
        counts["both"] += a[:2] == b[:2] == "11"
        counts["either"] += a[4] == "1" or b[4] == "1"
    return counts


def assign(records: list[Record], scores: Scores, whole: Scores) -> Counter[str]:
    """Separate exclusions, agreements, reversals and uncertain readings."""
    result: Counter[str] = Counter()
    for a, b in zip(records[::2], records[1::2], strict=True):
        result["pairs"] += 1
        result["origin changed"] += a.x != b.x
        result["used both"] += (a.x, b.x) == changed(a, b)
        text, answer = question(a, b)
        if not text:
            result[answer] += 1
            continue
        u, v = scores[key(text)]
        if u == v == answer:
            result["right"] += 1
            passed = sum(whole[key(r.display)] == ("11111", "11111") for r in (a, b))
            result["coherent prompts"] += passed
            result["coherent pairs"] += passed == 2
        elif u == v and u != "?":
            result["reversed"] += 1
        else:
            result["unclear"] += 1
    return result


def reuse(records: list[Record]) -> tuple[int, str, str, str]:
    """Calculate reuse over sentence bodies and over the two joined sentences."""
    words = []
    one = []
    pair = []
    for row in records:
        if not row.reuse:
            continue
        a, b, total = map(int, row.reuse.split(","))
        left = row.first.split()[:-1]
        right = row.second.split()[:-1]
        words.append(sum(x.isalpha() for x in left + right))
        one.extend((a / len(left), b / len(right)))
        pair.append(total / (len(left) + len(right) + 1))
    return len(words), f"{mean(words):.2f}", f"{mean(one):.2%}", f"{mean(pair):.2%}"


def compare(
    originals: list[Record], other: list[Record], scores: Scores
) -> Counter[str]:
    """Count matched attempts, then gains and losses for the first arm."""
    result: Counter[str] = Counter()
    for a, b in zip(originals, other, strict=True):
        if not a.second or not b.second:
            continue
        result["shared"] += 1
        u, v = scores[key(a.display)], scores[key(b.display)]
        for name, columns in (
            ("both", slice(0, 2)),
            ("second", slice(1, 2)),
            ("follow", slice(3, 4)),
            ("all", slice(4, 5)),
        ):
            p = all("0" not in s[columns] for s in u)
            q = all("0" not in s[columns] for s in v)
            result[f"{name} gained"] += p and not q
            result[f"{name} lost"] += q and not p
    return result


def main() -> None:
    """Score both independent panels, the natural openings and pooled results."""
    full, match = displays()
    whole, scores = ratings("whole", full), ratings("match", match)
    combined: Rows = defaultdict(list)
    for panel in PANELS:
        for method, records in rows(panel).items():
            if panel != "lead":
                combined[method].extend(records)
            print(panel, method, dict(evaluate(records, whole)))
            if panel in PAIRED:
                print("matching", dict(assign(records, scores, whole)))
    for method, records in combined.items():
        print("total", method, dict(evaluate(records, whole)))
        print("original pairs", dict(assign(records[:80], scores, whole)))
        if method != "swap":
            print("reuse", reuse(records))
        if method != "hold":
            print("matched", compare(combined["hold"], records, whole))
    print("repeat vs move", compare(combined["repeat"], combined["move"], whole))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blind", action="store_true")
    if parser.parse_args().blind:
        blind()
    else:
        main()
