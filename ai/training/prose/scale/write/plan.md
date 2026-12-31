# What changes in a continuation when we give the writer more examples?

In [Alignment by Mass](../../../../symbols.md#alignment-by-mass) the paper asks
how much English we would need to see varied placements of a spelling. One newly
acquired occurrence can extend the alignment to a longer Collection. It can also
change what follows the current Collection in a vote among all such sites. These
effects might reinforce each other, cancel, or even replace a correct answer
with a wrong one. We will count them separately. An agreement about a possible
Meaning of two occupants needs evidence beyond both fitting the open position.

This is a predeclared comparison of existing [live writers](../../live/). Their
rules were informed by earlier work on the same Wikipedia partition. The small
pilot only checks computation. Use the same definitions for both ladders on
development and test. Publish the writer decisions before opening the reference
endings. Keep the two samples separate. These are new draws of training and
openings from previously studied collections.

## Ask the same questions

Use the [common article draws and opening ledgers](../). Every article with any
prose supplies one primary opening selected from all its positions. This
includes the last position before End. Preserve earlier paragraphs from the
article and the prefix in its current paragraph. Never pass a future length,
page identity or the chosen position's absolute address to a writer. The
supplementary dense sample adds up to eleven openings in some articles. Report
those extra cuts separately. An independently selected eighth of the primary
openings also goes on to a longer trial.

For every size the direct question has at most six positions of response. Report
the first position on **all** requests including immediate End, the whole six
**among requests with at least six real positions left**, and the entire
response through any earlier End on all requests. Show stopping, failure to
answer, and the separate subset ending early. An abstention is a miss. A short
requested ending can only be exact with the End in place. The writer does not
get the remaining length.

## Keep the rule fixed

Give the same decision procedure the observed sites from each training draw. The
primary writers are `text_col` on the next position and `text` on the six. A
column choice picks the first occupant, restricts the witnesses to those
agreeing, and continues within that ballot. Whole chooses the entire proposal in
one decision. Both can also produce shorter answers. Each uses the ordinary
[order of changes](../../combined/plan.md) for plain text, which omits the
separate first-Collection and partner tables. If Short One offers immediate End
it is protected. Otherwise consider each change from One in order, by the first
or whole answer as appropriate. Keep Short One if no intervention applies. A
change can recover a familiar occupant from elsewhere in the supplied article or
transfer a Collection from the prefix into a new observed alignment.

Measure these comparisons both by whole ballot and by column.

- [One and Short One](../../literal/) each use the longest attested ending.
  Short One uses evidence from shorter matches to resolve ties. These are the
  direct controls for exact reuse without the other interventions.
- [Confirmed](../../returns/support/plan.md) uses corroborated returns with One
  as fallback. [History](../../history/plan.md) tests direct earlier article and
  prefix placements with One as fallback. Compare each to One.
- `alone` omits prior paragraphs from Text. It retains the visible paragraph,
  including any positions the writer itself just produced.
- `no_history` skips the direct article, J-rest and J-both changes, retaining
  confirmed returns and joint training witnesses. This also removes the use of
  the current prefix as an additional article for those three changes.
  `no_confirmed` skips the first intervention alone. In both comparisons
  preserve all other choices and priorities.

For the longer trial, commit up to six at a time from Text, Short One,
Confirmed, History and Text with no preceding paragraphs. Also take Text by
column and Short One by column, committing one at a time. Cross Text choices and
strides to distinguish voting by column from reopening after each word. Follow
every path up to 36 positions, End or abstention. Each new decision receives the
entire actual output so far. Count exact lengths of at least 6, 12, 24 and 36
real positions against opportunities at least that long, the corresponding
answers through shorter Ends, mean words emitted and exact agreement to the
limit or earlier End. Report a repeated six anywhere in the continuation and a
terminal period appearing at least three times and covering at least six
positions. Use the same [checks](../../free/metrics.py) on the author's text.
Correct repetition is possible. We do not interrupt a draft to suppress cycles.

## Separate gaining votes from moving the origin

Each larger training draw contains all the smaller articles in their original
order. The longest suffix width W supporting One cannot shrink. At the same
width the supporting site count and article count cannot shrink either. Equal
counts at that width imply identical witnesses in order and identical One and
One column replies. Check these invariants and separate five cases.

1. The final spelling is still absent.
2. The final spelling becomes available for the first time.
3. There is a longer attested ending than before.
4. At the same positive width the number of training sites grows.
5. Width and count are unchanged at a positive width.

A sixth observation is that some _other_ prefix spelling missing from a smaller
corpus becomes known. Check how many openings are missing at least one spelling
at each size. Expose a spelling with no training sites only through equality and
its alphabetic flag. On a deterministic spread of openings replace such
spellings by fresh identifiers and verify unchanged answers.

For each adjacent pair of draws, let A be the smaller One decision and C the
larger. Also issue B from the larger training collection with the opening
truncated to its final W positions, where W is the smaller width. The other
choices in this comparison never use positions before the selected ending. Thus
B includes all the earlier witnesses plus any new votes at that same width. Use
abstention for B at width zero. Report changes A→B and B→C, on both One ballots.
On a new last spelling, the second change is access to the first usable site.
When W was positive and grows, this is the effect of requiring the larger
Collection. A gain followed by a loss has no net effect. Keep gross changes at
both steps as well as the matched A→C results. This decomposition is specific to
literal One. Text can change at unchanged One sites because of other evidence.

## Compare outcomes within articles

For every adjacent increase and each whole ladder, count paired improvements and
losses, including ties, with the original denominator. Show how often an earlier
success disappears, a lost success returns or only the last addition succeeds.
Separate the two disjoint training halves. Their common endpoint is one
experiment and the repeated observations on the same articles are paired. The
primary comparisons use all selected articles. Inspect first and later
paragraphs, short and long prefixes, and rows without a complete paragraph or
32-position match anywhere in **full** training. Use this same clearance
criterion at every size. Report paired contrasts against the omission controls,
including any cases where the larger sample increases a cost of using them.

Show how many articles favor each side and the largest individual contribution.
As a descriptive scale for article-to-article variation, use the paired standard
error in percentage points. With n eligible cuts and A contributing articles,
let p be gains minus losses divided by n, let d_i be article i's net gain and
n_i its eligible count. Use

$$
100 \frac{\sqrt{A \sum_i (d_i-p n_i)^2/(A-1)}}{n}.
$$

Leave it undefined for fewer than two articles. Equal article weighting holds on
the primary sample. On the dense supplement it is the variability of an
opening-weighted difference with all openings in one article kept together. This
calculation treats articles as independent. Shared subjects, contributors and
wording can make the variation look deceptively small. The error is descriptive,
with no correction for many secondary comparisons. It cannot tell us how many
additional articles would suffice, even if both observed ladders continue to
improve.
