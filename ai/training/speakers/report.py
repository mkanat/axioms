"""Diagnostics for open writing, inferred roles and held-out terminal marks."""

from __future__ import annotations

from collections import Counter, defaultdict
from math import sqrt
from statistics import fmean
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.speech.prepare import DEST

from .observe import END, ENTER, OPENING, RETURN, SIDES, STEPS

if TYPE_CHECKING:
    from collections.abc import Callable, Hashable

    from .observe import Row, Words
    from .write import Openings, Options, Output


class Trial(NamedTuple):
    """Alternative forecasts on one held opening."""

    row: Row
    guess: str
    output: Output
    all_years: Options
    house: Options

    def record(self) -> str:
        """Record enough to check scores against the immutable source rows."""
        first = self.output.first
        return "\t".join(
            (
                str(self.row.row),
                self.guess,
                str(first.width),
                first.returning,
                first.entering,
                first.personal,
                first.front,
                str(int(first.repeats)),
                self.all_years.direct,
                self.all_years.choose(self.row.pattern),
                self.house.direct,
                self.house.choose(self.row.pattern),
                " ".join(self.output.direct),
                " ".join(self.output.ordered),
                " ".join(self.output.inferred),
            )
        )

    def answers(self) -> tuple[str, ...]:
        """Report all first-position controls in the same order."""
        role = self.row.pattern
        o = self.output.first
        other = RETURN if role == ENTER else ENTER
        return (
            o.direct,
            o.choose(role),
            o.choose(other),
            o.personal,
            o.choose(role) if o.repeats else o.direct,
            self.all_years.direct,
            self.all_years.choose(self.row.pattern),
            self.house.direct,
            self.house.choose(role),
            o.front,
            o.choose(self.guess),
            o.choose(self.guess) if o.repeats else o.direct,
        )


def counts(name: str, sample: list[Trial], at: int) -> None:
    """Compare first-position hits and distinguish wins from offsets."""
    results = [0] * 12
    wins = losses = 0
    for trial in sample:
        actual = trial.row.words[at]
        for i, word in enumerate(trial.answers()):
            results[i] += int(word == actual)
        plain = trial.output.direct[0] == actual
        split = trial.output.ordered[0] == actual
        wins += int(split and not plain)
        losses += int(plain and not split)
    print(name, len(sample), *results, wins, losses)


def intervals(
    sample: list[Trial], at: int, group: Callable[[Row], str], name: str
) -> None:
    """Show paired differences and delete-one-block jackknife standard errors."""
    blocks: dict[str, list[int]] = defaultdict(lambda: [0, 0, 0])
    for trial in sample:
        r = trial.row
        block = blocks[group(r)]
        block[0] += 1
        for j, answer in enumerate((trial.output.ordered, trial.output.inferred), 1):
            block[j] += int(answer[0] == r.words[at]) - int(
                trial.output.direct[0] == r.words[at]
            )
    n = len(sample)
    m = len(blocks)
    for i, label in enumerate(("ordered", "inferred"), 1):
        total = sum(b[i] for b in blocks.values())
        omitted = [(total - b[i]) / (n - b[0]) for b in blocks.values()]
        mean = fmean(omitted)
        se = sqrt((m - 1) / m * sum((x - mean) ** 2 for x in omitted))
        print(
            "Change pp",
            label,
            name,
            m,
            f"{100 * total / n:.3f}",
            "SE",
            f"{100 * se:.3f}",
        )


def controls(
    sample: list[Trial], at: int, group: Callable[[Row], Hashable], name: str
) -> None:
    """Average over blocks represented on both sides, including a permutation check."""
    blocks: dict[Hashable, list[Trial]] = defaultdict(list)
    for trial in sample:
        blocks[group(trial.row)].append(trial)
    rates: list[tuple[float, float, float]] = []
    represented = 0
    for items in blocks.values():
        n = len(items)
        a = sum(t.row.pattern == RETURN for t in items)
        if a in {0, n}:
            continue
        represented += n
        plain = true = shuffled = 0
        for t in items:
            gold = t.row.words[at]
            o = t.output.first
            plain += o.direct == gold
            true += o.choose(t.row.pattern) == gold
            # Exact expectation over assignments of these n observed labels
            # to these n prompts. The counts in the block never change.
            shuffled += a * (o.returning == gold) + (n - a) * (o.entering == gold)
        rates.append((plain / n, true / n, shuffled / n**2))
    if rates:
        macro = [f"{100 * fmean(v):.3f}" for v in zip(*rates, strict=True)]
        print("Blocked", name, len(rates), represented, *macro)


def novel(sample: list[Trial], at: int) -> tuple[list[Trial], set[Words]]:
    """Check the opening and the six later positions across all training turns."""
    width = min(at, 8)
    unseen = {t.row.words[:width] for t in sample}
    tails = {
        words
        for t in sample
        for words in (t.output.direct, t.output.ordered, t.output.inferred)
    }
    with (DEST / "train.txt").open(encoding="utf-8") as stream:
        for line in stream:
            words = line.split(maxsplit=at + STEPS)
            unseen.discard(tuple(w.casefold() for w in words[:width]))
            tails.discard(tuple(w.casefold() for w in words[at : at + STEPS]))
    return [t for t in sample if t.row.words[:width] in unseen], tails


def spans(sample: list[Trial], at: int) -> None:
    """Score uninterrupted generated positions before End, without teacher input."""
    for width in (2, STEPS):
        live = direct = ordered = inferred = 0
        for t in sample:
            target = t.row.words[at : at + width]
            if END in target or len(target) < width:
                continue
            live += 1
            direct += t.output.direct[:width] == target
            ordered += t.output.ordered[:width] == target
            inferred += t.output.inferred[:width] == target
        print("Exact", width, live, direct, ordered, inferred)


def scores(sample: list[Trial], at: int) -> None:
    """Show methods, subsets and the amount of conflicting evidence."""
    print(
        "n pooled ordered reversed personal stable allYearsPooled allYearsOrdered housePooled houseOrdered front inferred stableInferred wins losses"
    )
    counts("All", sample, at)
    counts(
        "Letters",
        [
            t
            for t in sample
            if any(c.isalpha() for c in t.row.words[at]) and t.row.words[at] != END
        ],
        at,
    )
    fresh, unseen = novel(sample, at)
    counts("New opening", fresh, at)
    counts("Repeated preference", [t for t in sample if t.output.first.repeats], at)
    for label in SIDES:
        counts(label, [t for t in sample if t.row.pattern == label], at)
    for house in ("commons", "lords"):
        counts(house, [t for t in sample if t.row.chamber == house], at)
    print("Widths", *sorted(Counter(t.output.first.width for t in sample).items()))
    print(
        "Change at all",
        sum(t.output.ordered[0] != t.output.direct[0] for t in sample),
        "After stability check",
        sum(
            t.output.ordered[0] != t.output.direct[0] and t.output.first.repeats
            for t in sample
        ),
    )
    print("End at first", sum(t.row.words[at] == END for t in sample))
    spans(sample, at)
    for label in ("direct", "ordered", "inferred"):
        tails: list[Words] = [getattr(t.output, label) for t in sample]
        print(
            "New at this position",
            label,
            sum(seq in unseen and END not in seq for seq in tails),
            sum(END not in seq for seq in tails),
        )
    intervals(sample, at, lambda r: r.person, "person")
    intervals(sample, at, lambda r: r.debate, "debate")
    print("Blocked groups turns pooled% ordered% permuted%")
    controls(sample, at, lambda r: r.person, "person")
    controls(sample, at, lambda r: r.debate, "debate")
    controls(sample, at, lambda r: (r.chamber, r.words[:at]), "house+opening")


def openings(language: Openings, old: list[Row], held: list[Row]) -> None:
    """Check inference with the speaker positions withheld from the lookup."""
    # Keep at least one more Mass beyond the visible opening.
    rows = [r for r in held if len(r.words) > OPENING + 1]
    known = {r.words[:OPENING] for r in old if r.pattern in SIDES}
    guesses: dict[int, str] = {}
    flipped: dict[int, str] = {}
    for r in rows:
        words = r.words[:OPENING]
        guesses[r.row] = language.infer(words, r.person)
        flipped[r.row] = language.infer(words[::-1], r.person)
    print("Opening g=return, g=enter, abstain, correct reversed, abstain reversed")
    for code in SIDES:
        cases = [r for r in rows if r.pattern == code]
        for name, group in (
            ("all", cases),
            ("unseen", [r for r in cases if r.words[:OPENING] not in known]),
        ):
            n = Counter(guesses[r.row] for r in group)
            print(
                code,
                name,
                len(group),
                n[RETURN],
                n[ENTER],
                n[""],
                sum(flipped[r.row] == code for r in group),
                sum(not flipped[r.row] for r in group),
            )
    print("Endpoint by inferred side excluding visible ?, nR ?R nE ?E n0 ?0")
    for code in (*SIDES, "ABACD", "ABCAD", "ABCDE", "ABABA", "all other"):
        subset = [
            r
            for r in rows
            if (r.pattern == code if code != "all other" else r.pattern not in SIDES)
            and "?" not in r.words[:OPENING]
        ]
        totals: list[int] = []
        for side in (*SIDES, ""):
            aligned = [r for r in subset if guesses[r.row] == side]
            totals.extend((len(aligned), sum(r.last == "?" for r in aligned)))
        print(code, *totals)


def paired(
    rows: list[Row], a: str, group: Callable[[Row], Hashable], label: str
) -> None:
    """Give each shared block equal weight and both sides equal standing."""
    parts: dict[Hashable, list[int]] = defaultdict(lambda: [0, 0, 0, 0])
    for r in rows:
        if r.pattern in {a, ENTER}:
            pair = parts[group(r)]
            i = 0 if r.pattern == a else 2
            pair[i] += 1
            pair[i + 1] += r.last == "?"
    common = [(x / n, y / m, n, m) for n, x, m, y in parts.values() if n and m]
    if common:
        print(
            "Paired",
            a,
            label,
            len(common),
            sum(v[2] for v in common),
            sum(v[3] for v in common),
            f"{100 * fmean(v[0] for v in common):.3f}",
            f"{100 * fmean(v[1] for v in common):.3f}",
            sum(v[1] > v[0] for v in common),
            sum(v[1] < v[0] for v in common),
        )


def endings(held: list[Row], part: str) -> None:
    """Inspect reference labels only after the forecasts are complete."""
    chairs: set[int] = set()
    headings: dict[int, str] = {}
    with (DEST / f"{part}.roles").open(encoding="utf-8") as stream:
        for i, line in enumerate(stream):
            _, role, _, heading = line.rstrip("\n").split("\t")
            headings[i] = heading.casefold()
            if role == "chair":
                chairs.add(i)
    print("Endpoints pattern n ? chairs regular? distinct-speakers")
    for code in (*SIDES, "ABACD", "ABCAD", "ABCBC"):
        group = [r for r in held if r.pattern == code]
        print(
            code,
            len(group),
            sum(r.last == "?" for r in group),
            sum(r.row in chairs for r in group),
            sum(r.last == "?" and r.row not in chairs for r in group),
            len({r.person for r in group}),
        )
    print("Paired against ABCBD. blocks nA nB ?A% ?B% B>A B<A")
    for a in (RETURN, "ABACD", "ABCAD", "ABCBC"):
        paired(held, a, lambda r: r.person, "person")
        paired(held, a, lambda r: (r.person, r.date[:7]), "person+month")
        paired(held, a, lambda r: r.debate, "debate")
        paired(
            [r for r in held if headings[r.row]],
            a,
            lambda r: (r.person, headings[r.row]),
            "person+heading",
        )
        paired(
            [r for r in held if len(r.words) > 6],
            a,
            lambda r: (r.chamber, r.words[:5]),
            "house+opening",
        )
    lookup = {r.row: r for r in held}
    adjacent = [
        (prev, r)
        for r in held
        if r.pattern == RETURN
        and (prev := lookup.get(r.row - 1)) is not None
        and prev.pattern == ENTER
        and prev.debate == r.debate
    ]
    print(
        "Adjacent pairs",
        len(adjacent),
        "enter ?",
        sum(a.last == "?" for a, b in adjacent),
        "return ?",
        sum(b.last == "?" for a, b in adjacent),
    )
