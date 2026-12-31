# Can another origin help the original one?

[Replacing x with a partner](../README.md) harmed open continuation compared
with keeping x. Here x keeps all the choices. A partner can supply additional
observations of the positions required. Can it help decide between endings that
x itself admits? This follow-up uses the earlier results and the study of
[partners in prose](../../../../prose/partners/plan.md) to design controls. It
precedes selecting or reading the new examples or checking any new continuation.

## Material

Use only `example` records lacking an extracted reference in the same
[English source](../../../../corpus/entries/README.md). Require a single valid
highlight for one exact token of the entry head, after folding case, and at
least four alphabetic words. Exclude every text sharing any six consecutive
alphabetic words with any of the 30,303 texts inventoried in the
[previous study](../methods.md). For shorter texts compare the whole four or
five words with all segments of that size. Also exclude identical token
sequences among new examples. Reserve candidate usages of the two positive
choices in the [new order comparison](../order/plan.md) before assigning the
remaining examples. Apply the same book and training row copy checks as in the
earlier study. The books' training observations, vocabulary and choice of
partners remain fixed.

Choose one prediction site per text. Require an eligible Frame target x
occurring exactly once in the text, an already visible alphabetic word within
six positions before x and an immediately following alphabetic token. If the
highlighted head itself qualifies, use it. Otherwise take a site away from the
highlight by deterministic hash of the record ID and position. Neither the word
there nor the withheld next token may be the highlighted occurrence. Keep the
highlighted and additional panels separate. Require x to have at least two
letters. Write l for the token at −1 from x, counting punctuation normally.

Retain one occurrence per (l,x), preferring a highlighted head. Keep at most
sixteen such pairs per x per panel. Use stable hashes of identifiers for all
remaining priorities. Score each head with equal total weight and give totals
per prefix too. The main sample is the fresh highlighted material. Check
additional sites separately, along with previously untested x spellings, literal
source template agreement, exclusion of the most common target words and
exclusion of even four shared alphabetic words covering x.

## Open choices

Use book positions to construct an unrestricted list, without supplied endings.
Include **every** alphabetic spelling c observed immediately after x in the
[universal table](../table.sha256). All rules on the same question get that
identical list. The visible prompt for this test is only (l,x). Give no method
other words from the example, answers, labels, selection ranks or headword
metadata. Preserve all ties and split credit at one and five choices. A method
with no offer scores zero. Rank by a tuple from left to right with higher counts
first.

- D is the count of x followed by c. J counts them together with l at −1 from x.
  The primary literal rule is (J,D). Also report D alone.
- W is the number of distinct earlier
  [Frame partners](../../../../meaning/open_transfer.md) y of x with l at −1 and
  c at +1 in an observation at y. Use the complete sets, including all ties for
  third. They came from Brown and Books before querying PG-19 for the donors or
  considering any of these examples.
- The primary alternative is **(J,W,D)**. This changes the order only within
  equal numbers of literal joint observations. Check the more conservative
  (J,D,W) which changes only ties on both direct counts.
- P credits a partner that had c at +1 anywhere, ignoring l. R asks for l and c
  together after rotating the +1 positions of each partner by one row in its own
  retained observation order, including zeroes and punctuation. This preserves
  both single-column inventories and counts. A counts the number of **all
  other** possible origins with l and c together. This inventory is the union of
  the 4,344 spellings in the earlier Frame choices, targets and five replacement
  lists. Compare (J,P,D), (J,R,D) and (J,A,D). Also replace the partner lists
  with each of the five earlier frequency controls, using (J,W,D) with the
  replacements and reporting the mean.
- A further control favors endings with both high D and many origins admitting
  (l,c). Compare (J,D×A,D) to (J,D×W,D). Product counts equal the number of
  combinations of a direct occurrence and a witnessing origin. Also try
  (J,D,A,P) and the same rule with W breaking any remaining ties. These are
  additional checks against crediting a gain to the identities of the aligned
  origins when simpler counts account for it.

The primary endpoint is exact next-word recovery in five choices, averaged over
x on the highlighted panel. Compare (J,W,D) to (J,D) and to the controls on
identical prompts. Report gains and losses by x, the number of prompts where the
leading proposals can change, and the ceiling where the requested word is among
all candidates. Small gains from an uncommon tie can have little practical
effect. Many control lists are averages and fractional answers are expected. Do
not add results from overlapping comparisons.

Finally divide the retained books into two sets by book order. Use literal
positions from one and donor evidence from the other. Reverse the roles as well.
Keep the original per-origin sample and locate the division by counts through
the last book of the first set. The fixed sample takes account of overall
exposure. This checks separation of actual rows within one prepared collection,
which can still include related works and editions.
