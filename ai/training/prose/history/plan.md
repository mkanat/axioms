# Earlier paragraphs as evidence for writing

This study uses [Similarity from Symbols](../../../symbols.md), especially
“Position vs Mobility”, “Alignment by Mass”, “Alignment of Collections”,
“Similarity by Column” and “Changing the Origin”. A completed paragraph
contributes observations. Several placements relative to a Mass or Collection
supply evidence of Mobility. Seeing one placement does not prove that it is
required, typical, grammatical or consistent with the intended Meaning. The
choices below turn the paper's questions into tests. The paper leaves open how
much context to align, how to count observations and when to write.

The first version of this plan follows a check on the small pipeline pilot and
precedes scoring the full development set. Use development to choose a primary
rule, retain negative controls, then freeze before touching test. Recompute the
pilot articles as ordinary development cases using all training paragraphs. The
two partitions share no articles. The experiment uses only unlabelled,
case-folded Masses, paragraph and article boundaries and position counts. No
page labels, dictionaries, parts of speech or fitted parameters enter writing.

## Every cut, including the one just before End

Follow the [common positions](../files.md). Read an article in order. At the
last visible position of each nonempty paragraph prefix, issue an independent
reply of six positions or stop at the first End. Only after all those requests
are finished does that paragraph become available as a whole. Earlier paragraphs
mean the actual prose, even if a writer missed part of it. Reset when a new
article starts. The amount of text left is unknown. These conditions model
continuing supplied text. They give no measure of indefinite unaided writing.

For each source, align at every occurrence of the last visible Mass. Retain the
widest exact Collection of adjacent equal Masses ending at that origin,
including ties. Do not align across a paragraph boundary. Compare both ballot
procedures of the [literal writer](../literal/). One votes for the whole reply.
The other votes for column +1, retains every occurrence realizing that Mass and
repeats through +6 or End. Break ties at the earliest contributing position.
Empty ballots abstain and count as misses.

- **T** uses all training positions. Compare a single occurrence as sufficient
  evidence with the alternative requiring at least three distinct articles.
- **E** uses all earlier paragraphs of the current article.
- **P** uses the visible part of the current paragraph. A witness must have six
  visible positions following it. A companion first-position test allows
  witnesses with just +1 visible. Even a fully visible prefix has no known End.
- **J** pools E and P before choosing the widest Collection and voting.
- **S** permutes alphabetic tokens in each completed earlier paragraph. Keep
  every other position, including End, fixed. This preserves all the individual
  Mass counts, paragraph lengths and many formulaic patterns.
- **U** uses a prefix of a separate training article with as many real tokens as
  E. For a length n, choose by a fixed reproducible index among training
  articles with at least the next power of two positions, retaining that source
  until the next size band. Cap at the longest training article if necessary and
  report any shortfall. Preserve paragraph boundaries. On the partial last
  paragraph, require six visible following positions. U has no deliberate
  topical match and may overlap T. This control matches supplied length, leaving
  the number of End positions and potential witnesses free to differ.

Use each local ballot alone and as a possible replacement for T. Try it at equal
or greater alignment width, and at strictly greater width. Then try four
variants, each retaining strictly greater widths. Require a pair for equal
width. Allow a pair or longer when only one position short as well. In that last
variant require either support from two paragraphs, or a strict majority of at
least two at +1. The majority check always concerns the most supported +1 Mass,
even when the whole ballot starts with another Mass. For the partial +1
companion, keep a fixed rule on both sides. Use a longer local alignment or an
equal one of at least two positions. This compares requiring six visible
positions with requiring only one. These are separate tests, with exact rules in
[choices.hpp](choices.hpp). Report conditional comparisons on shared support and
on equal positive width with equal counts of participating sites. The number of
applicable requests is itself an outcome.

## Can a proposed Collection become a fresh origin?

Test a second pass in **both directions**. The first ballot proposes six
positions. Keep the first j real Masses for j in 3, 4, 5. In the second source,
align on the final Collection of the proposed opening, allowing a change of
origin. Require the widest alignment in that source to have width w satisfying 2
≤ w < j. Rank by greatest w, then latest j. Use the second source's following
positions to finish the six or stop at End. An unchanged ballot stays unchanged.
Compare to the original proposal on exactly the same requests.

- **T then E** tests whether the first writer can activate earlier paragraphs
  even without using the last Mass of the supplied prompt as the origin. Compare
  P, J, S and U as alternative second sources. The final partial paragraph only
  needs the remaining 6 − j positions visible.
- **E then T** tests the converse. The selected E witness has already been read.
  Look up the one-occurrence T ballot at its position j steps later. If w < j,
  that ballot depends only on the proposed opening. Every wider agreement would
  have matched the same last j Masses there. Thus the lookup is exact on the
  generated opening and also proves the entire j-Mass opening is absent from
  training. P and J supply analogous tests. A shifted-origin control can use the
  same witness one step earlier.

These replies combine observed Collections. A confirmation that the entire
answer was new to **all** supplied sources requires a separate check.

## Scoring after writing

Every pair shares a denominator. Count +1 with and without immediate End, two,
three and six uninterrupted real positions when they exist, all six or through
earlier End, and the short remainders requiring End. Include punctuation and
numerals. Also check six alphabetic positions. Report active requests, changes,
paired gains and losses, articles gaining and losing, and the mean
within-article percentage-point change with articles equally weighted. Its
standard error is the sample standard deviation of article changes divided by
the square root of the number of represented articles. Nearby requests overlap.
A few repeatedly quoted or formulaic articles can account for many hits. Inspect
the sum of the ten largest positive article changes in hit counts.

Use the [shared exposure scan](../overlap/plan.md) for exact sixes absent from
training, and for paragraphs clear of whole or 32-position matches. Check
earlier paragraphs separately. A target six is present in E exactly when its
last position's E width is at least six. It is present wholly inside the
original visible P exactly when that later position's P width is at least six,
since the six-position voter must already end at or before the original cut.
Check these identities directly. Count sixes absent from T, E and P
simultaneously. A direct reply from T, E, P or J cannot recover one of them.
Never use these facts to choose a reply.

Exact reference agreement can reward literal echoes. It cannot establish whether
other completions would have made sense. No use of an earlier paragraph,
including a new combination of observed pieces, is by itself evidence that a
concept has been recovered.

## A position inside generated text

After inspecting the small pilot, before the full training ballots were
available, we added one more test. Switching the entire end in a second pass can
discard several good positions along with a bad one. The final example of
[the paper](../../../symbols.md) suggests constraining an individual position
from both sides.

Take the one-occurrence T column reply. Consider any of its first five
alphabetic Mass positions with a real successor. Ask whether this proposed Mass
is absent from source E. If so, does E show an alphabetic alternative
immediately after the same left Mass and immediately before the same right Mass?
Both neighbors are real. The left context includes supplied text and any words
already proposed. The right context consists **only of proposals**. In
particular, a slot at +1 sees no actual answer to its right.

Find the longest uninterrupted matching context on either side, lengths L and R.
Prefer greater L + R, then greater min(L, R), then greater L, then the earliest
proposed slot. Count every tied occurrence, elect the most frequent Mass at that
position, and break ties by earliest occurrence. Replace that one Mass. Compare
at the **same selected slot** to using only the left context or only the
proposed right context, keeping the eligible alphabetic positions between two
real neighbors. The one-sided alternatives still benefit from where the original
procedure chose to look.

Try the same procedure in P, J, S and U and check matched cases. In a stricter
subset require at least two matching Masses on each side. Also ask how often
this construction recovers an absent six, whether the agreement reaches back
into the supplied opening, and whether the chosen Mass recurs at least twice in
this source or gets at least two votes at the strongest alignment. A gain could
reflect a recurring name or template. A shared role is a hypothesis about local
Mobility and does not make the alternatives equivalent in Meaning.

For this slot check, also compare the Mass at the selected position alone when
the reference has a real Mass there. As a frequency check, isolate replacements
where the proposed Mass appears fewer than 4,096 times in all training
positions, the upper limit for uncommon spellings in the parallel
[partners experiment](../partners/common.hpp). This is a diagnostic subgroup.

## Can earlier prose choose among training alternatives?

Added after the local and overlap scans on development, before the full training
ballots were available. This is a separate test of article context when the
original training alignment offers more than one witness. Use exactly the
recorded alternatives for the one-occurrence ballot at width at least three and
2–256 matching training positions. This restriction makes every candidate set
complete while keeping replays feasible. Preserve the first ballot at every
other request.

1. Keep the training rows beginning their proposed answer with the widest
   Collection already present in E. Require two or more consecutive real
   positions including at least one alphabetic Mass. Compare P, J, S and U. Also
   compare requiring those individual Masses to have occurred in E, ignoring
   their order, and requiring just the first alphabetic Mass at +1.
2. Separately, keep training rows containing any alphabetic Mass in E and
   observed fewer than 4,096 times in training. The match may occur anywhere in
   +1 through +6. Compare P, J, U and retaining a row with any such uncommon
   Mass regardless of what the article contains. S necessarily gives the same
   answer as E here.
3. Revisit both E and J rules after first keeping only training rows whose +1
   Mass received the **maximum** number of +1 votes, retaining every tied
   winner. This checks whether an article link helps even when the original +1
   support cannot be improved or sacrificed.

In each case, keep all equally favored rows and vote again by column with the
original tie rule. No evidence or no reduction leaves the original answer in
place. Measure whether the originally selected witness survived, how much
support the new +1 Mass had in the original vote, and whether the new first Mass
itself occurs anywhere in E. In the uncommon-Mass test it can be absent even
when a later position agrees with E. In a stricter check, keep switches to +1
alphabetic Masses absent from both E and P. Apply the comparison rules at
exactly these openings too, whether or not they find evidence. An improvement
would support using a recurring Mass as a clue to a relevant use. A single
shared spelling can also be an unrelated name, a common inflection or an
editorial habit. Every continuation in this test remains a training observation.

## Independent evidence about a proposed slot

Before the full training ballots were available we added a check connecting the
preceding two tests. Keep the proposed replacement and its witnesses unchanged.
Look at the same set of 2–256 training rows, independently of which article
alternative was proposed. At the selected position, has a different alphabetic
Mass occurred in one of those rows? What if both immediate neighbors must stay
fixed? For +1 the shared opening already fixes the left neighbor. Finally
require agreement on **every other proposed position**, including any earlier
End. This strongest condition shows two observed placements in exactly the same
frame.

Check the original and revised words under each condition, and compare complete
replies. Separately count cases where the chosen article word occurs at least
twice in the local source. Even a witnessed change between two training Masses
cannot prove a third one will fit. The new sixes are especially informative
here, since an exact success there cannot come from selecting one of the
training rows.

## Selecting a direct writer on development

Before inspecting the full training ballots, fix two separate choices among the
direct replies. For +1, use the column comparison giving the most +1 hits.
Prefer the J rule giving the most +1 hits among those that also raise the number
of six-real and six-or-End hits. If none improves both, record that conflict and
retain the largest +1 gain. For a second, whole-reply comparison use the whole
ballot giving the most six-real hits and rank its J rules by that same number.
Break ties in favor of the first method in [the rule list](choices.hpp) and the
one-occurrence literal ballot. Compare to all four literal controls for
transparency. Publish both ledgers for other checks. All secondary proposals
remain separate observations even if they perform better on a subset.

Check the stricter [interior condition](../../passages/scale/README.md) after
writing. Require at least eight visible positions, eight remaining including the
next Mass, the last two visible and next Masses alphabetic, and no exact
training occurrence of the centered sixteen. Measure the latter with the
one-occurrence width eight requests later. Distinguish new spellings absent from
training according to whether they were present in the supplied article. For
each written six, including incorrect replies, record membership in T, E and P.
A direct article reply is witnessed at an earlier position. Its own
one-occurrence width at the sixth emitted position checks whether that answer
also occurred in training.

Finally, before scoring the full training ballots, add a direct check on how the
generated text behaves. Count an immediate End at every opening. Compare its
frequency and correctness with the number of actual paragraph ends. For widths
one, two, three and six require at least that many real positions on both sides
of the cut. Count how often the author repeats the immediately preceding
Collection, how often the writer does so and how many repeats agree. Repeat the
check with a wholly alphabetic left Collection. These counts distinguish reuse
anywhere in the document from restarting exactly the words just written. They do
not test later cycles beyond this six-position reply.

## Can two constructions corroborate one another?

This last check was specified while the full training ballots were still being
counted. It follows from the eligibility condition on a change of origin.
Suppose T then E keeps j positions, and E then T keeps h. If both are active,
the two replies **must differ within the first min(j, h) positions**. If j ≤ h,
agreement would put all j initial T Masses in the eligible E witness. The widest
E match would be j, contradicting w < j. The same reasoning with the sources
exchanged handles h ≤ j. This also holds for P and J. A complete P ballot has
enough following positions for the new alignment. Check this identity on every
opportunity.

The two-sided replacement can still agree with either direction. Test a strict
rule that accepts a replacement only if the entire resulting reply, including
any End, also comes from an active change of origin using the same sources.
Otherwise keep the original one-occurrence T column reply. Record whether both
constructions use the very same article position for the replacement Mass. Two
descriptions of a single observation can satisfy both procedures. A different
occurrence also need not be independent, particularly in formulas repeated
inside an article.
