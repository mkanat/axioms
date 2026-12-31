"""Cross-check the earlier-row baseline and express novel gains on all fixed cuts."""

from __future__ import annotations

import argparse
import json

from ai.training.parallel.articles.breadth.literal import DATA
from ai.training.parallel.articles.consistency import rows
from ai.training.parallel.articles.recheck.broader import GATES, PAIRS
from ai.training.parallel.articles.tables import DEST

PANELS = {
    "all": "all.exact",
    "screened": "screened.exact",
    "next": "screened.next1",
    "six_text": "screened.six_text",
    "novel_matched": "screened.novel",
}


def verify(split: str) -> None:
    """Require the same activation and wins with the unchanged direct control."""
    broad = json.loads((DATA / f"{split}.report.json").read_text(encoding="utf-8"))
    table = {
        (x["panel"], x["gate"], x["method"], x["control"]): x
        for x in rows(DEST / f"{split}.confirmation.tsv")
    }
    compared = 0
    for group, source in PANELS.items():
        data = broad[source]
        for gate in GATES:
            route = data["routes"][gate]
            record = table[(group, gate, "agreement", "whole12")]
            if route["activations"] != int(record["active"]):
                raise ValueError("Different fixed-cut activations")
            if group != "novel_matched" and data["cuts"] != int(record["requests"]):
                raise ValueError("Different fixed-cut population")
            for field in (
                "changed",
                "wins",
                "losses",
                "win_pages",
                "loss_pages",
                "net",
                "minus_best",
            ):
                if int(record[field]) != route["pairs"]["agreement-whole12"][field]:
                    raise ValueError(
                        f"Different fixed-cut result for {source} {gate} {field}"
                    )
            changes = {(m, c): int(table[(group, gate, m, c)]["net"]) for m, c in PAIRS}
            for c in ("length", "agreement"):
                if (
                    changes[("confirmed", "whole12")]
                    != changes[("confirmed", c)] + changes[(c, "whole12")]
                ):
                    raise ValueError("Inconsistent comparison totals")
            compared += 1
    print(split, compared, "baseline results and gain identities verified")


def report(split: str) -> None:
    """Compare each net on novel matched sequences with all screened openings."""
    values = list(rows(DEST / f"{split}.confirmation.tsv"))
    totals = {int(x["requests"]) for x in values if x["panel"] == "screened"}
    if len(totals) != 1:
        raise ValueError("Definitions of the screened denominator differ")
    count = totals.pop()
    with (DEST / f"{split}.novel-rate.tsv").open("w", encoding="utf-8") as f:
        print(
            "gate",
            "method",
            "control",
            "screened",
            "matched_novel",
            "activated_novel",
            "net",
            "per_10000_screened",
            sep="\t",
            file=f,
        )
        for x in values:
            if x["panel"] == "novel_matched":
                print(
                    x["gate"],
                    x["method"],
                    x["control"],
                    count,
                    x["requests"],
                    x["active"],
                    x["net"],
                    round(10000 * int(x["net"]) / count, 6),
                    sep="\t",
                    file=f,
                )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--split", choices=["dev", "test"], default="dev")
    args = cli.parse_args()
    verify(args.split)
    report(args.split)
