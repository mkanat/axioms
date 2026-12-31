# Revision handoff

As of 16:07 UTC all 34 manifests in `release.sha256` were verified before the
official test release. All 48 tests passed under Python 3.12 and 3.14.
Development results and reproduction instructions are in each study directory.
Development agreement on interval wording versus individual gaps gained 546 and
lost 617 paragraphs on ordinary omissions, gained 3,674 and lost 899 on blocks,
and gained zero with 711 losses on spelling families.

Under `tmp/symbols/revisions` the released
`test.{leads,pairs,evidence,counts,missing,dates}.tsv` are complete. The 62,581
leads include 32,537 identical pairs. Of 318,821 matched paragraphs, 221,240 are
identical. All five siblings were notified.

In `locations/construct/test` all four lead presentations have keys, requests,
answers and confirmations. `locations/construct/observations/test/questions` has
770,465 blind requests. No test scores yet. No processes running.

After continuation cache priority ends at 16:20 UTC, use two low-priority
workers. Follow each `reproduce.md` with `s=test`.

1. Here run `verify`, `audit` and `locate`, then both full and leads in
   `ai/training/revisions/locations`, including replay and checks.
2. In `locations/construct` prepare and write article, score and verify all
   five, then collect. Resume `observations` at `observe` using the existing
   training cache, run `text`, then both overlap checks.

Copy aggregates and checksums following development layouts. Update READMEs,
including `TEST_SUMMARY`. Hold diagnostics within the cohort pending prose
freeze. Only original `links/test.*` sources are authorized.
