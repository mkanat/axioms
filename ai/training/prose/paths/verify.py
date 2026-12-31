"""Recount the trial from physical pilot rows and cross-check natural totals."""

from __future__ import annotations

import csv
from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.prose.paths.sample import (
    MISSING,
    Step,
    claims,
    numbers,
    reply,
    visible,
)

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.prose.paths.sample import (
        Claim,
        Words,
    )


class Direct:
    """Build single-spelling posting lists in physical order on the small corpus."""

    def __init__(self, base: Path) -> None:
        """Read the training rows in order."""
        train = base / "links" / "index"
        self.text = numbers(train / "text")
        self.page = [0] * len(self.text)
        self.sites: dict[int, list[int]] = defaultdict(list)
        starts = numbers(train / "starts")
        for r, page in enumerate(numbers(base / "prose" / "train" / "pages")):
            for p in range(starts[r], starts[r + 1] - 1):
                self.page[p] = page
                self.sites[self.text[p]].append(p)

    def ending(self, q: Words) -> tuple[int, int]:
        """Directly compare every terminal site with the same last Mass."""
        pages: Counter[int] = Counter()
        for p in self.sites[q[-1]]:
            if self.text[p + 1]:
                continue
            w = 1
            while w < len(q) and q[-w - 1] == self.text[p - w]:
                w += 1
            page = self.page[p]
            pages[page] = max(pages[page], w)
        top = [*sorted(pages.values(), reverse=True), 0, 0, 0]
        return top[0], top[2]

    def placements(self, q: Words) -> tuple[list[list[int]], int]:
        """Extend the alignment one prior spelling at a time."""
        groups: list[list[int]] = [[]]
        sites = self.sites[q[-1]]
        w3 = 0
        while sites:
            j = len(groups)
            groups.append(sites)
            if len({self.page[p] for p in sites}) >= 3:
                w3 = j
            if j == len(q):
                break
            sites = [p for p in sites if self.text[p - j] == q[-1 - j]]
        return groups, w3

    def ballots(
        self, groups: list[list[int]], w3: int, size: int
    ) -> tuple[Words, tuple[Words, ...]]:
        """Count distinct pages and sites for each reply at each visited width."""
        silent = (MISSING,) * size
        ballots: list[Words] = [silent] * 5
        site_width = page_width = 0
        if len(groups) > 1:
            ballots[0] = Counter(
                reply(self.text, p)[:size] for p in groups[-1]
            ).most_common(1)[0][0]
        for w in range(w3, 0, -1):
            pages: dict[Words, set[int]] = defaultdict(set)
            counts: Counter[Words] = Counter()
            for p in groups[w]:
                words = reply(self.text, p)[:size]
                pages[words].add(self.page[p])
                counts[words] += 1
            leader, n = counts.most_common(1)[0]
            if w == w3:
                ballots[1] = leader
            if not site_width and n >= 3:
                site_width, ballots[2] = w, leader
            eligible = [words for words in counts if len(pages[words]) >= 3]
            if eligible:
                page_width = w
                ballots[3] = leader
                ballots[4] = max(eligible, key=counts.__getitem__)
                break
        return (site_width, page_width), tuple(ballots)

    def check(self, claim: Claim, q: Words) -> None:
        """Reissue from the same visible inputs and verify every intermediate width."""
        groups, w3 = self.placements(q)
        next_widths, first = self.ballots(groups, w3, 1)
        whole_widths, whole = self.ballots(groups, w3, 6)
        if (
            len(groups) - 1 != claim.w1
            or w3 != claim.w3
            or next_widths + whole_widths != claim.widths
            or tuple(v[0] for v in first) != claim.next_word
            or whole != claim.whole
        ):
            raise ValueError(f"Initial vote differs on {claim.i}")
        self.reopen(claim, q)

    def reopen(self, claim: Claim, q: Words) -> None:
        """Use the earlier choices to produce each new visible Collection."""
        for k, trace in enumerate(claim.trace):
            prefix = q
            for step in trace:
                sites, start = self.placements(prefix)
                widths, words = self.ballots(sites, start, 1)
                mass = words[4 if k else 1][0]
                width = widths[1] if k else start
                end = Step(mass, width, 0, 0)
                if mass not in {0, MISSING}:
                    prefix += (mass,)
                    posts, current = self.placements(prefix)
                    end = Step(mass, width, len(posts) - 1, current)
                if step != end:
                    raise ValueError(f"Reissue differs on {claim.i}")
                if mass in {0, MISSING}:
                    break


def extra_check(direct: Direct, path: Path) -> None:
    """Check every 991st additional decision in each arm against raw pilot rows."""
    data = memoryview(path.read_bytes()).cast("I")
    totals = [0, 0]
    p = 0
    while p < len(data):
        k, _, size, mass, held, width = data[p : p + 6]
        state = tuple(data[p + 6 : p + 6 + size])
        p += 6 + size
        totals[k] += 1
        if (totals[k] - 1) % 991:
            continue
        if not state:
            if (mass, held, width) != (MISSING, 0, 0):
                raise ValueError("Nonempty answer after losing the last article")
            continue
        sites, start = direct.placements(state)
        widths, words = direct.ballots(sites, start, 1)
        if (
            start != size
            or mass != words[4 if k else 1][0]
            or held != (widths[1] if k else start)
        ):
            raise ValueError("Expanded vote differs")
        after = 0 if mass in {MISSING, 0} else direct.placements((*state, mass))[1]
        if width != after:
            raise ValueError("Expanded destination differs")


def check_pilot(base: Path, out: Path) -> int:
    """Systematic pilot check plus early cases isolating page and site controls."""
    direct = Direct(base)
    extra_check(direct, out / "extra")
    starts, text = (
        numbers(base / "prose" / "dev" / name) for name in ("starts", "text")
    )
    ends = numbers(out / "ends")
    for r in range(len(starts) - 1):
        q = tuple(text[starts[r] : starts[r + 1] - 1])
        if direct.ending(q) != tuple(ends[2 * r : 2 * r + 2]):
            raise ValueError(f"End support differs in row {r}")
    row = checked = 0
    changes = [0] * 4
    for claim in claims(out / "claims"):
        flags = (
            claim.next_word[3] != claim.next_word[4],
            claim.whole[3] != claim.whole[4],
            claim.widths[0] != claim.widths[1],
            claim.widths[2] != claim.widths[3],
        )
        chosen = claim.i % 997 == 0
        for j, changed in enumerate(flags):
            if changed and changes[j] < 6:
                changes[j] += 1
                chosen = True
        if chosen:
            row, p = visible(starts, claim, row)
            direct.check(claim, tuple(text[starts[row] : p + 1]))
            checked += 1
    return checked


def table(path: Path) -> list[dict[str, str]]:
    """Read grouped counts for checks across independently computed tables."""
    with path.open(encoding="utf-8") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def sample_totals(out: Path) -> None:
    """Check that joined paths reproduce the independently scored short reissues."""
    scores = table(out / "sample.tsv")
    for row in table(out / "long.tsv"):
        if row["h"] != "6":
            continue
        group = "clear" if row["clear"] == "1" else "all"
        data = next(
            item
            for item in scores
            if item["task"] == "six"
            and item["method"] == "joint_1"
            and item["baseline"] == "three_1"
            and item["group"] == group
        )
        if (
            any(data[k] != row[k] for k in ("n", "wins", "losses"))
            or row["three"] != data["base"]
            or row["joint"] != data["hits"]
            or int(row["unknown_three"]) + int(row["unknown_joint"]) != 0
        ):
            raise ValueError("Six-step paths differ after expansion")


def totals(out: Path, chains: Path | None = None) -> None:
    """Compare the stepwise and boundary versions of each six-position bound."""
    bounds = {
        (row["clear"], row["k"]): row
        for row in table(out / "bounds.tsv")
        if row["h"] == "6"
    }
    routes = table(out / "routes.tsv")
    for row in routes:
        if row["writer"] != "all":
            continue
        b = bounds[(row["clear"], row["origin"][0])]
        if row["origin"] == "3-1":
            if row["attached"] != b["direct"]:
                raise ValueError("Threshold at the origin differs")
            continue
        if any(
            row[k] != b[k]
            for k in ("n", "silent", "attached", "shorter", "alone", "absent")
        ):
            raise ValueError("Joint support differs")
        if int(row["impossible"]) + int(b["possible1"]) != int(b["n"]):
            raise ValueError("Impossible count differs")
        if (
            sum(i * int(row[f"changes{i}"]) for i in range(7)) != int(b["events1"])
            or row["amount"] != b["loss1"]
        ):
            raise ValueError("Cost differs")
    if chains:
        runs = {row["writer"]: row for row in table(chains) if row["h"] == "6"}
        end = [x for x in table(out / "end.tsv") if x["clear"] == "0"]
        for name, run in runs.items():
            if name.startswith(("one_", "combined_")) and sum(
                int(x[name]) for x in end
            ) != int(run["complete"]):
                raise ValueError(f"Complete endings differ for {name}")
        for row in routes:
            writer = row["writer"]
            field = "clear_hits" if row["clear"] == "1" else "hits"
            if (
                row["gain"] == "0"
                and writer.startswith(("one_", "combined_"))
                and row["n"] != runs[writer][field]
            ):
                raise ValueError(f"Survival totals differ for {writer}")


def destinations(out: Path, next_steps: dict[tuple[str, str], dict[str, str]]) -> None:
    """Check that repeated visits count as uninterrupted paths."""
    fates = table(out / "fates.tsv")
    for x in table(out / "nested.tsv"):
        method = x["method"].removesuffix("_1")
        pairs = [v for v in fates if v["clear"] == x["clear"]]
        real = sum(int(x[k]) for k in ("retained", "shorter", "alone", "new"))
        if real != int(x["real"]) or sum(int(y["n"]) for y in pairs) != int(x["n"]):
            raise ValueError("Different nested counts")
        if x["h"] == "64":
            continuing = sum(
                int(y["n"]) for y in pairs if y[method] not in {"end", "silent"}
            )
            if real != continuing:
                raise ValueError("Repeated states must continue")
        elif x["exact"] != next_steps[(x["clear"], x["h"])][method]:
            raise ValueError("Different nested survival totals")


def extensions(out: Path) -> None:
    """Join the extra reports, checking counts across independent passes."""
    next_steps = {(x["clear"], x["h"]): x for x in table(out / "nested-long.tsv")}
    destinations(out, next_steps)
    generated = table(out / "generated.tsv")
    admission = {
        (x["clear"], x["writer"], x["release"]): x for x in table(out / "admission.tsv")
    }
    enlarged = {(x["clear"], x["writer"]): x for x in table(out / "closure.tsv")}
    for x in table(out / "matrix.tsv"):
        name = x["writer"]
        if x["start"] == "one":
            cells = enlarged[(x["clear"], name)]
            if any(cells[key] != x[key] for key in ("literal", "fixed", "maximal")):
                raise ValueError("Inconsistent compatibility tests")
            if int(x["gain"]) + int(cells["extra"]) + int(cells["blocked"]) + int(
                x["literal"]
            ) != int(x["fixed"]):
                raise ValueError("Inconsistent enlargement counts")
        if name in {"next", "six"} and x["start"] == "one":
            counts = admission[(x["clear"], name, "all")]
            kept = admission[(x["clear"], name, "0")]
            if (
                counts["n"] != x["any"]
                or kept["n"] != x["maximal"]
                or kept["new"] != x["new_maximal"]
            ):
                raise ValueError("First admission and final width differ")
        if name.endswith("_1") and x["clear"] == "0" and x["start"] == "three":
            kinds: Counter[str] = Counter()
            for v in generated:
                if v["method"] == name:
                    kinds[v["kind"]] += int(v["n"])
            if (
                kinds.total() != int(x["n"])
                or kinds["retained"] != int(x["literal"])
                or kinds["new"] != int(x["new"])
            ):
                raise ValueError("Different generated exposure counts")
    for x in table(out / "forced.tsv"):
        if x["group"] == "all" and (
            x["n"] != next_steps[(x["clear"], "1")]["n"]
            or x["hits"] != admission[(x["clear"], "next", "all")]["zero"]
        ):
            raise ValueError("Different next-Mass or forced agreement totals")
