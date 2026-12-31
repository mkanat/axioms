"""Only after saving all choices, identify a valid split and apply the external key."""

from __future__ import annotations

from collections import Counter, defaultdict
from itertools import batched
from typing import TYPE_CHECKING, NamedTuple

from ai.training.lexicon.examples import assess, report
from ai.training.lexicon.examples.check.propose import ORDERS, WORK
from ai.training.lexicon.examples.positions import cases, codes
from ai.training.readings.corpus import OUT as READINGS

if TYPE_CHECKING:
    from collections.abc import Iterator
    from typing import TextIO

    from ai.training.lexicon.examples.assess import Codes, Record, Scores

MATCH = (
    "same",
    "raw",
    "signed",
    "near",
    "mirror",
    "opposite",
    "rotate",
    "sizes",
    "then_signed",
    "then_raw",
    "then_rotate",
)
END = (
    "direct",
    "own",
    "match",
    "sum",
    "sum_actual",
    "sum_other",
    "then_own",
    "then_sum",
)
DIFF_MATCH = (
    ("then_signed", "same"),
    ("then_signed", "then_raw"),
    ("then_signed", "then_rotate"),
    ("signed", "opposite"),
    ("signed", "mirror"),
    ("mirror", "opposite"),
)
DIFF_END = (
    ("then_own", "direct"),
    ("then_own", "then_sum"),
    ("sum", "own"),
    ("sum_actual", "sum_other"),
)


class Answer(NamedTuple):
    """One pair of decisions and the applicable observations."""

    match: Scores
    end: Scores
    info: Record
    unseen: bool


def saved(file: str) -> Codes:
    """Read integer predictions and check each question occurs once."""
    result: Codes = {}
    with (WORK / file).open(encoding="ascii") as f:
        names = next(f).split()[1:]
        for row in f:
            n, *values = map(int, row.split())
            if n in result:
                raise ValueError("Unexpected repeated record")
            result[n] = dict(zip(names, values, strict=True))
    return result


def preferred(
    labels: tuple[int, ...], trials: tuple[tuple[int, ...], ...]
) -> tuple[int, int]:
    """Take the first valid assignment already recorded in the presentation order."""
    if sorted(Counter(labels).values()) != [2, 2] or sorted(
        row[2] for row in trials
    ) != [0, 1, 2]:
        raise ValueError("Expected two pairs, three possible layouts")
    kept = []
    for n, _, k in trials:
        sign = assess.orientation([labels[i] for i in ORDERS[k]])
        if sign:
            kept.append((n, sign))
    if len(kept) != 2:
        raise ValueError("Should have two valid layouts")
    return kept[0]


def layouts() -> Iterator[tuple[int, int]]:
    """Select a split without inspecting alternatives, predictions or continuation text."""
    answers: dict[int, tuple[int, ...]] = {}
    pages: set[int] = set()
    with (READINGS / "test.0.keys").open(encoding="ascii") as f:
        for n, block in enumerate(batched(f, 4), 1):
            rows = [list(map(int, line.split())) for line in block]
            for row in rows:
                if row[0] in pages:
                    raise ValueError("Repeated source")
                pages.add(row[0])
            answers[n] = tuple(r[-1] for r in rows)
    with (WORK / "layouts.tsv").open(encoding="ascii") as f:
        for trial in batched(f, 3):
            records = tuple(tuple(map(int, line.split())) for line in trial)
            if len({r[1] for r in records}) != 1:
                raise ValueError("Mismatched source")
            yield preferred(answers.pop(records[0][1]), records)


def checked_offers() -> dict[int, int]:
    """Verify each continuation and hidden view against its full window."""
    with (WORK / "offers.tsv").open(encoding="ascii") as f:
        truth = {
            n: 1 - 2 * answer for n, answer in (map(int, row.split()) for row in f)
        }
    alpha = codes(WORK / "alphabetic.tsv")
    prefix = {q.n: q for q in cases(WORK, prefix=True)}
    if truth.keys() != prefix.keys():
        raise ValueError("Missing prefix")
    for case in cases(WORK, prefix=False):
        a, b = (dict(r)[1] for r in case.uses[2:])
        required = a != b and a in alpha and b in alpha
        if (case.n in prefix) != required:
            raise ValueError("Incorrect offer selection")
        if required:
            q = prefix.pop(case.n)
            left = tuple(
                tuple((d, u) for d, u in row if -5 <= d < 0) for row in case.uses
            )
            if (
                q.x != case.x
                or q.uses != left
                or q.offers != ((a, b) if truth[case.n] == 1 else (b, a))
            ):
                raise ValueError("Source and continuation disagree")
    if prefix:
        raise ValueError("Unused prefixes")
    return truth


def linked() -> Iterator[Answer]:
    """Look up only the preselected split for each distinct central spelling."""
    selection = list(layouts())
    matches = saved("match.matrix.tsv")
    endings = saved("end.matrix.tsv")
    support = saved("support.matrix.tsv")
    extra = saved("linked.tsv")
    truth = checked_offers()
    if (
        matches.keys() != support.keys()
        or matches.keys() != extra.keys()
        or endings.keys() != truth.keys()
    ):
        raise ValueError("Inconsistent question sets")
    for n, sign in selection:
        key = assess.Key(
            n,
            "linked",
            sign,
            truth.get(n, 0),
            checked=False,
            source="linked",
            screen=False,
            strict=False,
        )
        raw, info = matches[n], extra[n]
        raw["opposite"] = info["opposite"]
        pairs, end = assess.score(raw, endings.get(n, {}), key)
        yield Answer(pairs, end, info, not support[n]["observed"])


def original() -> Iterator[tuple[Answer, bool, bool]]:
    """Add the one-sided check to earlier saved decisions without changing them."""
    info = saved("original.tsv")
    for r in assess.results():
        record = info[r.key.n]
        value = r.key.match * record["opposite"]
        r.match["opposite"] = (value, value)
        yield (
            Answer(r.match, r.ending, record, not r.support["observed"]),
            r.key.screen,
            r.key.strict,
        )


def combine(scores: Scores, base: str, rules: tuple[str, ...]) -> Scores:
    """Only consult the alternatives on direct ties."""
    given = scores[base]
    if given[0] != given[1]:
        raise ValueError("Expected one direct deterministic choice")
    return {
        **scores,
        **{
            "then_" + rule: given if given != (0, 0) else scores[rule] for rule in rules
        },
    }


def result(
    group: str, task: str, items: list[Scores], rates: TextIO, diffs: TextIO
) -> None:
    """Show choices among ties and on the full question set."""
    if not items:
        return
    names, comparisons = (MATCH, DIFF_MATCH) if task == "match" else (END, DIFF_END)
    basis = names[0]
    for subset in ("all", "tied"):
        part = [i for i in items if subset == "all" or i[basis] == (0, 0)]
        if not part:
            continue
        for name in names:
            choices = [r[name] for r in part]
            counts = [sum(t.count(v) for t in choices) / 2 for v in (1, 0, -1)]
            values = [report.credit(c) for c in choices]
            print(
                group,
                task,
                subset,
                name,
                len(part),
                *(f"{x:g}" for x in counts),
                *report.percentages(values),
                sep="\t",
                file=rates,
            )
        for a, b in comparisons:
            delta = [report.credit(r[a]) - report.credit(r[b]) for r in part]
            print(
                group,
                task,
                subset,
                a,
                b,
                len(part),
                sum(x > 0 for x in delta),
                delta.count(0),
                sum(x < 0 for x in delta),
                *report.percentages(delta),
                sep="\t",
                file=diffs,
            )


def record() -> None:
    """Report the question counts, every vote and paired effects by source."""
    groups: dict[str, list[Answer]] = defaultdict(list)
    for case, screen, strict in original():
        groups["dictionary"].append(case)
        if screen:
            groups["screen"].append(case)
        if strict:
            groups["strict"].append(case)
    for case in linked():
        groups["linked"].append(case)
        if case.unseen:
            groups["unseen"].append(case)
    dest = WORK / "reports"
    dest.mkdir(exist_ok=True)
    with (
        (dest / "coverage.tsv").open("w", encoding="ascii") as counts,
        (dest / "rates.tsv").open("w", encoding="ascii") as rates,
        (dest / "differences.tsv").open("w", encoding="ascii") as diffs,
    ):
        print(
            "group n eligible registered unseen offers registered_offers".replace(
                " ", "\t"
            ),
            file=counts,
        )
        print(
            "group task subset method n right ties wrong pct lo hi".replace(" ", "\t"),
            file=rates,
        )
        print(
            "group task subset a b n better same worse a_minus_b lo hi".replace(
                " ", "\t"
            ),
            file=diffs,
        )
        for group, rows in groups.items():
            print(
                group,
                len(rows),
                sum(r.info["eligible"] for r in rows),
                sum(r.info["retained"] for r in rows),
                sum(r.unseen for r in rows),
                sum(bool(r.end) for r in rows),
                sum(r.info["common"] for r in rows),
                sep="\t",
                file=counts,
            )
            result(
                group,
                "match",
                [combine(r.match, "same", ("signed", "raw", "rotate")) for r in rows],
                rates,
                diffs,
            )
            for task in ("end", "common"):
                selected = [
                    combine(r.end, "direct", ("own", "sum"))
                    for r in rows
                    if r.end and (task == "end" or r.info["common"])
                ]
                result(group, task, selected, rates, diffs)


if __name__ == "__main__":
    record()
