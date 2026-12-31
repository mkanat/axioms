"""Cross-check public marginals and recount all successful new passages from their IDs."""

from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from ai.training.prose.combined.chains.run import HORIZONS, parse, records
from ai.training.prose.combined.chains.verify import References, numbers

if TYPE_CHECKING:
    from ai.training.prose.combined.chains.run import Case
    from ai.training.prose.live.names import Words


def same(a: int, b: int, label: str) -> None:
    """Fail on the first arithmetic disagreement."""
    if a != b:
        raise ValueError(f"{label} differs, {a} vs {b}")


def totals(case: Case) -> None:
    """Check each denominator from the stopping distribution and marginal tables."""
    stops = list(records(case.out / "ends.tsv"))
    by: defaultdict[str, list[dict[str, str]]] = defaultdict(list)
    for row in stops:
        by[row["writer"]].append(row)
    partitions: Counter[tuple[str, str, str, str]] = Counter()
    for group in ("first", "exposure"):
        for row in records(case.out / (group + ".tsv")):
            for label in ("hits", "available"):
                partitions[(group, row["writer"], row["h"], label)] += int(row[label])
            if group == "exposure" and row["pool"] == "absent":
                literal = row["writer"].startswith("one_")
                supplied = (
                    row["writer"].endswith("_6")
                    and row["writer"].startswith(("strong_", "history_", "guarded_"))
                    and int(row["h"]) <= 6
                )
                if literal or supplied or row["h"] == "1":
                    same(int(row["hits"]), 0, "Unreachable continuation")
    for row in records(case.out / "runs.tsv"):
        writer = row["writer"]
        length = row["h"]
        groups = by[writer]
        remaining = [r for r in groups if int(r["from"]) >= int(length)]
        same(int(row["cuts"]), sum(int(r["cuts"]) for r in groups), "All openings")
        same(int(row["available"]), sum(int(r["cuts"]) for r in remaining), "Eligible")
        same(
            int(row["complete"]), sum(int(r["correct_end"]) for r in groups), "Complete"
        )
        same(
            int(row["complete_long"]),
            sum(int(r["correct_end"]) for r in remaining),
            "Complete long",
        )
        same(
            int(row["through"]),
            int(row["hits"])
            + sum(int(r["correct_end"]) for r in groups if r not in remaining),
            "Through",
        )
        for label in ("hits", "available"):
            for group in ("first", "exposure"):
                same(int(row[label]), partitions[(group, writer, length, label)], group)
        if writer.startswith("one_") and int(length) >= 32:
            same(int(row["clear_hits"]), 0, "Long literal match in clear paragraph")


def bands(case: Case) -> None:
    """Check simultaneous overlap and letter screens against each marginal."""
    observed: Counter[tuple[str, str, str]] = Counter()
    for row in records(case.out / "density.tsv"):
        for key in (
            "available",
            "hits",
            "clear",
            "clear_hits",
            "absent",
            "absent_hits",
            "both",
            "both_hits",
        ):
            observed[(row["writer"], row["h"], key)] += int(row[key])
    for tab, mapping in (
        (
            "runs",
            {
                "available": "available",
                "hits": "hits",
                "clear": "clear",
                "clear_hits": "clear_hits",
            },
        ),
        (
            "absence",
            {
                "absent": "available",
                "absent_hits": "hits",
                "both": "clear",
                "both_hits": "clear_hits",
            },
        ),
    ):
        for row in records(case.out / (tab + ".tsv")):
            for key, label in mapping.items():
                same(
                    int(row[label]),
                    observed[(row["writer"], row["h"], key)],
                    "Letter bands",
                )


def ceiling(case: Case) -> None:
    """Check the nesting of attainable sets and the direct writer's restriction."""
    for row in records(case.out / "reach.tsv"):
        amounts = {
            k: int(v) for k, v in row.items() if k not in {"family", "h", "group"}
        }
        if not (
            amounts["fixed"]
            <= amounts["tested"]
            <= amounts["any"]
            <= amounts["available"]
            and amounts["fixed"]
            <= amounts["either"]
            <= amounts["mixed"]
            <= amounts["any"]
            and max(amounts["one"], amounts["six"])
            <= amounts["either"]
            <= amounts["one"] + amounts["six"]
        ):
            raise ValueError(f"Inconsistent choice ceiling {row}")
        if row["family"] == "history":
            same(amounts["new_nonperiodic"], 0, "Direct overlap bound")


def release(case: Case) -> None:
    """Compare losses of all written positions with independent occurrence checks."""
    hits = {
        (row["writer"], row["h"]): int(row["hits"])
        for tag in ("runs", "adaptive")
        for row in records(case.out / f"{tag}.tsv")
        if row["h"] != "End"
    }
    losses = {
        (r["writer"], r["h"]): int(r["hits"])
        for r in records(case.out / "cycles.tsv")
        if r["period"] == "0" and r["h"] != "0"
    }
    for row in records(case.out / "reach.tsv"):
        if row["group"] == "all" and row["h"] != "End":
            key = (row["family"] + "_possible", row["h"])
            hits[key] = int(row["any"])
            losses[key] = int(row["new_nonperiodic"])
    for row in records(case.out / "retain.tsv"):
        key = (row.pop("writer"), row.pop("h"))
        writer, h = key
        counts = {name: int(amount) for name, amount in row.items()}
        same(counts["hits"], hits.pop(key), "Lost alignment")
        same(
            counts["hits"],
            sum(counts[k] for k in ("kept", "one", "several", "inside")),
            "Alignment partition",
        )
        same(
            counts["outside"],
            sum(
                counts[k] for k in ("outside_kept", "outside_one", "several", "inside")
            ),
            "Unattainable by direct writing",
        )
        if int(h) >= 6 and writer.endswith(("_1", "_6", "_possible")):
            same(counts["inside"], losses.get(key, 0), "Lost written position")
        if writer.startswith("history_"):
            same(counts["outside"], 0, "Direct choice missed")
        if writer.startswith("history_column"):
            same(counts["kept"], counts["hits"], "Direct column loss")
    if hits:
        raise ValueError("Missing loss counts")


def gains(case: Case) -> None:
    """Locate every gain and loss at a within-stride difference."""
    directions: Counter[tuple[str, str, str]] = Counter()
    for row in records(case.out / "revision.tsv"):
        if not 2 <= int(row["place"]) <= 6:
            raise ValueError("Unexpected difference on a shared decision")
        for col in ("gains", "losses"):
            directions[(row["voice"], row["h"], col)] += int(row[col])
    for row in records(case.out / "paired.tsv"):
        if row["group"] != "all":
            continue
        for v in ("whole", "column"):
            if row["before"] == f"combined_{v}_6" and row["after"] == f"combined_{v}_1":
                for col in ("gains", "losses"):
                    same(int(row[col]), directions[(v, row["h"], col)], "Stride " + col)


@dataclass(slots=True)
class New:
    """Distinct and disjoint matches in the event file."""

    total: int = 0
    clear: int = 0
    pages: set[int] = field(default_factory=set)
    unique: set[Words] = field(default_factory=set)
    boundary: int = 0
    disjoint: int = 0

    def add(
        self,
        n: int,
        page: int,
        words: Words,
        *,
        clear: bool,
        interval: int | None = None,
    ) -> None:
        """Accept disjoint intervals according to their common length."""
        self.total += 1
        self.clear += clear
        self.pages.add(page)
        self.unique.add(words)
        if n >= self.boundary:
            self.boundary = n + (len(words) if interval is None else interval)
            self.disjoint += 1


def fresh(case: Case) -> None:
    """Count passages from the writer-specific real lengths and independent references."""
    ref = References(case)
    screen = numbers(case.table("overlap", "rows"))
    found: defaultdict[tuple[str, int], New] = defaultdict(New)
    for row in records(case.out / "events.tsv"):
        n = int(row["number"])
        start = ref.locate(n)
        words = ref.future(start)
        clear = not any(screen[2 * start.row : 2 * start.row + 2])
        available = max(int(row[k]) for k in ("training", "earlier", "prefix"))
        for key, score in row.items():
            if not key.endswith(("_1", "_6")):
                continue
            real = int(score.partition(".")[0])
            for h in HORIZONS:
                if h > real:
                    break
                if h >= 6 and h > available:
                    found[(key, h)].add(n, ref.pages[start.row], words[:h], clear=clear)
    for row in records(case.out / "exposure.tsv"):
        h = int(row["h"])
        if row["pool"] == "absent" and h >= 6:
            same(int(row["hits"]), found[(row["writer"], h)].total, "Event count")
    for row in records(case.out / "absence.tsv"):
        f = found[(row["writer"], int(row["h"]))]
        same(int(row["hits"]), f.total, "Passages")
        same(int(row["clear_hits"]), f.clear, "Clear passages")
        same(int(row["articles"]), len(f.pages), "Articles")
        same(int(row["disjoint"]), f.disjoint, "Disjoint passages")
        same(int(row["distinct"]), len(f.unique), "Distinct passages")
        if not 0 <= int(row["new_block"]) <= int(
            row["new_six"]
        ) <= f.total or not 0 <= int(row["new_pair"]) <= int(row["new_six"]):
            raise ValueError("Inconsistent piece counts")


def period(prefix: Words, future: Words) -> int:
    """Find the shortest admissible repeated suffix, using only the initial text."""
    for d in range(6, min(len(prefix) + 1, len(future))):
        if prefix[-d:] == future[:d] and future[d:] == future[:-d]:
            return d
    return 0


def cycles(case: Case) -> None:
    """Audit the repetition restriction on all fresh matches of six or more."""
    ref = References(case)
    counts: Counter[tuple[str, int, int]] = Counter()
    for row in records(case.out / "events.tsv"):
        start = ref.locate(int(row["number"]))
        prefix = ref.prefix(start)
        words = ref.future(start)
        available = max(int(row[k]) for k in ("training", "earlier", "prefix"))
        for key, score in row.items():
            if not key.endswith(("_1", "_6")):
                continue
            real = int(score.partition(".")[0])
            if real <= available or real < 6:
                continue
            d = period(prefix, words[:real])
            if key.startswith("history_") and (not d or score.endswith(".4")):
                raise ValueError("A direct article match escaped the repetition bound")
            counts[(key, 0, d)] += 1
            for h in HORIZONS:
                if max(5, available) < h <= real:
                    counts[(key, h, period(prefix, words[:h]))] += 1
    published = {
        (r["writer"], int(r["h"]), int(r["period"])): int(r["hits"])
        for r in records(case.out / "cycles.tsv")
    }
    if published != dict(counts):
        raise ValueError("Period counts differ")
    for row in records(case.out / "required.tsv"):
        same(
            int(row["hits"]),
            counts[(row["writer"], int(row["h"]), 0)],
            "New without overlap",
        )


def turns(case: Case) -> None:
    """Recount the two-block substitutions and check new link totals."""
    issued: Counter[tuple[str, str, str, str, str]] = Counter()
    table: Counter[tuple[str, str, str]] = Counter()
    choices = ("neither", "first", "second", "both")
    for row in records(case.out / "cases.tsv"):
        issued[
            (
                row["voice"],
                row["first"],
                row["second"],
                choices[int(row["history"])],
                choices[int(row["one"])],
            )
        ] += 1
    for row in records(case.out / "twelve.tsv"):
        key = (row["voice"], row["first"], row["second"], row["history"], row["one"])
        same(int(row["hits"]), issued.pop(key), "First or second")
        for label in (
            "hits",
            "clear",
            "alphabetic",
            "new_join",
            "new_pair",
            "complete",
        ):
            table[(row["voice"], "all", label)] += int(row[label])
        table[(row["voice"], "both", "hits")] += (
            int(row["hits"]) if row["history"] == "both" else 0
        )
    if issued:
        raise ValueError("Missing choice pair")
    links: Counter[tuple[str, str, str]] = Counter()
    for row in records(case.out / "links.tsv"):
        label = "new_join" if row["position"] == "0" else "new_pair"
        links[(row["writer"], row["h"], label)] += int(row["hits"])
    for row in records(case.out / "required.tsv"):
        for label in ("new_join", "new_pair"):
            same(int(row[label]), links[(row["writer"], row["h"], label)], label)
        if row["h"] == "12" and row["writer"].endswith("_6"):
            voice = row["writer"].split("_")[1]
            for label in (
                "hits",
                "clear",
                "alphabetic",
                "new_join",
                "new_pair",
                "complete",
            ):
                same(int(row[label]), table[(voice, "all", label)], "First and second")
            same(int(row["multiple"]), table[(voice, "both", "hits")], "Both needed")


def pairs(case: Case) -> None:
    """Check the first new adjacent pair against the twelve-position cases."""
    ref = References(case)
    letters = (case.text / "letters").read_bytes()
    known = (case.training / "counts").stat().st_size // 4 - 1
    evidence: defaultdict[tuple[str, str], New] = defaultdict(New)
    for row in records(case.out / "cases.tsv"):
        start = ref.locate(int(row["number"]))
        for label, name in (("new_pair", "inside"), ("new_join", "join")):
            k = int(row[label])
            if not k:
                continue
            p = ref.starts[start.row] + start.visible + k - 1
            a, b = ref.text[p - 1 : p + 1]
            if a < known and b < known and letters[a] and letters[b]:
                key = (f"combined_{row['voice']}_6", name)
                evidence[key].add(
                    start.n,
                    ref.pages[start.row],
                    (a, b),
                    clear=row["clear"] == "1",
                    interval=12,
                )
    for row in records(case.out / "adjacent.tsv"):
        if row["h"] == "12" and row["writer"].endswith("_6"):
            check = evidence[(row["writer"], row["location"])]
            same(int(row["both"]), check.total, "Alphabetic pairs")
            same(int(row["clear_both"]), check.clear, "Clear pairs")
            same(int(row["distinct_both"]), len(check.unique), "Distinct pairs")
            same(int(row["articles_both"]), len(check.pages), "Articles with pairs")
            same(
                int(row["disjoint_both"]),
                check.disjoint,
                "Disjoint passages with pairs",
            )


if __name__ == "__main__":
    data = parse(__doc__)
    totals(data)
    bands(data)
    ceiling(data)
    release(data)
    gains(data)
    fresh(data)
    cycles(data)
    turns(data)
    pairs(data)
    print("All marginals and successful new passages agree")
