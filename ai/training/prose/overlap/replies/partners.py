"""Use the same exposure comparisons for partner and history exchanges."""

from __future__ import annotations

import argparse

from ai.training.completion.index import ROOT
from ai.training.prose.overlap.audit import Records
from ai.training.prose.overlap.replies import stream
from ai.training.prose.overlap.replies.exposure import Ledger
from ai.training.prose.overlap.replies.report import audit, report
from ai.training.prose.overlap.replies.run import run

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    args = parser.parse_args()
    directory = ROOT / "prose" / "partners"
    sources = [
        Ledger(name, directory / (args.split + "." + name), "one_column")
        for name in ("replies", "novel", "slot", "exchange", "agreement", "unseen")
    ]
    sources.extend(
        Ledger(
            name, directory.parent / "history" / (args.split + "." + name), "one_column"
        )
        for name in ("J-rest", "E-rest")
    )
    work = (
        ROOT
        / "prose"
        / "overlap"
        / "replies"
        / args.split
        / "-".join(s.name for s in sources)
    )
    run(Records(ROOT, args.split), sources, work)
    audit(ROOT, sources, work, pilot=False)
    stream.report(Records(ROOT, args.split), sources, work)
    report(sources, work)
