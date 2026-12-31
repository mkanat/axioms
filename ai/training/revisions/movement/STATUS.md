# Held-out movement run

Completed December 31, 2026 at 16:43 UTC. The forecast and scoring procedure is
in [run.md](run.md).

## Mechanical checks

- Verified all 46 entries in [before.sha256](before.sha256), all 13 in
  [training.sha256](training.sha256), all 10 in
  [development.sha256](development.sha256), and the eight original held-out
  entries in `tmp/symbols/revisions/movement/prewidth.sha256`.
- Issued old-opening and registered `links/test.txt` widths serially, starting
  at 16:22 UTC. Verified the eight original entries again and sealed and
  verified [issued.sha256](issued.sha256), covering all ten held-out files,
  before scoring.
- Generated 1,691,676 distinct novelty requests. The complete training indices
  matched 327,250 in the first edition and 326,335 in the second.
- Ran `measure`, `audit`, and `robust` for both cohorts. Ran the document-order,
  neighbor, old-width, and linked-width checks and the novelty measurement. The
  audit selected 692 opening rows and 1,302 paired rows and checked 6,454 and
  11,729 forecasts, respectively.
- Reverified the five manifests after scoring. The table collector passed its
  cross-checks of main, robustness, and novelty totals and its format checks.
  The narrative table formatter passed its consistency assertions.
- Gated each step on memory full avg10 below 4% and I/O full avg10 below 12%.
  The command log is `tmp/symbols/revisions/movement/finish-timings.log`.

## Primary counts

| Cohort            |    Rows | Changed rows | Majority offers | Local matches | Old local matches | Full gains | Full losses |
| ----------------- | ------: | -----------: | --------------: | ------------: | ----------------: | ---------: | ----------: |
| Openings          |  62,581 |       30,044 |             175 |            96 |                43 |         28 |          27 |
| Paired paragraphs | 318,821 |       97,581 |             180 |           100 |                44 |         45 |          31 |

The order check covered 42,035 eligible pages with 261,720 sites and 267
reversed adjacencies. The majority order rule offered three swaps and matched
one. The width passes issued 978 old-opening and 1,327 linked-prose proposals.
The linked-width check counted 526 linked proposals across 525 pages.

## Outputs and omissions

- [results/](results/) contains 15 aggregate TSVs, including
  [summary.tsv](results/summary.tsv), [audit.tsv](results/audit.tsv),
  [document_totals.tsv](results/document_totals.tsv),
  [documents.tsv](results/documents.tsv), [novel.tsv](results/novel.tsv),
  [scope.tsv](results/scope.tsv), and [travel.tsv](results/travel.tsv).
- The collector's phrase-bearing `families.tsv` is confined to
  `tmp/symbols/revisions/movement/collected_test/`. Formatted aggregate tables
  are in `tmp/symbols/revisions/movement/formatted_test/`.
- Reader packets, ratings, panel tables, stories, and example replays were
  omitted. The movement study used the registered link input only for the width
  check. The separate prose writer has its own evaluation.
