# How to test the change of a boundary

The [initial plan](plan.md) preceded inspection of paired training examples. The
[initial digests](initial.sha256) also cover the independent writing requests.
The following decisions use observations, calibration and development. The
[implementation digests](freeze.sha256) fix this protocol, the reading
instructions and the programs before the evaluation. No outside lexical tables,
grammar, grammatical categories, name lists or topic labels enter these
decisions. The exact cutoffs, voting rules, operational meanings of a boundary
and judgments about sufficiency of evidence are our experimental choices.

## Data a writer receives

Use the [paired introductions](../../corpus/simple/plan.md) and no other
training text. Learn only from the main training partition. Each row contains
the two introductions to one subject. We take their verification as evidence
that there is a subject in common. Agreement on specific claims is a further
question. Keep ordinary English and Simple English in their existing order
within each publication and count a page only once when tallying distinct
witnesses.

Use **calibration and development** for exploratory work. For final comparisons
report reserve and test separately. Repeat on the different-title reserve and
test, without using any training rows from that cohort. Also test the 96
independently authored pairs. A second task order, with the two publications
exchanged, is a separate check on direction. None of the writing procedures
changes during evaluation. Article IDs, metadata, overlap screens, genuine
continuations and the alternative text for a request are unavailable to the
decision. Only anonymous running numbers identify questions inside the compiled
program. Each decision states a change to the supplied text or abstains. Seal
all requested answer tables before evaluating them, including before the
diagnostics in which part of a genuine change is revealed.

The most frequent final Mass in training is a period. Use the resulting complete
units, dropping any incomplete tail. Keep punctuation tokens separate and fold
case. Use a single unit of 6–96 tokens for splitting. For joining use two units
of 3–96 tokens each and at most 128 combined. These lengths exclude the two
terminal marks. Cutoffs can exclude short statements, especially where a period
interrupted a name or number. Except for the initial positions used in the
writing tests, training can use a single unit or adjacent units anywhere in an
introduction. Treat every independent authored request as eligible, requiring
the specified one or two complete units.

- In the main direction split the first English unit, and separately join the
  first two Simple units.
- In the mirror direction split the first Simple unit, and separately join the
  first two English units.
- Use both directions of the authored pairs for exact, mechanical comparisons.
  Select the direction of the blind reading independently for each item.
- Ask every writer on **all** eligible openings determined by the supplied side.
  A reference is the entire requested number of complete initial units from the
  other rendering, including terminal marks, even if too long or short to supply
  as input. A missing reference counts as a miss. The ordinary two-unit
  reference may describe different facts. We also count agreement through the
  first mark alone.

All case-folded outputs omit the shared last mark in the working tables. Source
and answer comparisons include its effect. Keeping the source, including on
abstention, cannot produce exact agreement on a change of unit count. A true
continuation test uses the first token of the next complete unit withheld from a
supplied single opening in the **same** publication. It receives no other part
of that page.

## Measuring an exchange

The [paper](../../../symbols.md) motivates taking two Collections as flanks,
asking which intervals have been observed between them, comparing the sets of
signed positions, and changing origins. A schematic local observation is

```text
… A U B … .
… A V B … .
```

Here `U` is the old interval in the single unit and `V` contains exactly one
internal mark in the double. Either flank can extend all the way to its edge.
Require at least two adjacent identical Masses in each flank, with an alphabetic
token among the nearest two on each side. Allow `U` to have 0–5 tokens and `V`
to have 0–3 before and 0–5 after its mark. Trim equal edges into the flanks.
Among alternatives take the longest joint agreement, then the larger shorter
flank and finally the smallest total change width. Keep the number of ties.
Discard tied placements from training and treat them as ambiguous in evaluation.
Retain all unambiguous occurrences on a page for the positional comparisons.

A writer scans possible intervals in the supplied row alone, asking whether they
match a witnessed `U` when splitting or `V` when joining. Consider both
publication orders together in training. Each use of a possible exchange
supplies two ordered lists proceeding outwards one position at a time to the
left and right. At most 12 positions on either side are available from a single
observation. Consider the leading equal runs on the two sides. Let `l` and `r`
be their lengths, and `k` the supplied interval width.

- **Joint** prefers a single observation matching on both flanks, then larger
  `k + l + r`, then larger `min(l, r)`. Count distinct pages with this strongest
  agreement, then all pages offering the same exchange.
- **Across** permits the largest `l` and largest `r` to come from different
  observations of the same exchange. They may still come from one observation.
  Prefer support on both sides, then the same lengths, the smaller of the two
  counts at each maximum, and the total supporting pages.
- Use earlier position, shorter supplied interval and spelling to resolve
  remaining ties. Without any flank agreement these procedures prefer the
  longest attested interval, then the most common exchange and proximity to
  halfway. If no interval is known, abstain.

### Local and whole outcomes

On all eligible openings record exact whole agreement, uptake, first-unit
agreement, exact prior occurrence of each output as a whole training unit or
pair, verbatim inclusion in the supplied text, change of any token containing a
digit and additions or losses of uncommon words. Here an uncommon word means an
alphabetic token occurring fewer than once per thousand training tokens,
including unseen spellings. The addition and loss tests use sets. A change can
keep all uncommon words and still alter a fact.

After writing, isolate pages where both openings were eligible and a unique
exchange is observable across them. **Exact local** requires both supplied
endpoints and the exact replacement. Also count agreement on the site alone, the
wording alone, and the text after applying that local operation. The last
measure permits two different placements with the same result. A **complete**
observation agrees through both ends. A **partial** one agrees locally and can
differ in other words, facts or order. We cannot assume even complete exchanges
are equivalent in Meaning.

For joint success require both directions correct on the same page. For digit
changes, added or lost words, verbatim inclusion and previous use, the
two-direction screen instead flags either occurrence. Keep paired gains and
losses on exactly the same pages for each named contrast.

The primary comparison for these observations is Across versus Joint. Compare
both with left alone, right alone, nearest neighbors without longer runs,
reversed sides, frequent and longest exchanges without flank evidence, and the
following controls.

- Keep, or insert a mark halfway or remove the intervening mark.
- Hold Joint's chosen interval fixed and use the most frequent replacement for
  it. Another control fills the **entire selected span** with just a mark on
  splitting or nothing on joining. A separate punctuation-only control preserves
  every other supplied token, placing the new mark at the start of Joint's
  chosen span.
- Ask the opposite writer to recover the input from each of Joint's top four
  observed proposals in rank order. Take the first that comes back exactly.
  `cycle` abstains on failure. `reverse` falls back to Joint.
- Compare requiring a single both-sided witness, two such pages, a combined
  flank width of four, or two pages with the same exchange anywhere.
  `independent` requires a both-sided witness and a second page with the same
  exchange. `guarded` adds the uncommon word set test. `group` alone requires
  two distinct both-sided pages in this bank.

For an additional observation pass, withhold every page supplying a direct
exchange. Find both intervals of an already known change between the same
two-token flanks on **different** remaining pages. Admit one new occurrence per
four-neighbor exchange absent from direct examples. Keep the original
source-side surroundings on each side of the new observation. Compare the
augmented bank, additional rows alone, and the same support restrictions. This
tests reuse of learned intervals between new flanks. The two later pages need
not be about the same subject.

Also ask whether using only complete training exchanges helps. Compare Joint and
Across on this restricted bank. `conserve` uses Across with both flanks
supported, at least two pages attesting the exchange, and exact preservation of
the multiplicities of uncommon words and tokens containing digits. More
restrictive alternatives require nonempty replacement sites, a joint witness, a
longer span, two joint witnesses or an exact inverse. Compare changing the first
new opening word using the positional evidence below. None of these restrictions
guarantees meaning preservation.

### Repetition screens

Use exact equality of normalized complete introductions against earlier
paragraphs for the shared `.clean` screen. Separately keep digests of all
complete training units and adjacent pairs, even those too short to issue.
`fresh` requires `.clean` and no complete reuse of the single unit or the pair.
`new_units` also excludes reuse of **either** member of the pair as a unit. A
frame comprises the two neighboring tokens on each side and both intervals.

- `diffuse` takes the first fresh page per frame within one orientation and
  partition after removing the ten most frequent exchanges by training page
  count.
- `frame_new` tests the direct bank. `unseen_both` requires `new_units` and
  absence of the frame from both banks. `separated` is the intersection of
  `unseen_both` and `diffuse`.
- Also report first occurrence per exchange, unobserved replacement forms, and
  the exclusion of possible internal abbreviation or numeric periods. The last
  heuristic flags a preceding token of at most two characters, two numeric
  neighbors or a lowercase start just after the mark. It misses some bad cases.
- As a broader overlap check, require a common token multiset of at least three
  fifths the length of the longer rendering. This says nothing about truth or
  order.

These are descriptive subsets. Even different four-neighbor frames can be
instances of one recurrent construction. No independence of overlapping page
openings, words, templates or evaluations is assumed.

## A further alignment inside the new opening

Group directly observed changes with identical `U` and `V` except at the
position just after the mark. Require at least two competing alphabetic Masses,
each observed on three or more pages. The 56 resulting changes share nine
possible occupants. This vocabulary is discovered from the paired placements.

Set aside all pages supplying direct changes. On remaining pages, observe pairs
of adjacent units in both publications. When a candidate occupies the first
position of the second unit, take every earlier word and its positions relative
to Start and End of the first unit. Keep up to 16 positions from each origin,
and also a version ignoring position. Count distinct pages per triple of earlier
Mass, position and later opening. In the reordering study below also exclude
every page supplying an unambiguous reordering.

For any competing set count an earlier Mass at a given position as evidence if
at least two pages support that opening and no page supports a competitor there.
Take the strongest such page count. Use frequency among the original
alternatives on ties or when none qualify.

Compare signed evidence from **either boundary** with sign reversal, one-token
cyclic displacement, Start alone, End alone, the first token alone, omitting the
first token, omitting position entirely, and restricting position-free evidence
to the same visible 16-token ends. Compare the most common answer in the
original alternative set, the most prevalent candidate on the independent pages
and the corresponding alternative tie decisions.

Two diagnostics use additional information deliberately. Given the exact source
site, decide the whole replacement. Given the source, the site and the **rest**
of a true replacement with one post-mark position withheld, choose that word
alone. Count unavailable true words as misses when the observed alternative set
exists. Keep the conditional count where the answer is present as well. Neither
diagnostic enters any unrestricted answer. Applying the opening rule to a free
proposal leaves its original site and other words unchanged.

## Three nonlocal questions

### Can a Collection move around another?

Compare `A L B R C …` with `A C … . M B …`. Require a common nonempty beginning
`A` and at least two identical positions each in `B` and `C`. Require a letter
word or a decimal in `A`, `B` and the first two symbols of `C`. Allow up to five
positions each in `L` and `R` and up to eight in `M`. Prefer the greatest total
exact agreement in the three pieces, then the longest minimum piece and the
smallest total width of the intervening Collections. Set aside tied maxima.

Select the most frequent family by independent pages with the same nonempty `L`
and `R` and a nonempty `M`. Keep witnessed lengths and invariant columns at each
length for `A` and `B`, plus the invariant beginning of `C`. Keep the most
frequent remainder of `M` after its first word. Accept competing first words on
at least three pages each. Also allow repetition of the first or last word of
`A` when each such position has been used with at least two different spellings.

The resulting family has 88 observations. `A` has length 2, 3 or 4. `B` has
length 3 or 4 with a comma fixed at the third position in the latter. `L` is
`( born`, `R` is `)`, `C` starts with `is` and `M` has the recurring ending
`was born on`. Its most common first words are `she` and `he`. The experiment
measures spellings. It cannot establish anyone's identity or the correctness of
a pronoun.

For new openings require a unique placement and carry the entire remainder of
`C`. In the inverse carry everything after `M` as `B`. Compare recovery using a
fixed earlier length and inserting at the first occurrence of the invariant
beginning of `C`. The latter can be sufficient. The inverse can discard several
different admissible new openings, so recovery alone cannot validate those
opening choices.

For the new opening compare using `A C`, the complete original and the same
`A C` words at their original offsets with the intervening space masked. Count
whole-reference agreement and agreement with the later opening independently in
each publication. Report all applications and the conditional subset where a
withheld word is in the two-word competing set. Report earlier exact use of the
new first unit separately. Also count new payloads where neither `A` nor `B` was
a payload in these 88 training observations.

### Can a new opening repeat a new word?

Search the paired observations for an uncommon word in the first position after
a new boundary that also occurred in the preceding source. For each previous
occurrence examine offsets of up to two positions from each neighbor's first
occurrence. Also count absolute positions from Start. Give each distinct
repeated spelling one vote per origin and position. Select the strongest
relative anchor. Test recovery of actual subsequent opening words on new inputs,
also when a held-out word repeats an uncommon supplied word. Compare first,
second, last and learned fixed positions, an adjacent position, the opposite
sign and a common repeated spelling. Always retain the unrestricted count.

For actual splits require a nonempty supplied interval, competing literal
openings, a boundary with no prior insertion, and no uncommon extra words in the
supplied or remaining replacement interval. Require three different repeated
spellings for a relative position. Five forms qualify. `copied` takes the most
supported applicable form, earliest site first. The leading form (`bare`)
changes `who` into a mark followed by the word one position before the first
`(`. Eleven different earlier spellings support it.

The eleven observations have 8–25 intervening positions after the anchor, always
including `)`. Require both properties for `bounded`. For `separate` also
require the immediate neighbors of the exchange each to have occupied their left
and right positions in these direct repeat observations. For `shared` expand
both observed sets using **all** training occupants of the same changed
position, including the literal openings. Compare requiring both neighbors from
one observation (`coupled`) and reversing them. Assess additional applications
separately, including spellings absent everywhere in training. Try the reverse
on genuine pairs. A literal opening can match an independent author's spelling
even when a repeated word would also make sense.

### Can the two changes operate in either order?

Apply the two independent procedures to the first available unit, keeping any
unit already following it. If the repeated-word split comes first, relocate `B`
in the newly created first unit. If relocation comes first, the previous origin
`(` goes away. The word at position −1 relative to it is now at −1 relative to
the beginning of `C`. Use this as a proposed new origin and shorten the
permitted distances by the observed widths of `L B R`. Remove invariant
requirements accounted for in the displaced material and the new origin. Retain
both immediate neighbor tests and the observed lengths of `A`. Reject the
transfer if the old anchor is still present. This makes an unchanged origin's
failure unsurprising on transferred cases.

Compare the two three-unit renderings up to the order of their last two units,
first with the copied last word of `A`, then with the independently selected
opening for `M`. Score recovery with the order supplied and also by trying both
orders without it, requiring a unique result. Give the fixed-ordinal control its
own ordinal decoder. Compatibility of its output with the transported decoder is
a separate diagnostic. Count exact agreement against the other account's first
three complete units.

Finally apply the proposed additional origin to independent openings lacking the
original mark. Compare the observed word at the old position in the other
account if available, especially when the two initial Collections differ. Check
actual future opening words separately. Include copying the word before the
first frequent Mass after the initial token as a control. A transported position
can already have been seen under another exchange.

## Illustrative scope change

The [demonstration](demo.py) uses a fictional writer named Lorin Vexley and an
example chosen after inspecting training. It also accepts a version with `not`
inserted before `a writer who wrote three books`. This changes no Mass at either
immediate flank of the boundary. Check whether both outputs can be inverted, and
compare what is now asserted about the books. Keep these deliberately
constructed examples outside every reading and evaluation count.

## Blind readings

Use the [reading instructions](readers.md) and the
[fixed assignment procedure](panel.py). Choose 12 split and 12 join requests per
authored topic by a stable ordering of digests. Evaluate Across, Conserve, the
halfway or removal control and the reference from the independent author. On
authored pairs only, include a damaged reference made by exchanging two
different uncommon shared words when possible.

Sample article subjects without replacement within the main cohort, separately
by partition, in this order. Draw ordinary sources by eligibility alone. Require
`.clean` for later groups. Take all remaining eligible examples if a quota
cannot be reached. Keep the directions and groups distinct.

| Group                                  | Reserve | Test | Renderings for comparison                                      |
| -------------------------------------- | ------: | ---: | -------------------------------------------------------------- |
| Ordinary split                         |      24 |   12 | Across, Conserve, halfway, other account                       |
| Ordinary join                          |      24 |   12 | Across, Conserve, removal, other account                       |
| Reordered join                         |      12 |    4 | Inverse, fixed length, Across, removal                         |
| Both orders                            |      20 |    8 | Both orders with copied or contextual opening, fixed ordinal   |
| Additional repeated-word split         |      15 |    8 | Copy, fixed position, contextual or common opening, mark alone |
| Directly supported repeated-word split |      15 |    8 | Same alternatives                                              |
| Repeated-word join                     |      12 |    6 | Copy inverse, removal of mark and repeated word, Across        |
| Reordered split                        |      20 |    8 | Copy last, contextual or globally common opening, Across       |
| Complete agreement split               |      18 |    8 | Same methods as ordinary split                                 |
| Complete agreement join                |      18 |    8 | Same methods as ordinary join                                  |

Use only the main publication direction for these article readings. The two
specialized split groups with repeated words require `shared`. Distinguish those
admitted by `separate` from those newly admitted. Require both orders available
for the three-unit comparison. Do not present a missing proposal, or an article
reference over 192 tokens. It remains a miss.

Each distinct proposed text for a subject goes to three separately prompted
agents from the same model family. Each receives the rubric, an anonymous packet
of unrelated questions and no answer key or method names. Each arm has 12
packets, with at most one proposal per subject per packet. Questions and
alternatives are independently permuted by stable digests. Identical proposals
in one question receive identical judgments. Require exact packet digests, item
order and complete judgments.

Count the majority of the **same reader's conjunction** of naturalness and
preserved claims, and the stricter version also requiring no new assumption.
Report these separately from each component, unanimity, individual arms and
paired gains and losses. The strict conjunction is the primary reading measure.
Reader agreement is evidence from related automated judges. Independent human
validation and a general proof of equivalent Meaning remain open.
