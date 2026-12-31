"""Check paired comparisons and keep compact result tables plus full digests."""

from __future__ import annotations

import argparse
import csv
import hashlib
import subprocess
import tempfile
from bisect import bisect_left
from pathlib import Path
from typing import NamedTuple

from ai.training.prose.history.audit import data, tail
from ai.training.prose.history.columns import EXCHANGES
from ai.training.prose.history.extras import ELECTED, LABELS, SECONDARY
from ai.training.prose.history.live import FALLBACK, RULE, SIX_FALLBACK, SIX_RULE
from ai.training.prose.history.run import workspace
from ai.training.prose.run import compile_program, home

RULES = ("match", "longer", "pair", "near", "multiple", "strong")
FAMILIES = (
    "direct",
    "focus",
    "sixfocus",
    "revisit",
    "slots",
    "filters",
    "probe",
    "period",
    "ballots",
    "placed",
    "layers",
    "signals",
)
DETAILS = ("returns", "mass", "events", "progress", "stops", "disputes")
LEDGERS = (
    "local",
    "permuted",
    "sources",
    "change",
    "sixchange",
    "pivots",
    "slots",
    "filters",
    "mobility",
    "ties",
    "roles",
    "clues",
    ELECTED,
    *LABELS,
)
CORE = {"next", "six"}
FINAL = {"six", "unseen", "through"}
KEY = {*CORE, "through", "untrained"}
type Row = dict[str, str]
type Table = dict[tuple[str, str], Row]


class Settings(NamedTuple):
    """A separate literal and replacement rule for each direct ballot."""

    fallback: str
    rule: str
    six_fallback: str
    six_rule: str


def read(path: Path) -> Table:
    """Read a comparison once and check every reported contrast."""
    rows: Table = {}
    with path.open(encoding="ascii") as source:
        for row in csv.DictReader(source, delimiter="\t"):
            key = row["comparison"], row["metric"]
            before, after = int(row["base"]), int(row["hits"])
            up, down = int(row["gains"]), int(row["losses"])
            count, changes = int(row["cuts"]), int(row["changes"])
            if not (
                key not in rows
                and before + up == after + down
                and up + down <= changes <= int(row["active"]) <= count
                and after <= int(row["written"]) <= count
                and int(row["up"]) + int(row["down"]) <= int(row["pages"]) <= count
            ):
                raise ValueError(("Invalid pair", key, row))
            rows[key] = row
    return rows


def choose(direct: Table) -> Settings:
    """Implement the declared development tie order, never consulting test."""
    first = int(direct[("one.whole", "next")]["base"])
    third = int(direct[("three", "next")]["hits"])
    single = int(direct[("one.whole", "six")]["hits"])
    several = int(direct[("three.whole", "six")]["hits"])
    fallback = "one" if first >= third else "three"
    whole = "one" if single >= several else "three"
    eligible: list[str] = []
    for rule in RULES:
        name = f"joint.{fallback}.{rule}"
        both = [direct[(name, k)] for k in ("six", "through")]
        if all(int(row["hits"]) > int(row["base"]) for row in both):
            eligible.append(rule)
    plus = max(
        eligible or RULES,
        key=lambda r: int(direct[(f"joint.{fallback}.{r}", "next")]["hits"]),
    )
    six = max(
        RULES, key=lambda r: int(direct[(f"joint.{whole}.whole.{r}", "six")]["hits"])
    )
    return Settings(fallback, plus, whole, six)


def direct_row(name: str, metric: str) -> bool:
    """Retain the complete choice menu and matched comparisons."""
    if name in {"one.whole", "three", "three.whole"}:
        return True
    if name.startswith("observed."):
        return metric == "six"
    if name.startswith(("joint.one.", "joint.three.")):
        return metric in KEY
    if ".one." in name or ".three." in name or "-earlier.w" in name:
        return metric in CORE
    if name.endswith((".only", ".whole", ".when-available", ".shared-support")):
        return metric in KEY
    return name.endswith(".include-short") and metric == "next"


def focus_row(name: str, metric: str) -> bool:
    """Keep denominators for the chosen direct ballot and article attribution."""
    if name in {"all", "all.over-P", "clear", "separate", "interior"}:
        return True
    if name.startswith("unknown") or ".short-" in name or name == "known":
        return metric == "next"
    if name.endswith(".over-P") and name not in {
        "clear.over-P",
        "interior.over-P",
        "separate.over-P",
    }:
        return False
    if name.startswith("all."):
        return metric in KEY
    return metric in CORE


def ballot_row(name: str, metric: str) -> bool:
    """Keep the four principal controls along with comparisons on shared sites."""
    if ".over." in name:
        left, right = name.split(".over.")
        return (
            left[2:] == right[2:]
            or (left.startswith("J.") and right in EXCHANGES.values())
        ) and metric in {*CORE, "through"}
    return metric in {"next", "two", "three", "six", "ending", "short", "through"}


def keep(family: str, name: str, metric: str) -> bool:
    """Keep only interpretable leading comparisons and controls."""
    if family == "direct":
        return direct_row(name, metric)
    if family in {"focus", "sixfocus"}:
        return focus_row(name, metric)
    if family == "probe":
        return name in SECONDARY or metric in {*KEY, "unseen"}
    if family == "ballots":
        return ballot_row(name, metric)
    if family == "period":
        return (
            metric in {*CORE, "ending", "through"}
            if ".n" not in name
            else metric in CORE
        )
    return secondary(family, name, metric)


def revisit_row(name: str, metric: str) -> bool:
    """Every accepted change of origin preserves the first three positions."""
    if "." not in name or name.startswith("opposite."):
        return metric in {*FINAL, "untrained"}
    if name.startswith(("E.", "P.", "J.")):
        return name.endswith(".both") and metric in FINAL
    return metric in {"six", "unseen"}


def secondary(family: str, name: str, metric: str) -> bool:
    """Restrict second passages to the measures that can change."""
    if family == "signals":
        return metric == "next" or (
            metric in {"two", "three", "six", "through"}
            and (name.count(".") <= 1 or ".in-" in name or ".over-" in name)
        )
    if family in {"layers", "placed"}:
        return (
            name.startswith("all.")
            or name in {"J.elected", "J.combined"}
            or metric in {*CORE, "through", "unseen"}
        )
    if family == "slots":
        simple = {*KEY, "two", "three", "unseen"}
        return metric in (
            simple
            if "." not in name or ".check." in name or ".rest" in name
            else {*CORE, "unseen"}
        )
    if family == "revisit":
        return revisit_row(name, metric)
    if name.endswith((".eligible", ".active", ".separate", ".indirect")):
        return metric in {*CORE, "through"}
    return metric in CORE if ".over." in name else metric == "next"


def verify(tables: dict[str, Table]) -> None:
    """Cross-check exposure, chosen replies and attribution independently."""
    direct = tables["direct"]
    for family, name in (
        ("focus", f"joint.{FALLBACK}.{RULE}"),
        ("sixfocus", f"joint.{SIX_FALLBACK}.whole.{SIX_RULE}"),
    ):
        for (label, metric), row in tables[family].items():
            if label != "all":
                continue
            if {**row, "comparison": name} != direct[(name, metric)]:
                raise ValueError(("Published reply differs from rule", family, metric))
    reference = tables["focus"][("all", "six")]
    partition = [
        row
        for (name, metric), row in direct.items()
        if name.startswith("observed.") and name.count(".") == 1 and metric == "six"
    ]
    if sum(int(r["cuts"]) for r in partition) != int(reference["cuts"]):
        raise ValueError("Six-token presence does not cover the same openings")
    for family in ("focus", "sixfocus"):
        if any(
            int(row["hits"])
            for (key, metric), row in tables[family].items()
            if key == "all" and metric == "unseen"
        ):
            raise ValueError("Direct reply with no witness")
    if any(
        int(row["hits"])
        for (_, metric), row in tables["filters"].items()
        if metric == "untrained"
    ):
        raise ValueError("A retained training ballot has an unobserved answer")
    followup(tables)
    combined(tables["layers"], tables["ballots"])
    matched_clues(tables["signals"])


def matched_clues(rows: Table) -> None:
    """Check reversed choices, vote counts and whether any reply lacked a witness."""
    for (name, metric), record in rows.items():
        if metric == "untrained" and int(record["hits"]):
            raise ValueError(("Unwitnessed training reply", name))
        if metric != "next" or name == "available" or name.count(".") != 1:
            continue
        if record["cuts"] != record["changes"]:
            raise ValueError(("Same first word in two alternatives", name))
        for key in ("cuts", "base", "hits"):
            if sum(
                int(rows.get((f"{name}.k{k}", "next"), {}).get(key, "0"))
                for k in range(2, 7)
            ) != int(record[key]):
                raise ValueError(("Clue position partition", name))
    if ("first.E.opposed", "next") in rows:
        left = rows[("first.E.opposed", "next")]
        right = rows[("first.U.opposed", "next")]
        if any(
            left[x] != right[y]
            for x, y in (("cuts", "cuts"), ("hits", "base"), ("base", "hits"))
        ):
            raise ValueError("Opposed choices should exchange their hits")


def combined(layers: Table, ballots: Table) -> None:
    """Check both prior votes on all openings."""
    for (name, metric), row in layers.items():
        if name != "all.J":
            continue
        before = ballots[("T.any", metric)]
        after = ballots[("history-plus-full", metric)]
        if (
            row["base"] != before["hits"]
            or row["hits"] != after["hits"]
            or row["cuts"] != before["cuts"]
            or row["cuts"] != after["cuts"]
        ):
            raise ValueError(("Combined results differ", metric))
        for pair in ("J.over-E", "J.over-P", "E.over-S", "E.over-U"):
            whole = layers[(f"all.{pair}", metric)]
            groups = [
                layers.get((f"{part}.{pair}", metric), {})
                for part in ("neither", "both", "left", "right")
            ]
            for key in ("cuts", "base", "hits", "changes", "gains", "losses"):
                if sum(int(group.get(key, "0")) for group in groups) != int(whole[key]):
                    raise ValueError(("Direct eligibility partition", pair, metric))


def followup(tables: dict[str, Table]) -> None:
    """Check every export against the previously recorded interventions."""
    for label, source, comparison in (
        ("J-rest", "slots", "J.rest-repeated"),
        ("E-rest", "slots", "E.rest-repeated"),
        ("E-rare", "filters", "E.rare.top.indirect"),
        ("E-top", "filters", "E.rare.top.active"),
        ("J-phrase", "filters", "J.phrase.top.active"),
    ):
        for (name, metric), row in tables["probe"].items():
            if name != label:
                continue
            earlier = tables[source].get((comparison, metric), {})
            for key in ("changes", "gains", "losses"):
                if row[key] != earlier.get(key, "0"):
                    raise ValueError(
                        ("Experimental ledger mismatch", label, metric, key)
                    )
    for (name, metric), row in tables["period"].items():
        if name.startswith("guard."):
            base = tables["focus"][("all", metric)]
            if row["base"] != base["hits"] or row["cuts"] != base["cuts"]:
                raise ValueError(("Return baseline changed", name, metric))
    original = tables["probe"][("J-phrase", "next")]
    recount = tables["ballots"][("J.allow", "next")]
    if any(
        recount[key] != original[key]
        for key in ("hits", "changes", "base", "gains", "losses")
    ):
        raise ValueError("First tied-column recount changed")


def common_rows(table: Table, result: str, extra: str = "") -> None:
    """Match independently calculated token, pairing and article counts."""
    groups = {
        "all": "all",
        "clear": "clear",
        "word": "alpha",
        "first_row": "first",
        "later_row": "later",
    }
    if extra:
        groups = {"all": extra}
    found = set()
    for row in csv.DictReader(result.splitlines(), delimiter=" "):
        key = row["group"]
        if key not in groups:
            continue
        found.add(key)
        for label, horizon in (
            ("next", "1"),
            ("two", "2"),
            ("three", "3"),
            ("six", "6"),
            ("through", "_full"),
        ):
            own = table[(groups[key], label)]
            compare = {
                "base": "base" + horizon,
                "hits": "trial" + horizon,
                "cuts": "n" + (horizon if horizon in {"2", "3", "6"} else ""),
            }
            if horizon in {"1", "6"}:
                compare.update(
                    {
                        "changes": "diff" + horizon,
                        "gains": "win" + horizon,
                        "losses": "lose" + horizon,
                    }
                )
            if horizon == "6":
                compare.update({"up": "pages_up", "down": "pages_down"})
            for ours, theirs in compare.items():
                if own[ours] != row[theirs]:
                    raise ValueError(
                        (
                            "Shared score mismatch",
                            key,
                            label,
                            ours,
                            own[ours],
                            row[theirs],
                        )
                    )
    if found != set(groups):
        raise ValueError(("Shared groups missing", set(groups) - found))


def compose(root: Path, work: Path, split: str, dest: Path) -> Path:
    """Place the J-elected revisions over J-full for the shared One scorer."""
    panel = data(work / f"{split}.J-full")
    revised = data(work / f"{split}.{ELECTED}")
    one = data(root / "prose" / "literal" / f"{split}.one")
    training = data(root / "links" / "index" / "text")
    cuts = panel[::7]
    start = 0
    with dest.open("wb") as combined:
        for i in range(0, len(revised), 7):
            n = revised[i]
            stop = bisect_left(cuts, n, start)
            combined.write(panel[7 * start : 7 * stop])
            start = stop + int(stop < len(cuts) and cuts[stop] == n)
            if tuple(revised[i + 1 : i + 7]) != tail(training, one[8 * n + 5]):
                combined.write(revised[i : i + 7])
        combined.write(panel[7 * start :])
    return dest


def independent(work: Path, split: str, *, pilot: bool) -> None:
    """Obtain each score again with the shared program and no history flags."""
    with tempfile.TemporaryDirectory(dir=work) as temp:
        binary = compile_program("score", Path(temp))
        root = home(pilot=pilot)
        full = compose(root, work, split, Path(temp) / "combined")
        for name, mode, file, label in (
            ("focus", FALLBACK + "_col", "change", ""),
            ("sixfocus", SIX_FALLBACK, "sixchange", ""),
            *(("probe", "one_col", extra, extra) for extra in SECONDARY),
            *(("ballots", "one_col", extra, name) for extra, name in EXCHANGES.items()),
            ("placed", "one_col", "", "J.combined"),
        ):
            report = subprocess.check_output(
                [
                    binary,
                    root,
                    split,
                    mode,
                    "file",
                    work / f"{split}.{file}" if file else full,
                ],
                text=True,
            )
            common_rows(read(work / f"{split}.{name}.tsv"), report, label)
            print("Shared score agrees", split, label or name)


def archive(base: Path, split: str, *, pilot: bool) -> None:
    """Create reproducible reports inside scratch, leaving all inputs in place."""
    tables = {key: read(base / f"{split}.{key}.tsv") for key in FAMILIES}
    if split == "dev" and not pilot:
        selected = choose(tables["direct"])
        if selected != Settings(FALLBACK, RULE, SIX_FALLBACK, SIX_RULE):
            raise ValueError(("Development choices changed", selected))
    verify(tables)
    out = base / "report" / split
    out.mkdir(parents=True, exist_ok=True)
    with (out / "scores.tsv").open("w", encoding="ascii", newline="") as f:
        header = ["family", *next(iter(tables["direct"].values())).keys()]
        writer = csv.DictWriter(
            f, fieldnames=header, delimiter="\t", lineterminator="\n"
        )
        writer.writeheader()
        for family, table in tables.items():
            for (name, metric), row in table.items():
                if keep(family, name, metric):
                    writer.writerow({"family": family, **row})
    for key in DETAILS:
        (out / f"{key}.tsv").write_bytes((base / f"{split}.{key}.tsv").read_bytes())
    results = [*FAMILIES, *DETAILS, "examples", "slot-examples", "probe-examples"]
    with (out / "outputs.sha256").open("w", encoding="ascii") as digest:
        for key in [*LEDGERS, *(x + ".tsv" for x in results)]:
            path = base / f"{split}.{key}"
            with path.open("rb") as f:
                value = hashlib.file_digest(f, "sha256").hexdigest()
            print(value, path.name, sep="  ", file=digest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--choose", action="store_true")
    parser.add_argument("--independent", action="store_true")
    args = parser.parse_args()
    root = workspace(pilot=args.pilot)
    if args.choose:
        if args.split != "dev":
            parser.error("Select only on development")
        print(choose(read(root / "dev.direct.tsv")))
    elif args.independent:
        independent(root, args.split, pilot=args.pilot)
    else:
        archive(root, args.split, pilot=args.pilot)
