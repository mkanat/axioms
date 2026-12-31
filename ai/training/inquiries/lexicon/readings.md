# Can the elected spellings stand for similar things?

This is an evaluation on the **training inventories alone**. We can learn an
exchange and still have trouble saying what the two spellings have in common. We
have seen the inventory counts and some examples, including frequent question
words paired with ordinary function words. No answer results have been read in
this study. The judges do not see what elicited the words. Their responses
cannot affect an election or a writing decision.

## What we show

Take every unordered pair of spellings in any of the three elections. Also take
the partner of any _second_-round question spelling elected after removing the
position requirement, reversing the alignment, doubling the passage offset,
using just raw counts or requiring both immediate neighbors. Include reversed
direction only once for the same unordered pair. Each such pair will go to two
fresh agents in different arbitrary orders. Every agent sees one packet with the
same task and no method labels, paragraph, source question or answer. Vary left
and right order by a digest. Do not show an agent the same spelling twice.

Mix in one simple control for each of the following categories per packet.
Control pairs separate from the actual readings are listed in
[the packet maker](packets.py). Report control agreement. Replace a packet only
if the returned individual judgments cannot be read in full, preserving its
exact order. No result-dependent replacement or adjudication. Keep different
agents' assessments separate in the published grades. The agents share a model,
so their errors may be shared.

## Rubric

For each pair consider ordinary English, without looking anything up. Use an
established reading rather than inventing unusual contexts. Choose one letter.
If more than one applies, take the earliest in this list.

1. **F** for forms of one lexical item. Include spelling variants, inflections,
   irregular forms and established abbreviations. Keep a derivation such as a
   worker's name and the associated action separate.
2. **S** for a synonym or close alternate wording. With a common sense of each,
   replacing one with the other in some ordinary sentence could keep the same
   assertion. Do not assume two members of a category name the same thing.
3. **O** for opposites in ordinary use, including opposite directions or
   mutually contrary relations.
4. **R** for another specific relationship such as related concepts, category
   membership, derivation, typical joint use or a shared topic. Mere grammatical
   compatibility is insufficient.
5. **U** for no clear specific relationship or insufficient evidence.

## Tests

The primary lexical question asks how often **both** judges find either F or S,
and separately S alone. Keep O, R and U counts and disagreement visible. Among
question spellings with two different elected partners, compare the second
election with the position-free inventory on the same spellings. Also compare
first, third, reversed, displaced, count and two-sided elections when they
differ. Keep the count for each original inventory, including the chance of
there being no partner for an alternative.

Restrict separately to cases where both candidates have at least four letters,
the question word has at least four, and neither candidate shares a contiguous
three-letter run with it. Also require the two passage exposures B to be within
a factor of two. Repeat with candidate supports N within a factor of two. Report
even a small or empty stratum. An additional comparison holds the number of
readings constant by counting each unordered spelling pair just once per
inventory.

These are judgments of possible lexical relationships **out of context**. They
cannot establish synonymy in the observed uses. A successful continuation can
still exploit two words that refer to different things or are not related at
all. Read the [answer experiment](plan.md) separately.
