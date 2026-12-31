"""Run the unchanged sparse reply checks on both selective returns."""

from __future__ import annotations

import argparse

from ai.training.completion.index import ROOT
from ai.training.prose.overlap.audit import Records
from ai.training.prose.overlap.replies import stream
from ai.training.prose.overlap.replies.groups import directory, ledgers
from ai.training.prose.overlap.replies.report import audit, report
from ai.training.prose.overlap.replies.run import run

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    args = parser.parse_args()
    base = ROOT / "prose"
    sources = ledgers(base, args.split, "support")
    work = directory(base, args.split, sources)
    run(Records(ROOT, args.split), sources, work)
    audit(ROOT, sources, work, pilot=False)
    stream.report(Records(ROOT, args.split), sources, work)
    report(sources, work)
