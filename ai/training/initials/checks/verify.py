"""Rebuild prefix-only decisions and compare each with the archived writer."""

from __future__ import annotations

from collections import Counter, defaultdict
from contextlib import ExitStack
from fractions import Fraction
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from collections.abc import Iterator

ROOT = Path("tmp/symbols")
CORPUS = ROOT / "articles"
ARCHIVE = ROOT / "initials"
WORK = ROOT / "initial-audit"
SPLITS = ("dev", "test")
END = "<paragraph-end>"


def check(label: object, actual: object, expected: object) -> None:
    """Stop on the first different witness."""
    if actual != expected:
        raise ValueError(f"{label!r}: recovered {actual!r}, archived {expected!r}")


def sign(w: str) -> str:
    """Retain ASCII initial case only."""
    if "A" <= w[0] <= "Z":
        return "U"
    return "l" if "a" <= w[0] <= "z" else "."


def letters(w: str) -> bool:
    """Test the alphabet and length independently of the spelling's case."""
    return 2 <= len(w) <= 7 and w.isascii() and w.isalpha()


class Vocabulary(NamedTuple):
    """Read omissions and spelling membership from the raw training scan."""

    omit: set[str]
    exact: set[str]
    folded: set[str]


def vocabulary() -> Vocabulary:
    """Check all omission counts and both training spelling sets."""
    with (WORK / "interior").open(encoding="utf-8") as f:
        interior = {int(i): (int(a), int(b)) for i, a, b in map(str.split, f)}
    counts = {}
    exact = set()
    folded = set()
    with (WORK / "words").open(encoding="utf-8") as f:
        for i, line in enumerate(f):
            w = line.removesuffix("\n")
            if i in interior:
                counts[w] = interior[i]
            if letters(w) and w.isupper():
                exact.add(w)
            lower = w.casefold()
            if letters(lower):
                folded.add(lower.upper())
    omit = {w for w, (a, b) in counts.items() if b >= 10 and b > a}
    with (ARCHIVE / "changes.tsv").open(encoding="utf-8") as f:
        for w, a, b in map(str.split, f):
            check(w, counts.pop(w), (int(a), int(b)))
    check("missing interior counts", len(counts), 0)
    with (ARCHIVE / "train.short").open(encoding="utf-8") as f:
        for line, wanted in zip(f, sorted(exact), strict=True):
            check("capital", wanted, line.split()[0])
    with (ARCHIVE / "folded").open(encoding="utf-8") as f:
        for line, wanted in zip(f, sorted(folded), strict=True):
            check("folded", wanted, line.rstrip("\n"))
    print(
        "interior",
        len(interior),
        "marked",
        Counter(map(sign, omit)),
        "capitals",
        len(exact),
        "folded",
        len(folded),
        flush=True,
    )
    return Vocabulary(omit, exact, folded)


class Opening(NamedTuple):
    """A complete test item. The writer receives only prior."""

    row: int
    col: int
    prior: list[str]
    first: str
    pair: str
    form: str


def marks(path: Path) -> Iterator[Opening]:
    """Emit even empty prompts and terminal marks, within one paragraph."""
    with path.open(encoding="utf-8") as f:
        for row, line in enumerate(f):
            if "(" not in line:
                continue
            words = line.split()
            for col, w in enumerate(words):
                if w == "(":
                    future = [*words[col + 1 : col + 3], END][:2]
                    z = future[0]
                    form = z if future[-1] == ")" and letters(z) and z.isupper() else ""
                    yield Opening(
                        row,
                        col,
                        words[max(0, col - 10) : col],
                        z,
                        " ".join(future),
                        form,
                    )


class Vote(NamedTuple):
    """One plurality and its lexically earliest spelling."""

    n: int = 0
    ties: int = 0
    word: str = ""


class Column(NamedTuple):
    """Four outcomes and their separate denominators."""

    total: int = 0
    z: Vote = Vote()
    pair: Vote = Vote()
    forms: int = 0
    short: Vote = Vote()
    matches: int = 0
    mask: Vote = Vote()


def keys(prior: list[str]) -> Iterator[str]:
    """Make one key for each literal suffix length."""
    for width in range(1, 4):
        yield " ".join(prior[-width:])


type Tables = list[dict[str, Column]]


def archive() -> Tables:
    """Verify every training column. Load only visible literal keys to save space."""
    lookup: list[set[str]] = [set() for _ in range(3)]
    for split in SPLITS:
        for e in marks(CORPUS / f"{split}.txt"):
            for wanted, key in zip(lookup, keys(e.prior), strict=True):
                wanted.add(key)
    tables: Tables = []
    for n, name in enumerate(("revised", "one", "two", "three")):
        table: dict[str, Column] = {}
        tables.append(table)
        with ExitStack() as stack:
            files = [
                stack.enter_context(
                    (ARCHIVE / f"{name}.{suffix}").open(encoding="utf-8")
                )
                for suffix in ("z", "pair", "w", "mask")
            ]
            rows = stack.enter_context((WORK / f"{n}.sorted").open(encoding="utf-8"))
            entries = 0
            for line in rows:
                v = line.removesuffix("\n").split("\t")
                label = v[0]
                # Each vote occupies three fields (support, tie count, spelling).
                # Both open requests share the denominator in field 1. Fields
                # 8 and 12 count short forms and successful alignments.
                for f, i, j in zip(files, (1, 1, 8, 12), (2, 5, 9, 13), strict=True):
                    if v[i] == "0" or (n and j != 13 and v[i] == "1"):
                        continue
                    check(
                        f.name, f"{label}\t{v[i]}\t{v[j]}\t{v[j + 2]}\n", next(f, None)
                    )
                    entries += 1
                if n and label not in lookup[n - 1]:
                    continue
                a, b, c, d = (
                    Vote(int(v[j]), int(v[j + 1]), v[j + 2]) for j in (2, 5, 9, 13)
                )
                table[label] = Column(int(v[1]), a, b, int(v[8]), c, int(v[12]), d)
            for f in files:
                check(f.name, "", f.readline())
            print(
                name,
                entries,
                "training entries equal",
                len(table),
                "columns loaded",
                flush=True,
            )
    return tables


def spell(prior: list[str], bits: str) -> str:
    """Use only selected positions available in this earlier text."""
    result = []
    for distance, bit in enumerate(reversed(bits), 1):
        if bit == "1":
            if distance > len(prior) or sign(prior[-distance]) == ".":
                return ""
            result.append(prior[-distance][0].upper())
    return "".join(reversed(result))


def forecast(
    prior: list[str], tables: Tables, omit: set[str]
) -> tuple[dict[str, str], list[str]]:
    """Write with no access to the current answer, coordinates or other prompts."""
    cases = []
    pattern = "".join(
        "s" if w in omit and sign(w) != "." else sign(w) for w in prior[-8:]
    ).rjust(8, "_")
    case = tables[0].get(pattern, Column())
    suffixes = tuple(tables[n].get(k, Column()) for n, k in enumerate(keys(prior), 1))
    one = suffixes[0]
    literal = next((x for x in reversed(suffixes) if x.total >= 2), case)
    given = next((x for x in reversed(suffixes) if x.forms >= 2), case)
    proposal = spell(prior, case.mask.word)
    weight = Fraction(case.mask.n, case.total) if proposal else Fraction(0)
    mix = proposal and Fraction(case.mask.n, case.forms) > Fraction(
        given.short.n, given.forms
    )
    out = {
        "revised": proposal,
        "literal": given.short.word,
        "mix": proposal if mix else given.short.word,
    }
    for mode, base, last, ending in (
        ("z", literal.z, one.z, ""),
        ("pair", literal.pair, one.pair, " )"),
    ):
        rate = Fraction(base.n, literal.total) if literal.total else Fraction(0)
        use = weight > rate
        # Singleton rows are present in these raw counts. For a singleton
        # last.n is one and one.matches cannot exceed it.
        prefer = use and one.matches > last.n
        value = proposal + ending
        out[mode + ".literal"] = base.word
        out[mode + ".revised"] = value if use else base.word
        out[mode + ".prefer"] = value if prefer else base.word
        out[mode + ".seen"] = value if use and one.matches else base.word
        out[mode + ".#use"] = str(int(use))
        out[mode + ".#prefer"] = str(int(prefer))
        if base.ties > 1:
            cases.append(mode + ".literal_ties")
        if proposal and weight == rate:
            cases.append(mode + ".equal_shares")
        if use and one.matches and one.matches == last.n:
            cases.append(mode + ".equal_gate")
        if use and one.matches and one.total == 1:
            cases.append(mode + ".singleton_gate")
        if prefer and case.mask.ties > 1:
            cases.append(mode + ".prefer_mask_tie")
    return out, cases


def disjoint() -> None:
    """Ensure article identifiers in each held-out split occur in no other split."""
    held = set()
    for split in SPLITS:
        with (CORPUS / f"{split}.pages").open(encoding="utf-8") as f:
            for line in f:
                key = line.split("\t", 1)[0]
                if key in held:
                    raise ValueError(f"Duplicate held-out page {key}")
                held.add(key)
    with (CORPUS / "train.pages").open(encoding="utf-8") as f:
        for line in f:
            if line.split("\t", 1)[0] in held:
                raise ValueError("Shared page")
    print(len(held), "held-out pages disjoint from training and each other", flush=True)


def pages(split: str) -> Iterator[tuple[str, int, int]]:
    """Provide article limits after any prediction, without article titles."""
    end = 0
    with (CORPUS / f"{split}.pages").open(encoding="utf-8") as f:
        for line in f:
            p, first, last, _ = line.split("\t", 3)
            check("article boundary", int(first), end)
            end = int(last)
            yield p, int(first), end


def overlap(split: str) -> set[int]:
    """Use the corpus overlap flags only for the published clear subset."""
    with (CORPUS / "overlap" / f"{split}.tsv").open(encoding="utf-8") as f:
        return {
            int(i)
            for i, width, whole, *_ in map(str.split, f)
            if int(width) >= 32 or whole == "1"
        }


type Metrics = dict[str, Counter[str]]


def fields(mode: str) -> tuple[str, ...]:
    """Include the named control and the conditional short-form diagnostic."""
    if mode == "given":
        return ("literal", "revised", "mix")
    return tuple(mode + "." + k for k in ("literal", "revised", "prefer", "seen"))


type Answers = dict[str, str]


class Scores:
    """Score one immutable decision at a time."""

    def __init__(self, v: Vocabulary, split: str) -> None:
        """Initialize a new held-out stream."""
        self.v = v
        self.stats: Metrics = defaultdict(Counter)
        self.deltas: Metrics = defaultdict(Counter)
        self.proposals: Metrics = defaultdict(Counter)
        self.results: Metrics = defaultdict(Counter)
        self.diagnostics: Counter[str] = Counter()
        self.spellings: dict[str, set[str]] = defaultdict(set)
        self.boundaries = pages(split)
        self.excluded = overlap(split)
        self.page, self.begin, self.end = next(self.boundaries)
        self.visited: set[str] = set()

    def classify(self, e: Opening) -> list[str]:
        """Find the article and analysis groups only after writing."""
        while e.row >= self.end:
            self.page, self.begin, self.end = next(self.boundaries)
        groups = ["all", "lead" if self.begin == e.row else "body"]
        if self.page not in self.visited:
            groups.append("start")
            self.visited.add(self.page)
        if e.row not in self.excluded:
            groups.append("clear")
        if e.form:
            groups.append("form")
            if e.form not in self.v.exact:
                groups.append("novel")
            if e.form not in self.v.folded:
                groups.append("folded")
        if not e.prior:
            self.diagnostics["at_start"] += 1
        if e.first == END:
            self.diagnostics["at_end"] += 1
        if e.pair.endswith(" " + END):
            self.diagnostics["second_end"] += 1
        return groups

    def contrasts(self, mode: str, target: str, out: Answers) -> None:
        """Accumulate both directions of change and net changes by page."""
        for method, base in (
            ("prefer", "literal"),
            ("revised", "literal"),
            ("prefer", "revised"),
        ):
            label = f"{mode}{method} {base}"
            w, b = out[mode + method], out[mode + base]
            self.deltas[label][self.page] += (w == target) - (b == target)
            if w != b:
                self.results[label]["changed"] += 1
                self.results[label]["gain"] += w == target
                self.results[label]["loss"] += b == target

    def commitments(self, mode: str, target: str, out: Answers, form: str) -> None:
        """Count even cases when construction gives exactly the literal answer."""
        for method, flag in (("revised", "#use"), ("prefer", "#prefer")):
            if out[mode + flag] != "1":
                continue
            name = mode + method
            same = out[name] == out[mode + "literal"]
            selected = [name]
            if not same:
                selected.append(name + ".change")
            if out["revised"] not in self.v.exact:
                selected.append(name + ".novel")
            if out["revised"] not in self.v.folded:
                selected.append(name + ".folded")
                self.spellings[name].add(out["revised"])
                if out[name] == target:
                    self.spellings[name + ".right"].add(out["revised"])
            for label in selected:
                p = self.proposals[label]
                p["total"] += 1
                p["actual_upper"] += bool(form)
                p["same"] += same
                p["right"] += out[name] == target
                p["literal"] += out[mode + "literal"] == target

    def add(self, e: Opening, out: Answers, cases: list[str]) -> None:
        """Check each complete prediction before consulting its reference."""
        self.diagnostics.update(cases)
        groups = self.classify(e)
        for group in groups:
            self.stats[group]["total"] += 1
        for mode, target in (("given", e.form), ("z", e.first), ("pair", e.pair)):
            if not target:
                continue
            for k in fields(mode):
                if not out[k]:
                    self.stats["unanswered"][k] += 1
                if out[k] == target:
                    for group in groups:
                        self.stats[group][k] += 1
            if mode == "given":
                continue
            self.contrasts(mode + ".", target, out)
            self.commitments(mode + ".", target, out, e.form)
            if mode + ".literal_ties" in cases or mode + ".prefer_mask_tie" in cases:
                continue
            if out[mode + ".prefer"] != out[mode + ".literal"]:
                self.diagnostics[mode + ".untied_changes"] += 1
                self.diagnostics[mode + ".untied_gains"] += (
                    out[mode + ".prefer"] == target
                )
                self.diagnostics[mode + ".untied_losses"] += (
                    out[mode + ".literal"] == target
                )

    def verify(self, split: str) -> None:
        """Validate results against the published report tables."""
        print(
            split,
            self.stats["all"]["total"],
            "openings, decisions equal",
            dict(self.diagnostics),
        )
        report = (
            (Path(__file__).resolve().parent.parent / f"{split}.txt")
            .read_text(encoding="utf-8")
            .splitlines()
        )
        for mode in ("given", "z", "pair"):
            check_totals(report, mode, self.stats)
        for label, scores in self.results.items():
            values = self.deltas[label].values()
            net = sum(values)
            row = [
                scores["changed"],
                scores["gain"],
                scores["loss"],
                net,
                sum(x > 0 for x in values),
                sum(x == 0 for x in values),
                sum(x < 0 for x in values),
                net - max(values),
                net - min(values),
            ]
            check_row(report, label, row)
        for label, scores in sorted(self.proposals.items()):
            row = [
                scores[k] for k in ("total", "actual_upper", "same", "right", "literal")
            ]
            check_row(report, label, row)
        print(
            "distinct unseen after folding",
            {k: len(x) for k, x in sorted(self.spellings.items())},
        )


def check_row(report: list[str], label: str, row: list[int]) -> None:
    """Check one complete contrast or commitment row, including all columns."""
    record = " ".join([label, *map(str, row)])
    if record not in report:
        raise ValueError(f"Missing report row {record}")
    print(record)


def check_totals(report: list[str], mode: str, stats: Metrics) -> None:
    """Compare denominators and selected writer columns in each published subset."""
    start = next(i for i, row in enumerate(report) if row.startswith(mode + " "))
    names = report[start].split()[1:]
    finish = next(
        i for i in range(start, len(report)) if report[i].startswith("unanswered ")
    )
    rows = {r.split()[0]: r.split()[1:] for r in report[start + 1 : finish + 1]}
    for group, scores in stats.items():
        if mode == "given" and group not in {"form", "novel", "folded", "unanswered"}:
            continue
        row = rows[group]
        if group != "unanswered":
            check(group, scores["total"], int(row.pop(0)))
        for k in fields(mode):
            check((mode, group, k), scores[k], int(row[names.index(k)]))
        if group == "all" or (mode == "given" and group == "form"):
            print(mode, scores["total"], *(scores[k] for k in fields(mode)))


def compare_rows(split: str, tables: Tables, v: Vocabulary) -> None:
    """Compare decisions in order at every raw mark, including blank answers."""
    scores = Scores(v, split)
    with (ARCHIVE / f"{split}.choices").open(encoding="utf-8") as saved:
        header = next(saved).split()
        for e, record in zip(marks(CORPUS / f"{split}.txt"), saved, strict=True):
            out, cases = forecast(e.prior, tables, v.omit)
            actual = dict(
                zip(header, record.removesuffix("\n").split("\t"), strict=True)
            )
            for key, answer in {"row": str(e.row), "col": str(e.col), **out}.items():
                check((split, e.row, e.col, key), answer, actual[key])
            scores.add(e, out, cases)
    scores.verify(split)


if __name__ == "__main__":
    disjoint()
    vocabulary_data = vocabulary()
    inventory = archive()
    for sample in SPLITS:
        compare_rows(sample, inventory, vocabulary_data)
