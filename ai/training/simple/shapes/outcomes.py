"""Count exact changes, whole renderings and repetition in each direction."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.shapes.extend import sites
from ai.training.simple.shapes.repetition import digest, known
from ai.training.simple.shapes.rows import WORK
from ai.training.simple.shapes.write import visible

if TYPE_CHECKING:
    from ai.training.simple.shapes.align import Move
    from ai.training.simple.shapes.observe import Material
    from ai.training.simple.shapes.rows import Words
    from ai.training.simple.shapes.sheet import Trial

type Frame = tuple[Words, Words, Words, Words]
type Exchange = tuple[Words, Words]


def exchange(text: Words, m: Move) -> Exchange:
    """Return the replacement independent of the site."""
    return text[m.first : m.stop], m.insert


def frame(text: Words, m: Move) -> Frame:
    """Include two neighboring positions on each side of the replaced interval."""
    return text[m.first - 2 : m.first], *exchange(text, m), text[m.stop : m.stop + 2]


class Knowledge:
    """Test for exact earlier occurrences at several scopes."""

    def __init__(self, data: Material, units: set[bytes]) -> None:
        """Use only the direct training observations for exchange counts."""
        uses: dict[Exchange, set[int]] = defaultdict(set)
        self.frames: set[Frame] = set()
        self.unpaired: set[Frame] = set()
        self.units = units
        self.data = data
        for obs in data.rows:
            m = obs.alignment.exchange(obs.one, obs.two, split=True)
            uses[exchange(obs.one, m)].add(obs.page)
            self.frames.add(frame(obs.one, m))
        self.forms = Counter({k: len(v) for k, v in uses.items()})
        self.common = {k for k, _ in self.forms.most_common(10)}

    @classmethod
    def training(cls, data: Material) -> Knowledge:
        """Keep additional training frames separate from directly observed ones."""
        k = cls(data, known(WORK))
        k.unpaired = {
            (s.left[:2][::-1], s.before, s.after, s.right[:2])
            for s in sites(WORK / "extended.tsv", split=True)
        }
        return k

    def marked(self, x: Words) -> set[str]:
        """Identify alphabetic spellings below one in a thousand during training."""
        return {w for w in x if w.isalpha() and w not in self.data.frequent}


class Slices:
    """Define fixed subsets for checking common templates and repeated text."""

    def __init__(self, k: Knowledge) -> None:
        """Take at most one occurrence per frame or exchange per split as indicated."""
        self.k = k
        self.frames: set[Frame] = set()
        self.forms: set[Exchange] = set()

    def aligned(self, trial: Trial, m: Move) -> set[str]:
        """Identify properties of a page with a unique reference change."""
        p = trial.article
        a, b = p.source(split=True), p.source(split=False)
        placement = trial.places[0]
        complete = placement.complete(a, b)
        if (m.apply(a) == b) != complete:
            raise ValueError(f"Inconsistent whole exchange at {p.key}")
        result = {"aligned", "complete" if complete else "partial"}
        if not p.suspect:
            result.add("ordinary")
        if m.first == m.stop:
            result.add("addition")
        if len(m.insert) == 1:
            result.add("punctuation")
        change, surround = exchange(a, m), frame(a, m)
        result.add("attested" if change in self.k.forms else "unattested")
        result.add("frame_known" if surround in self.k.frames else "frame_new")
        if change not in self.k.common:
            result.add("less_common")
        if p.clean and all(digest(x) not in self.k.units for x in (a, b)):
            self.fresh(result, change, surround)
            end = b.index(self.k.data.end)
            if all(digest(x) not in self.k.units for x in (b[:end], b[end + 1 :])):
                result.add("new_units")
                if "frame_new" in result and surround not in self.k.unpaired:
                    result.add("unseen_both")
                    if "diffuse" in result:
                        result.add("separated")
        return result

    def fresh(self, result: set[str], change: Exchange, surround: Frame) -> None:
        """Screen both publications for exact reuse before counting frames."""
        result.add("fresh")
        if "ordinary" in result:
            result.add("fresh_ordinary")
        if "complete" in result:
            result.add("fresh_complete")
        if surround not in self.frames:
            self.frames.add(surround)
            result.add("distinct_frames")
            if "less_common" in result:
                result.add("diffuse")
        if change not in self.forms:
            self.forms.add(change)
            result.add("distinct_changes")


def count_items(a: Words, b: Words) -> int:
    """Count shared Masses with multiplicity, independent of order."""
    return (Counter(a) & Counter(b)).total()


def related(a: Words, b: Words) -> bool:
    """Check broad shared spelling separately from any placement."""
    return 5 * count_items(a, b) >= 3 * max(len(a), len(b))


def population(trial: Trial) -> set[str]:
    """Classify all pages without using the writer's proposals."""
    p = trial.article
    groups = {"pages"}
    for name, flag in (
        ("clean", p.clean),
        ("issued_split", p.issue_one),
        ("issued_join", p.issue_two),
        ("split_missing_ref", p.issue_one and p.two is None),
        ("join_missing_ref", p.issue_two and p.one is None),
    ):
        if flag:
            groups.add(name)
    if p.issue_one and p.issue_two:
        groups.add("issued_both")
        if related(p.source(split=True), p.source(split=False)):
            groups.add("overlap")
        if len(trial.places) > 1:
            groups.add("ambiguous")
    return groups


def contains(text: Words, sample: Words) -> bool:
    """Ask whether a complete answer already occurs verbatim in the source."""
    return any(
        text[i : i + len(sample)] == sample for i in range(len(text) - len(sample) + 1)
    )


class Outcome(NamedTuple):
    """Use exact comparisons of all supplied or proposed positions."""

    total: int
    acted: int
    site: int
    insert: int
    exact: int
    rendered: int
    whole: int
    first: int
    seen: int
    copied: int
    added: int
    dropped: int
    number: int

    def together(self, other: Outcome) -> Outcome:
        """Require both successes and report any reuse, gain, loss or number change."""
        return Outcome(
            *(
                x | y
                if name in {"seen", "copied", "added", "dropped", "number"}
                else x & y
                for name, x, y in zip(Outcome._fields, self, other, strict=True)
            )
        )


class Measure:
    """Compare the proposed wording and positions for one supplied row."""

    def __init__(self, trial: Trial, k: Knowledge, *, split: bool) -> None:
        """Record the request before scoring any candidate."""
        self.k = k
        self.page = trial.article
        self.text = self.page.source(split=split)
        self.target = self.page.other(split=split)
        self.first = self.page.start if split else self.page.one
        self.old = k.marked(self.text)
        self.ref = trial.local(split=split)
        self.rendered = None if self.ref is None else self.ref.apply(self.text)
        self.cache: dict[Move | None, Outcome] = {}
        self.numbers = self.digits(self.text)

    @staticmethod
    def digits(row: Words) -> Counter[str]:
        """Include any written element containing a decimal digit."""
        return Counter(w for w in row if any(map(str.isdecimal, w)))

    def evaluate(self, m: Move | None) -> Outcome:
        """Check the complete rendering including the right number of units."""
        if m not in self.cache:
            text = visible(m, self.text)
            words = self.k.marked(text)
            comparable = self.ref is not None and m is not None
            first = (
                text[: text.index(self.k.data.end)] if self.k.data.end in text else text
            )
            self.cache[m] = Outcome(
                1,
                int(m is not None),
                int(m is not None and self.ref is not None and m[:2] == self.ref[:2]),
                int(
                    m is not None
                    and self.ref is not None
                    and m.insert == self.ref.insert
                ),
                int(comparable and m == self.ref),
                int(text == self.rendered),
                int(text == self.target),
                int(first == self.first),
                int(digest(text) in self.k.units),
                int(contains((*self.text, self.k.data.end), (*text, self.k.data.end))),
                int(bool(words - self.old)),
                int(bool(self.old - words)),
                int(self.numbers != self.digits(text)),
            )
        return self.cache[m]


def source_groups(
    trial: Trial, k: Knowledge, groups: set[str], *, split: bool
) -> set[str]:
    """Count each supplied query even if its reference is absent or another text."""
    p = trial.article
    text = p.source(split=split)
    result = {"all", *groups}
    target = p.other(split=split)
    if target is None:
        result.add("missing")
        return result
    if p.clean and all(digest(x) not in k.units for x in (text, target)):
        result.add("fresh_all")
    if related(text, target):
        result.add("related")
        if "aligned" in groups:
            result.add("close_aligned")
    if contains((*text, k.data.end), (*target, k.data.end)):
        result.add("contained")
    return result


def combine(a: dict[str, Outcome], b: dict[str, Outcome]) -> dict[str, Outcome]:
    """Record correctness in both directions under the same choice of method."""
    if a.keys() != b.keys():
        raise ValueError("Different methods used for split and join")
    return {name: first.together(b[name]) for name, first in a.items()}
