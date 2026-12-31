# When a writer reads its own beginning

The [description writer](../../write/plan.md) places a whole short row against a
long one. A written word gives another visible position. If the writer asks
again from there, which of its remaining decisions change? Does this allow a
whole answer that the first pass could not write?

This is a follow-up after seeing the initial development results for
[one-shot writing and supplied prefixes](../plan.md), before comparing the paths
below. No rule changes its training or receives new source material. These
checks use the same paired pages, responses and End decisions.

## Three comparisons

1. **After the writer's own first word.** At each ordinary question, including
   those with a supplied prefix, check whether the proposed first word agrees
   with the publisher. If so, a question is also available after writing this
   word. Is the remaining proposal identical, including its stopping state? Do
   any changes help or spoil complete recovery? Score this condition separately
   from the unconditional tests.
2. **After a longer correct beginning.** Repeat at each positive length through
   which the full answer offered at Start agrees with the original. Include a
   cut just before a proposed End. A correct beginning may stop early. Repeated
   cuts of one answer are related, so show pages as well as opportunities.
3. **Write, move and ask again.** Start at the empty opening, write one real
   token and ask the same writer to continue from the resulting row. Repeat
   until End. Compare with accepting the first proposal through End. Also try
   asking after every 2, 3 or 6 real tokens. If a reply reaches End before that
   many tokens, take End. At an exact boundary decide on End in the next
   request. A pass or cap before writing the required tokens fails. Repeat from
   each supplied nonterminal prefix. The main comparisons count complete
   recoveries, gains and losses on the same pages.

The last comparison asks the writer to choose the words to supply to itself. A
label that was unavailable as a whole may occur at an earlier cut in an
unrelated training article. Keep the
[training exposure](../plan.md#new-combinations) and no-shared-run screens.
Distinguish continuations with at least two unseen remaining tokens as a
sequence. Different selected rules for writing from Start and continuing are a
separate two-rule comparison.

## Which questions can be answered from the sealed ledgers?

Consider checking exact agreement with the original row. The first request is
available. If every word accepted so far agrees, the next request is precisely
one already answered in the prefix ledger. At the first differing word, End,
pass or cap, exact recovery is impossible. Otherwise this process reaches a
decision immediately after the last original word. Accept only End. No later
position in the original is used to choose what to write.

Thus for a deterministic writer the first error and exact recovery are
computable for every article, even when an incorrect continuation might have
gone on indefinitely. Work backward from the last position to reuse answers for
different, independently supplied openings. Verify this method against direct
replay on small examples and on real prompts where a live interface is
available. The comparison cannot assess the quality of text following a wrong
turn. A live replay can examine such continuations separately.
