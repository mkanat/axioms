# Pairing Wikipedia paragraphs across releases

We have two snapshots of English text. A page ID connects two complete articles.
Within a page we align [Collections of Masses](../../../symbols.md) using their
spelling and the order of their positions. The page need not retain all its
paragraphs or even their order.

## Publication

Take the shared [2023](../articles/README.md) and [2026](../links/README.md)
partitions. A page ID belongs to the same split across snapshots. Preserve the
tokenized text including case. Use no link destinations, page titles, date
fields or later observations to pair paragraphs.

- **Leads** give the first paragraph in each retained article when both versions
  have at least one paragraph. Use the first nonempty line in the old article
  and the first prose paragraph in the new one, even where the two are about
  different things. This position-only pairing lets a writer see the old lead
  without assuming any amount of the new text survives.
- **Pairs** compare any earlier paragraph to any later paragraph **on the same
  page**. Take every ordered triple of adjacent tokens. Keep one only if that
  Collection occurs exactly once in the entire old article and exactly once in
  the entire new article. For each pair of paragraphs count the greatest number
  of such triples that can be aligned in order, allowing gaps, with no token
  position used twice on either side. Require at least three aligned triples
  covering at least three fifths of each paragraph. Holding each paragraph fixed
  in turn, require an advantage of at least two triples over the next strongest
  partner. It follows that each retained paragraph has only one partner. Compare
  unchanged text by these same rules and retain all qualifying rows. The pairing
  admits a strong bias toward surviving wording. Report writing results for
  these cases separately from leads.
- The cutoff and margins are choices for this study. The paper supplies ordered
  positions and alignment by Mass. It does not give the cutoffs or an algorithm
  for finding the matching paragraphs.

A revision here refers to the two extracted versions. An article's wording,
boundaries and included portions can change between snapshots for reasons other
than a direct edit. For example, the earlier extraction includes lists and
headings, while the later extraction uses prose paragraphs only. Wiki templates
might render differently, a page might change topic, or the systems might
extract different text from identical source. There is no record in the earlier
data of the exact revision that supplied its text.

## Check the correspondence

The following audits were planned after the development pilot counts and before
examining any test pairs. All audit fields stay away from writers.

1. Match each published page, paragraph, revision and line of text to each
   corpus independently. Recompute the alignments by a second method on a
   deterministic page sample, including rejection and rival scores.
2. Hide one eighth of case-folded spellings on both sides simultaneously by a
   fixed function of spelling. Exclude every triple touching any hidden
   spelling. Preserve all other coordinates. Repeat the pairing rules unchanged.
   A hidden spelling appearing once in each article can now serve as an
   independent check. How often does the proposed later paragraph actually
   contain it? A correct assignment measures survival in the same passage. It
   cannot establish that every such spelling keeps its Meaning.
3. Compare with the exact same ordinal position, relative ordinal and the
   nearest neighboring paragraph. Compare counts of shared unique spellings
   without positions and an unordered count of shared triples with the same
   disjointness restriction. Report coverage as well as agreement. Record
   unchanged and changed paragraphs separately. Examine the contribution of
   reciprocity, ordered pairing and the coverage rule.
4. After writing, compare the proportion of changed text for matched pages whose
   supplied later `date_modified` is **before October 2023** and those dated
   **from January 2024**. Report intervening months separately. This leaves a
   buffer around the 1 November 2023 release. Differences on the early pages
   warn about changes arising from sources other than a new page revision. Late
   pages can have new edits elsewhere while the paragraph in question remains
   the same. Do not use the date as evidence for any prediction or assume the
   excess differences have a single cause.

## Blinded review

Use development only. Choose one paragraph per page and cap each passage at 110
tokens. Sample by fixed digests independent of the wording, reserving pages once
selected. Randomize the combined order. Give two independent readers just pairs
of texts, in earlier-to-later order, with opaque numbers.

| Cases | Sampling frame                                                    |
| ----: | ----------------------------------------------------------------- |
|    32 | Changed lead on a shared page                                     |
|    32 | Changed pair                                                      |
|    24 | Changed pair covering at most two thirds of the longer paragraph  |
|    16 | Changed pair on an early-dated page                               |
|    12 | A matched earlier paragraph and a _neighbor_ of its later partner |
|    12 | A matched unchanged pair                                          |

Each reader judges whether these are substantially the same passage of writing
(possibly revised), partly overlapping passages, different passages or unclear.
Independently, do they preserve assertions, add, lose or alter information, or
leave that unclear? Possible changes in extraction and punctuation should count
as changes of assertion only where they actually affect the information
conveyed. The readers see no source labels or other ballots. Neighboring
paragraphs may also share a passage when the article was reorganized. The strata
are descriptive. Their proportions in this packet differ from those in the
population. These are model-reader judgments, with no claim of human agreement
or historical proof.
