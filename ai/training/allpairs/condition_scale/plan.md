# Does more evidence make recursive conditioning useful?

Keep the [conditioning rules](../condition/plan.md) fixed. The question is
whether opening every reachable cell improves exact recovery over one level (two
labels) with the same adjacent fallback, especially at the largest size with
both sides available. Compare separately to adjacent voting alone, voting by
total matches, two levels, unanimity across decisive states and the
single-document relaxation. Count disagreements, depths, cases reached,
answerable golds, independently pooled alternatives, and paired wins and losses.
Compare sizes at the same gaps. Report cases where deeper states newly speak and
where they overturn an answer.

Use [prepared WikiText-103](../../corpus/README.md), previously used here. Keep
the final 1,500 of 28,472 training articles out of every index. Use the first
whole articles reaching one million, ten million and then all remaining eligible
training tokens (including punctuation) in order. Treat each prepared paragraph
as one row. Case fold and allow only alphabetic origins.

For each held-out article take one alphabetic position with at least eight
tokens on either side in the same row. Index eligible positions in order from
zero. Choose the integer SHA-256 digest of the prepared article ID, big endian,
modulo their count. Skip articles without such a position. Repeat separately on
the official test articles as a small check. Never use these articles for
development. This samples articles equally. Similar topics and reused text may
remain. Selection conditions on knowing there is an internal alphabetic gap.
Give exactly eight visible positions per side, then only the same eight left
positions. Use every nonempty subset inside each window. Report agreement with
the recorded token, with no claims about stopping or unseen meanings.

Validate on artificial inputs against the literal reference. Freeze numeric
forecasts and rules before scoring any panel. Do not tune from these results.
