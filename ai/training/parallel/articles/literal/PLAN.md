# Direct continuation from literal alignments

This plan fixes the comparison before the test requests are opened. The
[article study](../README.md) supplies the requests and scores the answers. This
control reads only the visible opening of the current paragraph. It cannot
consult a previous paragraph or an author ending to choose a continuation.

## Question

How far do the signed columns in
[Similarity from Symbols](../../../../symbols.md) go when the only permitted
alignments are on identical consecutive Masses? The article study also permits
an earlier paragraph from the same article to contribute to a construction.
These four controls give that study a full-corpus comparison.

## Rules

- Preserve request order, casefold and keep punctuation. Use all positions from
  all four training shards. Place the last visible token at zero. Never align
  across a paragraph boundary. The final token of a paragraph has
  `<paragraph-end>` at +1.
- For `greedy3` and `whole3`, require equality at −2, −1 and zero. When this
  fails everywhere, try −1 and zero, then zero. If even the last token is
  absent, leave the prediction empty and record a miss.
- For `greedy12` and `whole12`, extend that aligned suffix by as many earlier
  consecutive positions as have support in at least two distinct training
  paragraphs, up to twelve tokens total. The local fallback is shared. The
  repetition threshold is for the visible suffix. After selecting the suffix,
  count every occurrence in every paragraph, including multiple occurrences in
  one paragraph.
- The greedy controls select the most frequent Mass at +1. Append it to the
  opening and align again, maintaining the same width rule at every step. The
  whole controls count the complete observed sequences at +1 through +6 as units
  and take the most frequent sequence. All four stop immediately on End or after
  six tokens. A tie goes to the earliest position in corpus order across all
  four shards. No occurrence cap or list of possible answers is supplied.
- Compare on the same requests, including misses. Keep all four predictions and
  a separate record of initial alignment widths so the local fallback can be
  audited. The parent experiment supplies outcome measures. Compare the longer
  and shorter widths within each rule and both rules at each width. A recorded
  ending is only one possible continuation.

## Checks

Compare all outputs with a simple exhaustive scan of small artificial shards,
including repeated occurrences in one paragraph, vocabulary differences across
shards, unseen spellings, continuation ties, End and realignment. Before
scoring, require one result per request in the same order and verify the
stopping condition. Report the distributions of chosen widths and the number of
missing predictions. Keep files with predictions in ignored scratch storage.

## Attestation before scoring

For every nonempty proposal, scan the training positions again with the proposed
ending fixed. Count appearances of that ending alone and appearances after the
initially chosen suffix. Keep End when the proposal includes it. Record how many
trailing visible positions still have an exact joint witness with the complete
ending, up to the initially chosen width. Use −1 if the ending itself never
appears, and zero if it appears only elsewhere. Reject the run if any whole
proposal lacks a witness after its selected suffix. Report the counts for all
proposals and separately for proposals of six ordinary tokens without End. This
measures literal attestation. An unattested sequence need not be coherent or
correct.

On covered requests where both starting widths agree, require the same first
token from the two greedy rules and the same complete answer from the two whole
rules. Any subsequent difference between greedy proposals then comes from
realignment after emitting at least one token. Count how often their answers
differ and how often one retains a joint witness with the shared initial suffix
while the other loses it. Repeat with both proposals reaching six positions
without End to separate a change in stopping from other changes.
