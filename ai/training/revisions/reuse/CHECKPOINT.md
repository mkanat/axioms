# Handoff

Development and training-only reserve completed, audited and archived in
`results`. Twenty tests passed. The [reserve](reserve.md) gained 570 complete
paragraphs with Signed, 383 from two Draft capitalization changes. Two-use
choice scored 68.73% over 4,082 pages and 69.38% excluding repeated exchanges
and frames. Aligning six visible rows gave Extend +1,159 against copying and
+801 against ordinal pairing. Main and supplementary manifests are frozen.

Test released by revision_data, including dates and original `links/test.*`.
Wait until **16:20 UTC** for heavy I/O. No test access yet. No processes or
readers running. From [reproduce.md](reproduce.md) run only the loop with
`for sample in test`, retaining existing background. Then `reading prepare`.
Masked reading needs two independent fresh readers, one each for
`$w/test.blind/questions.{a,b}.txt` using only [rubric.md](rubric.md). Save
`$d/votes.{a,b}.txt` and run `reading score`. If readers unavailable record
omission.

Scratch helpers `python3 "$w"/report.py test.blind test.paired`, `validate.py`
with same arguments and `reader_report.py` without arguments. Copy aggregate
TSVs except spelling.tsv and issued/truth/visible/depth.txt as for development.
Finish README including test, reader limits and reserve link. Create
`inputs.sha256` for other.tsv and question packets, `results.sha256` for
manifests, votes and results. No raw texts in Git.
