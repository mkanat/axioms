# From letters to documents

[Research goals and evaluation criteria](goals.md) ·
[Experiment tracker](README.md) ·
[All-to-all matrix studies](allpairs/README.md) ·
[English sources](corpus/README.md) ·
[Complete your own prompt](prose/live/README.md) · [Study status](checkpoint.md)

What can we write if we begin with English letters, the order of words and the
rows in which we found them? We tried the alignments in
[Similarity from Symbols](../symbols.md) on English text ranging from short
exchanges to complete books and articles. Two of the training sources alone
contain **2.38 billion tokens in 28,600 books** and **3.56 billion tokens in
6,249,159 Wikipedia articles**. Tokens include punctuation.

**The clearest success was learning where a symbol can go.** We could discover a
change of word order, predict new uses of a word and sometimes construct a
coherent sentence with a new combination of words. The hardest part was choosing
what to say when many things could go there. Even opposite Meanings can occupy
the same positions.

| If you want to see…                  | Start with…                                                                                                                                                  |
| ------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| What is learned without a dictionary | [A movement that revealed a spelling](movement/README.md), [discovering names](boundaries/README.md)                                                         |
| Whether recursion helps              | [A complete inference from Brown](reciprocity/README.md), [testing both directions](bridges/README.md), [changing a later word twice](utterances/README.md)  |
| Sentence construction                | [Ordering words](ordering/README.md), [writing around requested words](construction/README.md), [carrying facts between rows](parallel/composition.md)       |
| Open continuation                    | [Next words](completion/README.md), [new endings](completion/exchange.md), [two more sentences](beyond/README.md)                                            |
| Factual answers with sources         | [A description](definitions/README.md), [a named subject](subjects/README.md), [examples in a prompt](relations/README.md), [two articles](chains/README.md) |

For the mathematical properties of the representations, start with
[what can go in a cell](allpairs/equivalence/README.md),
[how separate columns and shared occurrences affect all three questions](allpairs/distinctions/README.md),
[what a whole article adds](allpairs/distinctions/scope/README.md),
[which English collections can be recovered from joint counts](allpairs/recover/README.md),
[opening a Collection to arbitrary depth](allpairs/recursive/README.md),
[testing every origin](allpairs/saturation/README.md) and
[keeping the question](allpairs/questions/README.md).
[The complete comparison](allpairs/README.md) links the underlying proofs, data
and checks.

For the largest reserved comparisons, start with
[which edits preserve a claim](revisions/meaning/test.md),
[when to move a Collection](revisions/movement/README.md),
[writing at every position](prose/combined/README.md) and
[continuing from the writer's own words](prose/free/README.md).

## Try it

From the repository root with Python 3.12 or later, the first three commands
need no download. The fourth prepares two small English corpora for the rest.

```sh
python3 -m ai.training.example.run
python3 -m ai.training.inspect.run --paper-only
python3 -m ai.training.parallel.run --prompt 'Box A holds wool.|Label A reads wool.|Box B holds silk.|Label B reads'
python3 -m ai.training.corpus.prepare
python3 -m ai.training.mobility.run --prompt 'The horse jumped over the ___ fence .'
python3 -m ai.training.construction.run --interval deep water
python3 -m ai.training.ordering.run brown --bag wrong he wondered he it had played if
```

Open the file printed by the second command to
[inspect the rows](inspect/README.md) offline. Select an origin, move it, edit a
row or remove a witness. After the small download, run the command without
`--paper-only` to add real English rows. The resulting page contains the
training text. Keep that version local.

- **Complete a position.** In the [paper's six rows](example/run.py), the
  positions relative to `jumped`, `the` and the period retain `cold` and
  `wooden` from the four options. Adding `fence` leaves `wooden`. Remove the row
  that showed it and no option survives all five origins.
- **Complete a prompt.** The boxes and labels supply their own
  [alignment](parallel/README.md). The second label inherits `silk.` from the
  change between boxes. The program has no rule about what labels say.
- **Make a whole sentence.** Given just `deep` and `water` in either order,
  [exchange the interval](construction/README.md) between two matching origins.
  One result is “he had to dive deep enough into the water.” No Brown or Books
  training row placed `water` four positions after `deep`. Another rule for the
  same input produced a broken sentence.

On the last line, both occurrences of `he` matter. The result is “he wondered if
he had played it wrong.” Neither `played it` nor `it wrong` occurred in Brown
training. The other positions helped place `it`.

For free continuations from a larger corpus, follow the
[WikiText or PG-19 setup](completion/README.md). Each proposed word can be
traced to an occurrence in the training file.

## What the paper lets us record

A **Mass** is a perceivable form. Keeping case, folding case or treating a group
of letters as a word changes which Masses we distinguish. A **Position** records
an occurrence. **Mobility** concerns the positions a symbol can occupy and the
changes it can undergo. A **Meaning** is a concept, and one spelling can express
several. A common position is evidence for a possible relationship between
Meanings. The nature of that relationship still needs checking.

For each pair of Masses in a row, the paper records

$$
M(A,B)=\{i-j \mid s_i=A,\ s_j=B\}.
$$

The sign identifies direction. Changing the origin changes the question. We also
keep the original rows, occurrence numbers and counts. A row can be a spelling,
a sentence, a paragraph, a whole book or a prompt. A Collection of words can
supply an origin or move as a unit. The paper gives the representation and
suggests alignments. Each report identifies the extra choices made to test them,
including which origins to keep, how to rank conflicting witnesses and when to
stop.

**Keep the witnesses.** On Brown, the very same horse example with case folded
and all alphabetic words eligible gives eight words from the two neighbors,
including `wooden`. Intersecting the positions from the entire prompt leaves
only **`a`**. The evidence includes `the A and B`, `jumped to 25 a day` and
`a fence`, in
[different rows](mobility/README.md#a-closer-look-at-mass-in-the-papers-example).
Every cell is correct. Their conjunction never occurred. There are even
[two corpora with identical pair counts](senses/README.md#why-keep-sentence-rows)
that force opposite answers from the original rows.

**More data widen the possibilities.** At full PG-19 scale, the two adjacent
columns admitted 534 of 570 original words, with a median of **6,087**
candidates among nonempty intersections. Uniform choice would recover about one
original in total. Only three answers were unique, all wrong.
[Ten early-scale checks and the external Brown test](mobility/README.md)

A single row can also mislead. Repeat the fence question on
[full Wikipedia articles](corpus/articles/positions.md). Require each
contributing paragraph to contain `jumped`. With the extra observation about
`fence`, only `wooden` of the four choices survives the four requirements. The
sole paragraph showing `wooden fence` describes **climbing** it. `jumped` occurs
96 positions later. Ending the row at a period removes that evidence. With the
entire opening `the horse jumped over the`, only one occurrence exists. A screen
credit supplies `moon`.

## Can the three components teach one another?

### First find a Mass

Supply the letters and remove word spaces even from training. In 403 million
English letters from WikiText, grouping letters by the positions where they
recur found enough boundaries to score **79.23% whole-word F1** on the test
paragraphs. F1 combines the fraction of answers correct and the fraction of true
words recovered. This included 449 of 1,070 occurrences of words never seen as
uninterrupted strings in the projected training letters. Giving each of 508
distinct spellings equal weight yields 34.84% recovery. Just one of 1,760 long
paragraphs came back perfectly.
[From unbroken letters to predicting the next word](wordspaces/README.md)

Work back the other way. Exchanges between longer and shorter forms can suggest
a cut inside a proposed word. On short utterances this raised whole-word F1 from
77.34% to 78.34%. Even a simple check of whether the fragments stood next to one
another reached 78.20%. Taking the new cuts to Wikipedia hurt. A
[further check on the edges](unspaced_rewrite/edges.md) asked whether the right
piece is often just the end of some longer Mass. On 59 PG-19 books this improved
F1 from 78.47% to 79.96%. On WikiText a similar run starting with just under 400
million letters went from 79.28% to 80.09%.
[Rewriting from unspaced letters and finding more cuts](unspaced_rewrite/README.md)

Finding the ends of a Collection can be easier than finding the divisions within
it. Searching for learned markers in unspaced Wikipedia introductions recovered
**30,951 of 71,432** title spellings. Only 11,879 included the right spaces.
Markers learned from fixed three-letter chunks found 30,068 spellings. Using the
same inferred spaces inside those spans gave 12,210 exact titles. In an
[exploratory check](unspaced_titles/omit.md), dropping one of four markers
chosen by a development comparison gave 33,404 spellings. The gain over the
original came almost entirely from leads containing `may refer to`.
[Names without spaces](unspaced_titles/README.md)

### Mobility can expose a pattern in Mass

Find `X A B Y`, `X B A Y` and `X B Y` in separate observations. For example, a
storm `quickly weakened`, `weakened quickly` and `weakened` before the same next
word. Rank the moving words by how often their uses have this evidence. **19 of
the first 20 end in `ly`**. Spelling never entered the ranking. Four additional
text partitions gave 17–18 of 20. Using that spelling to propose new moves, both
blind readers accepted 25 of 40 changes as preserving Meaning, against 3 of 40
matched controls. We found an ordering clue in the original packets and
[repeated the readings](movement/recheck/README.md) in independently shuffled
orders. That gave 19 against three. With both words and the direction fixed
across different sentences, adding the two position checks got 59/210, exactly
the same as omitting both. Moving a two-word Collection succeeded in 2 of 20
cases on the first reading and 3 of 20 on the shuffled reading. Two passed both.
[Movement and examples](movement/README.md)

### A new Mass can be made of positions within other Masses

In the [initials experiment](initials/README.md) the discovery step compared
different letter positions, orders and offsets. Of 9,284 matches between capital
letters and the first letters of an earlier Collection, 8,990 were between
parentheses. We learned which words often contribute no letter and which
patterns of positions recur. After
`The Institute of Chartered Accountants of Jamaica (` this wrote `ICAJ)`, a
spelling absent from every training article even when case was folded. The full
name was present twice.

Across all 406,365 marks in the test, the number of exact two-position
continuations rose from 76,665 to 77,899. This includes plenty of names, dates
and other prose. When our selected rule actually proposed initials absent from
training, just 67 of 860 matched the author. When both the short and the long
forms were absent, [40 of 526 attempts](initials/provenance/README.md) worked.
In the reverse direction,
[resolving ambiguous initials](initials/expand/README.md) recovered 494 of 724
full names against 417 for the most frequent name. Counting shared words alone
got 497. A [larger check](initials/expand/internal/README.md) also favored the
simpler comparison. Restricting a subsequent word to that same reading in
ordinary usage usually hurt.

### A proposed Meaning can suggest a new position

In Brown, `himself` and `themselves` both fill `concerned _ with` and
`committed _ to`. Align them. Now `not allow themselves` and
`not permit himself` reinforce the evidence from `to _ use` for linking `allow`
and `permit`. From `allow you to` the system can propose `permit you to`. Brown
training never showed `permit you`. The held-out text did.
[Trace the inference and its failures](reciprocity/README.md)

Freeze the links from Brown before looking at a different corpus. Of 9,362
comparable links from the second pass, **6,444** shared a further narrow
position in the first 100 million PG-19 tokens, against 5,937 expected from
matched alternatives. There is a simpler explanation. Count how many other
frames already agree at one endpoint, without inferring a relationship between
the different endpoints. Under matched quotas and exposure bands in the
evaluation, that gave an expected **6,478**. At full scale the two approaches
gave 8,474 and 8,459. On short English utterances they gave 2,620 and 2,622 out
of 8,515. The recursive route can teach us a new position, but these tests give
little reason to prefer it over the partial match.
[Scale and controls](reciprocity/scale.md)

Store proposed links separately from observations. One way of recounting the
positions entered a four-pass cycle. Fixing the initial origin sets and allowing
only mergers guaranteed termination. In a separate study of
[predicting new positions for a word](meaning/transfer.md), even `small` helped
predict placements of `large`. A confirmed placement does not establish that the
words are synonyms.

### Test the two directions on the same words

Take four words that have been observed in exactly the same position in
otherwise identical utterances. For example, `angry`, `ill`, `mad` and `sick`
all fit one row. In other utterances, look for positions with **only two**
observed occupants. Comparing those uses pairs `angry` with `mad` and `ill` with
`sick`.

- **From positions to Meaning.** Among 410 selected groups with no word
  repeated, the rule chose 820 pairs. Two readers found 204 interchangeable in
  the original use, against 30½ on average if we swapped the partners. They also
  judged 58 selected pairs to be opposites. Separate Tatoeba links corroborated
  175 of the selected pairs and 22 of the other 1,640. Most pairs have no
  independent link either way.
- **Back to positions.** Take a following word from an entirely different
  source, the first 1,218 books. Try it after the proposed partner where the
  combination has never occurred. **3,173 of 6,801** proposed positions occurred
  in at least two of the remaining 27,382 books, against 2,124 for swapped
  partners. Raw counts of two-occupant frames reached 3,179½. Giving every
  recipient the same number of opportunities also left an advantage over
  swapping. Without that restriction, simply using the most frequent recipient
  as often as possible did better.
- **Back to writing.** Try the exchange in the original book sentence. We could
  extract a passage for 400 of 410 groups. Two readers accepted 66 of those 400
  changes as preserving the assertion. Requiring two more exacting readers to
  agree left 21. In a [fresh sample](bridges/select/README.md), selecting the
  top fifth found 30 strict successes in 97 passages from 164 invitations.
  Screening for spelling similarity left 12 in 45, close to 10.4 expected on
  matching counts. Only [27 of those 45](bridges/select/forced.md) had a genuine
  choice with those counts held fixed. On these the comparison was six against
  4.40 expected. It helps to know whether the original words meant the same
  thing, but their new uses can differ.

The [full comparison](bridges/README.md) separates the benefit of a good pairing
from the contribution of an independent Meaning judgment. The samples above
deliberately favor strong pairs. Selecting groups before assessing the evidence
left only 65 of 857 with a unique pairing.
[Another pass](bridges/further/README.md) tested whether these partners can
teach us new partners. [Longer alignments](bridges/further/longer/README.md)
show how the choice of what to hold fixed can reverse the result.

### Ask which relationship between Meanings is wanted

- In PG-19, matching both immediate neighbors across different books preferred
  the intended word to a close associate **98/128** times. Sharing whole books
  gave **55/128**. Removing 3.63 million repeated paragraphs barely changed the
  result. [Book comparisons](scale_meaning/books.md)
- In the paper's example, `young` and `cat` have more similar positions than
  `young` and `kitten` under the pooled comparison. Yet `young` immediately
  precedes 64 of 7,823 uses of `kitten` compared with 90 of 68,622 uses of
  `cat`. Looking for this descriptive use picked the juvenile word in **30 of
  32** related comparisons. Treating `young` as a substitute picked it in none
  with the same pooled measure. Equalizing the evidence per use brought that up
  to eight of 32 with both neighbors. Singular and plural forms reuse the same
  16 kinds. [Substitution and description](scale_meaning/age.md)
- Two uses of the same spelling can admit different neighbors. Across 277
  ambiguous mentions, matching nearby words with two supplied descriptions in
  any order earned 72.96% against 67.26% with signed positions, weighting each
  of 17 spellings and both their readings equally. Restricting a completion to
  the inferred reading usually hurt.
  [Examples including mercury and Python](homographs/README.md)
- The system discovered `the X of Y` and `Y's X` as related orders. On 144
  held-out rewrites, readers agreed that 88 were natural and 64 preserved the
  assertion. `the town of Gatooma` becoming `Gatooma's town` illustrates the
  risk. [Reversing the order](reversal/README.md)

- Another way to check Meaning is to hold every literal match constant and ask
  which of two full utterances shares translation IDs in at least two languages
  with the prompt. Matching Collections by shared flanks gave **230 correct, 63
  wrong and four ties** in 297 choices with spelling controls. Training used
  English text alone. [An independent check on Meaning](linked/README.md)

### What can a second version of the same text teach us?

An editor changed _before_ to _after_ in one setting and _before_ to _in front
of_ in another. In both, the outside positions agreed. We found
[2,447,347 word or phrase exchanges](revisions/meaning/README.md) on training
pages of English Wikipedia. We could ask four different questions on reserved
articles.

- **Same reference?** Among pairs with known destinations, how often did a
  recurring exchange favor another display of the same page? Averaging within
  each of 736 starting expressions first gave 71.90%, against 48.87% for
  agreement on ordinary nearby positions. Ties receive half credit.
- **Same claim?** Both blinded readers judged 32 of 128 preferred exchanges
  equivalent in a new passage. A rival with stronger agreement in ordinary
  positions got 21. The rival more often gave fluent English.
- **Actual edit?** With the old expression and the changed interval identified,
  consulting the surrounding positions on a single occasion recovered 10,236
  exact replacements in 24,598 trials. Choosing by page count gave 9,394.
- **New position?** When the originals lacked the required outer positions in
  our retained sample, the most frequent exchange partner resolved some ties
  correctly. Over 5,424 paired assignments this scored 52.17% against 52.14% for
  transferring from a partner found using ordinary positions alone.

The [comparisons and controls](revisions/meaning/test.md) suggest keeping track
of which relationship was observed. A shared destination is useful evidence for
a reference. It is a weak reason by itself to rewrite the surrounding claim.

[The movement study](revisions/movement/README.md) asked the writer to decide on
an edit **without** being told that anything had changed. Movement brought `a`
and `an` into comparison. The new neighbor was useful for realizing a proposed
order. But the new order itself was often wrong. A boundary test made the
distinction sharper. Taking a longer expression improved exact ends of linked
text from 259 to 410 of 526 in one sample and reduced correct moves from 76 to
43 of 978 in another. Different uses of a Collection can call for different
extents.

## From single words to documents

The unit can change at every step. Letters arranged into words gave
`to sit on his hands` from `ot ist no his adhns`. The surrounding words settled
`sit` versus `its`. Neither of the two training sources contained the whole
solution. [Reconstruct a line](letters/README.md)

In a Brown test of two-word gaps, being given the length let us recover 3.29% of
the original fills. Being given both words and asked to put them in order was
much easier. Even when both orders were absent from training the two outer
positions gave 77.66% credit. These are different samples.
[Lengths and orders](collections/README.md)

One reading of `was _ by` led to a way of moving two participants while keeping
track of who did what. In two independent blind readings, 62 of 72 changes
preserved the statement on short utterances and 39 of 96 on longer Wikipedia
prose. For the same direction with evidence at both positions, the corresponding
numbers were 45/48 and 18/48. Just reversing the names could predict _more_
actual endings in a separate test. The same opponents can defeat one another in
different matches. [Participants and positions](participants/README.md)

Changing a final period to a question mark revealed other movements.
[Generating the question and putting the word back](questions/README.md)
produced exactly the two reference writers' wording on 183 of 228 agreed
questions and 112 of 126 agreed statements. Each direction started with 240
requests. The writers could disagree or decline to rewrite.

A [search without supplying the task](discover_movements/README.md) rediscovered
questions. On fresh prose,
[preferring changes](discover_movements/any/README.md) that kept the exchanged
words fixed raised acceptances from 65 to 75 in 128 proposals. All ten gains
swapped the first two words and changed a period into a question mark.
Acceptances for preserving Meaning alone went from 22 to 21.

In a separate study,
[temporarily setting aside an intervening word](questions/insertions.md) before
changing the order and then restoring it raised exact returns from 385 to 442
among 476 agreed answers. The 480 question inputs included all 423 with a
candidate under the broad rule and 57 others.

What did that restored word do? Among 365
[question rewrites](questions/omission.md) where temporary removal changed the
output, both readers accepted the form 354 times with the word put back and 354
times without it. They also accepted the proposition 339 times with the word
restored and only 55 without it. Removing `never` was especially instructive. A
[test of whether to leave words out](questions/slots.md) wrote 989 of 1,045
complete answers. Testing only one of the two positions got 990. The gain over
always keeping the word depended heavily on `ever`.

A related [construction test](construction/pairs/README.md) supplied two words
never observed together. When we
[excluded every repeated outer frame](construction/pairs/reuse.md) after reading
the results, the comparison that asked both for a coherent sentence and for a
certain relationship dropped to four against four accepted proposals on 45 clear
references. Many apparent successes depended on placing new words into a few
familiar arrangements.

At the other end of the scale, remove one paragraph from an article, close the
gap and try to put the paragraph back. Checking which relationships between
paragraphs would be lost by inserting it raised placement from 10.27% to 16.69%
on 1,955 trials. Uniform choice would give 2.97%.
[Placing a paragraph](hierarchy/README.md)

## How far can we get with a prefix alone?

**The supply of alternatives matters.** Assign `uninteresting` and `flitting` to
`strictly` and `sparrows`. All four possible adjacencies were absent from the
first 100 million PG-19 training tokens. Aligning on 512 common Masses and
comparing the Mobility of the followers gave the original order. On 21,755 such
assignments this earned **80.98%**. Of those, 2,253 still had no direct evidence
at 2.38 billion tokens. The same choices earned 76.54%. A separate test held the
ranking fixed. Against one frequency-matched alternative the original next word
got **71.86%** expected credit. With 100 total choices from the same frequency
range this fell to [5.66%](seeded/choices.md). Searching the eligible vocabulary
for a new follower recovered **3 of 2,917** first.
[Supplied choices and open search](seeded/README.md)

**Is a new answer even possible?** When a short writer required observed triples
at the same distances from End, a
[check of all possible answers](continuation/letters.md) on Brown and Books
found only one of 8,746 answered cases where it could have exactly written the
missing text with a new sequence of alphabetic tokens. The actual writer did not
choose it.

**More observations helped the next step.** On the same 590 prefixes from 59
screened books, counting supporting rows recovered 82 next tokens with a million
training tokens and 145 with 2.38 billion. The latter recovered just 6 of 567
three-token continuations. Some longer successes in the unscreened test came
from entire books reprinted inside other books.
[Free completion and reuse checks](completion/README.md)

**Use earlier words selectively.** On 48,351 other prefixes absent from
training, scoring agreements among twelve positions recovered 12,325 next
tokens. Scoring the last three recovered 12,746. Keep the local choice when even
one sampled occurrence after a longer Collection permits it. Otherwise let a
replacement witnessed in two documents displace it. This fixed 426 and spoiled
268, giving **12,904**. Removing matching training passages reduced the gain
from 158 to 123 in these books and from 17 to zero on WikiText.
[When to change the origin](long_origins/README.md)

[Counting every available witness](long_origins/exhaustive/README.md) in the
same books yielded 12,976 against 12,796. Keeping a possible local answer beat
always taking the longer alignment by 141 on openings, but trailed it by five at
interior positions and by one on WikiText.

**Look across a previously unseen pair.** On 46,181 prefixes in 59 books ending
in two words never seen together in either source, allowing one missing position
and looking back farther recovered 9,271 next tokens against 8,830 from the last
word. Using a proposed Meaning partner raised this to 9,285, a net gain of zero
on alphabetic targets. Pooling the three available partners got 9,296. Only two
of 42,625 six-position answers matched exactly.
[Trace the sources for each word](bridges/prefix/README.md).

[An earlier word can signal the end of an interval](interval_end/README.md).
After `shrugged his Imperial` this recovered `shoulders` despite no earlier
`Imperial shoulders` in the 100 million training tokens. There were 4,809 net
gains on 15.59 million openings with a known last word, then 4,237 on 13.13
million more. Remove just `nor`, `and` and `to` from the gains and losses for
**new** adjacencies, and those net changes are +3 and −1.

### What if the writer has to continue from its own choices?

On [34,462,828 reserved openings](prose/combined/README.md), a fresh true
opening each time gave 34.28% correct next decisions including End. Asking for a
whole Collection gave 6.57% exact sixes where six positions remained. The
[article-wide audit](prose/combined/checks/README.md) separates familiar phrases
from new ones. In only 7,196 cases did the writer match a six missing as a unit
from the available sources, out of 23,812,909 such targets. Even an examiner who
could see the target and ignore the voting requirements found only
[128,778 possible placements](prose/combined/checks/README.md#what-repeated-on-reserved-articles)
using the two single-exchange constructions. An improvement in selection cannot
fix most of the remaining failures.

Take six and ask again. At [twelve positions](prose/combined/chains/test.md)
this beat direct article alignment by 27,921. Among successes missing as a unit,
1,543 required a different decision from direct alignment on **both** turns. By
36 the overall advantage was 2,697. Excluding paragraphs with long training
matches turned that into a loss of 731. Those figures weight every opening, so
one long copied passage can account for many of them.

On a [separate draw of one opening per selected article](prose/free/README.md),
let the writer see its own words even when mistaken. Requiring a repeated six to
have occurred twice at the proposed distance, when an alternative was available,
reduced the number of drafts with repetitions from 83 to 38 of 8,990. Simply
declining every avoidable repetition gave 36. Every change came after the writer
diverged from the author. To decide if a change helped, we would have to read
the result. The [fresh prompts](prose/prompts/README.md) already show how strict
that test can be.

### One changed word can call for another

In [CK's earlier utterance](https://tatoeba.org/en/sentences/show/2764813), the
opening began `My wife` and the ending was `years younger than I am.` Try the
opening **Tom's wife is three**. The first pass carries the change of `My` to
`Tom's` forward. It changes `I` to `he`, leaving `he am.` Realign on `I` → `he`.
In 167 of 254 other observations `am` changed to `is`. The new ending
`years younger than he is.` recovers
[CK's held-out wording](https://tatoeba.org/en/sentences/show/7736984).

- [Change an opening](utterances/README.md). With just four words given, the
  writer recovered 7,048 whole endings out of 94,693 compared with 5,883 by
  copying its chosen source. Changing the origin again accounted for 14 gains
  and five losses. [All 19](utterances/concentration.md) came from three
  contributors. Removing later votes from the chosen source's linked group
  preserved those decisions.
  [Breaking source ties](utterances/position-checks.md) with signed counts
  raised whole endings to 7,913. Comparing possible endings gave 7,921. Turning
  to the nearest row when no source had qualified added 347, for 8,268. Matches
  on endings absent from training fell from 188 to 159.
- [Use a newly visible word](utterances/visible.md). Given
  `Mary still has the car`, the writer can use a row about Tom. Give it the next
  correct word, `her`. Now no row differs by just one visible word. Matching the
  learned joint change restores the earlier source. This recovered 212 of 244
  answers lost by extending the prompt. See
  [CK's row](https://tatoeba.org/en/sentences/show/6230951) and
  [CF's](https://tatoeba.org/en/sentences/show/6408604). All four linked
  examples use [Tatoeba's license](corpus/tatoeba.md).
- [Try the same rule on books](utterances/register.md). Even after matching
  counts, lengths and final marks, the short utterances provided many more
  aligned pairs. Growing the book evidence to 11.9 million distinct rows raised
  the number of available exact endings to 1,390 in 22,730 attempts. The writer
  chose just 152. Changing words in the chosen endings gained two and lost two.

### Can two new facts change different parts of an ending?

[The prompt itself](parallel/composition.md) can supply the evidence. Nina chose
a brass buckle and Oren a silver button. A buckle goes on green silk and a
button on blue linen. Nina's card reads `brass buckle on green silk`. After
`Oren's card reads`, the writer first changes the object and then uses that
change to find the fabric. It writes `silver button on blue linen.` When the
prompt adds an exception for Oren, the writer still says blue linen.

This procedure earned 25½ of 72 on the new comparisons. A simpler way of
matching rows got 26½. Just one of 36 pairs including exceptions had both
answers uniquely right. In a search on ordinary text, only one of 264 openings
needing words from several earlier records for the unseen ending was solved. The
successful invitation to play croquet required three records. See also
[how corrections affect the response](parallel/revision/README.md).

### Can the ending be new and still fit?

**An ending can retain a clue and still make no sense.** We changed just one
word at least four places back in each of 50 pairs. When we favored early
origins, readers matched 33 pairs of new endings to the right prompts, reversed
five, left six unresolved and received identical endings for six. With unrelated
origins they matched 11 and reversed 13. A different pair of readers found
**both sentences coherent in only one of the 33 correct matches**.
[Independent readings and examples](completion/exchange.md)

One selected success used a different rule. After “Mira followed the muddy
footprints until they disappeared beneath” it added “the water with a thin layer
of mud.” Changing `muddy footprints` to `little bubbles` gave “the water with a
line of hissing foam.” Each ending joins two observed Collections.

Keeping both ends of a passage and replacing the middle with words from another
book passed local checks. Every sequence of four words in the ending occurred.
That gave us “go to the lock in which he was dressed.” No pair of openings got
two coherent and distinguishable endings in 40 tries with the main rule.
[How the joins failed](interiors/README.md). The main rule for
[adding words without removing any](insertion/README.md) also failed on 48 fresh
pairs. The earlier method of joining two passages solved one of those pairs even
on a stricter reading.

We also generated **two whole sentences** after a completed opening. In one test
readers could match the second sentences back to the two openings on all 19
eligible pairs out of 40. Only **one of 80** openings passed both that test and
a separate reading for coherence of the entire passage. A stricter reading
rejected that one too.
[What persisted into the second sentence](beyond/README.md) and
[what connects two new sentences](beyond/carry.md) use different tests. Aligning
on positions in the first new sentence allowed two readers to connect the two
additions for 30 of 135 openings against 18 without those positions. Neither
reading checked the original opening in that comparison. Under the
[Front rule](beyond/order.md), seven of 128 passages passed a stricter review.
Only three also let readers identify the opening from the final sentence alone.
All three were about thunder or cannon.

## When the prefix asks for a fact

- **A description.** Without answer choices, try the title of a Wikipedia
  article whose opening fits the prompt. This recovered 18 of 100 references on
  the 2026 source. One correct spelling came from the wrong sense. For
  `A baby sheep is called a`, the source was **Lamb (island)**.
  [Inspect the actual evidence](definitions/README.md)
- **A named subject.** Start from the article on Yosemite National Park. Find a
  name there that can follow `in the US state of` elsewhere. This recovers
  California and makes Utah the answer for Zion. On a separate 100 prompts it
  recovered 17 names against 3 from the description rule. A shared boundary with
  Washington led to an incorrect capital for Oregon.
  [Trace both witnesses](subjects/README.md)
- **One recurring question.** For `The capital of X is`, the 2026 training
  abstracts give just 6.12 correct out of 100. Put End at sentence punctuation
  and repeat. The system now discovers `Y , the capital of X` and recovers
  **93**, including 87 from the changed order. The same procedure gets 28 of 50
  US states. Choosing the unit can change which order is most often witnessed.
  [Boundaries and controls](facts/encyclopedia.md)
- **Changing the request.** Two ways of asking for a name led to the right
  answer on both phrasings for just nine of 160 subjects. A
  [second study](phrasing/README.md) used two requests per subject, each worded
  two ways. Looking at the other uses of the candidate names got 71 of 240
  requests right in both wordings, but just two of 120 subjects right on all
  four questions. [Changing the origin again](phrasing/descriptions/README.md)
  linked `was shot by` with `cinematographer` and recovered seven extra names on
  25 fresh films. Across all 400 requests the net gain was four.
- **Examples of the desired relationship.** With exact training article headings
  and eight demonstrations per relation, the system gave both requested answers
  uniquely for 96 of 120 titles. Keeping the nearby words and example forms but
  ignoring order gave 93. [Change the request](relations/README.md)
- **An answer that becomes the next origin.** A work's article can offer
  `Cooper`, `James` and `James Fenimore Cooper`. Only the whole name led to an
  introduction with dates in the required positions. Following the strongest
  first answer earned 42.2 of 120 complete work–creator–year chains. Checking
  for a usable second article gave 76, every available chain, and also gave 21
  wrong answers when evidence was missing. A check for a compatible date form
  also reached 76 with one fewer error.
  [Going through two articles](chains/README.md)

These tasks provide different amounts of structure. Their scores do not measure
a single general ability to answer questions.

## When a second origin is useful

- **Another part of a word.** A string with no spaces can admit several cuts.
  [Move the second piece](movement_letters/rotations/README.md) across the first
  to test a boundary. The [next word](movement_letters/compete/README.md) can
  also change which pieces move when a statement becomes a question.
- **Another occurrence.**
  [Max Born was born in the city of](paragraph_facts/README.md) led to `Physics`
  from the introduction and `April` from looking for a nearby occurrence in the
  full article. The surname was acting as an origin. In a different paragraph,
  `Breslau` appeared both six positions after `born` and two after `1882`.
  Preserving the agreement of those two observations recovered the intended
  name. [Continuing past a name](mentions/README.md) poses a separate question
  about how much of the earlier context to keep.
- **Another use of a spelling.** Among
  [941 four-way examples](lexicon/examples/README.md) with two possible
  assignments, alternatives at other positions favored the right reading in 530.
  For spellings absent from the training books, they got 172 of 309. Literal
  comparisons won overall. Check a particular use before deciding a pair of
  words are interchangeable. The
  [external word evidence](lexicon/observations/README.md) can even link a pair
  as both synonyms and opposites. A
  [second pair of spellings](rephrase/variants/README.md) sometimes
  distinguishes two proposed rewrites.
- **Another paragraph.** Given a preceding short paragraph and an article's
  opening, the writer recovered
  [24,477 of 124,207 short paragraphs](heading/README.md) including headings.
  The two pieces alone got 15,596 and 16,567. On a separate
  [26,900 openings with an opportunity to transfer](parallel/articles/README.md),
  a literal copy gave 2,860 endings. Carrying a visible change forward gave
  4,205. Considering other earlier paragraphs with training checks gave 5,877. A
  [follow-up suggested by an error](parallel/articles/history/synthesis/retrospective.md)
  is exploratory.
- **A supplied question.** On
  [internal development questions](inquiries/results.md) the position writer
  recovered 1,570 of 8,950 supported answers exactly. Choosing between two
  answers by how much of the question could be written back changed that to
  1,469 in the reciprocal comparison, with 230 gains and 331 losses. The
  original writer supplied an answer even on all 4,668 unsupported examples. A
  separate check made it decline 1,654 of those but reduced exact supported
  answers to 1,086. A writer can be quite good at finding a plausible position
  even when the answer is missing.

## Experiment index

Each report gives its own question, inputs, method, controls, results and
commands. Follow the links for the full denominators and the failures.

| What is given?                         | What is tested?                                                                                                                                                                                                |
| -------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Letters within each word               | [Rebuild spellings, then use their positions to reconstruct a line](letters/README.md)                                                                                                                         |
| Related spellings                      | [Transfer changes of Mass to new word endings and positions](mass/README.md)                                                                                                                                   |
| Uppercase and lowercase uses           | [Infer case, then test which Meanings and continuations change](case_senses/README.md)                                                                                                                         |
| One unknown position                   | [Intersect signed columns, change the origins and increase the corpus](mobility/README.md)                                                                                                                     |
| Two missing words                      | [Let the two choices constrain each other](joint/README.md)                                                                                                                                                    |
| Endpoints of an interval               | [Infer its length, contents and order recursively](collections/README.md)                                                                                                                                      |
| An unordered bag of words              | [Recover a sentence with punctuation hidden](ordering/README.md)                                                                                                                                               |
| One or two requested words             | [Construct a whole new sentence](construction/README.md)                                                                                                                                                       |
| A possible exchange of words           | [Move words](movement/README.md), [change order](reversal/README.md) or [test contrasting meanings](opposition/README.md)                                                                                      |
| A word in context                      | [Change its spelling or replace it with a Collection](substitution/README.md) and [test changes of length](substitution/expansion.md)                                                                          |
| A spelling with multiple uses          | [Compare the alternatives permitted by each occurrence](senses/README.md)                                                                                                                                      |
| Several possible Similarity judgments  | [Compare observed positions](meaning/README.md), [transfer across articles](scale_meaning/README.md) and [equalize evidence](scale_meaning/equal.md)                                                           |
| Plausible words for two clues          | [Remove direct evidence and try shared origins](logical/README.md)                                                                                                                                             |
| Tentative groupings                    | [Recount positions and check convergence](recursion/README.md)                                                                                                                                                 |
| Previously aligned words               | [Realign recursively](reciprocity/README.md), [check new positions](meaning/transfer.md) or [supply initial Meaning links](seeded/README.md)                                                                   |
| A paragraph or document                | [Compare topics with local roles](documents/README.md), [place an entire paragraph](hierarchy/README.md) or [use earlier passages](passages/README.md)                                                         |
| An unfinished row                      | [Predict End](continuation/README.md), [continue from a large corpus](completion/README.md) or [compose a new ending](completion/exchange.md)                                                                  |
| Earlier rows in the prompt             | [Carry across changes of words, intervals and spellings](parallel/README.md)                                                                                                                                   |
| A family of factual questions          | [Discover alternate orders and answer with one or more words](facts/README.md)                                                                                                                                 |
| A name, before any titles are supplied | [Learn the right edge of a Collection](boundaries/README.md)                                                                                                                                                   |
| Several names for the same spelling    | [Separate readings in new rows](homographs/README.md)                                                                                                                                                          |
| A longer prefix                        | [When earlier positions should overrule the local choice](long_origins/README.md)                                                                                                                              |
| One completed opening                  | [Construct two further sentences](beyond/README.md)                                                                                                                                                            |
| A description or a visible subject     | [Find the heading](definitions/README.md) or [use its introduction](subjects/README.md)                                                                                                                        |
| Several records in a prompt            | [Construct a continuation combining earlier facts](parallel/composition.md)                                                                                                                                    |
| Examples of an answer                  | [Infer the relationship](relations/README.md) and [use the answer as a new origin](chains/README.md)                                                                                                           |
| A row of letters without spaces        | [Find word boundaries](wordspaces/README.md), [apply them to whole collections](wordspaces/stream.md), [find names](unspaced_titles/README.md), [improve cuts by exchanging words](unspaced_rewrite/README.md) |
| Four possible occupants                | [Predict a new position and test whether the sense also transfers](bridges/README.md)                                                                                                                          |
| One whole utterance                    | [Recognize related Meanings](linked/README.md), [express the same idea another way](rephrase/README.md), [supply some exchanges](demonstrated/README.md)                                                       |
| A statement or question                | [Change the last mark and reorder the words](questions/README.md), [track who did what](participants/README.md)                                                                                                |
| Two words never seen together          | [Control the relationship in a new sentence](construction/pairs/README.md)                                                                                                                                     |
| Part of an utterance                   | [Continue through repeated changes of origin](utterances/README.md), [express a given idea after a changed opening](linked/continuation/README.md)                                                             |
| A fresh story opening                  | [Change the interior](interiors/README.md), [insert a Collection](insertion/README.md)                                                                                                                         |
| An unknown name                        | [First infer the available headings](inferred/README.md), [complete a name](name_endings/README.md), [write past its boundary](name_endings/continuing.md)                                                     |
| A known speaker                        | [Speech transcripts](speakers/README.md) and [open dialogue](dialogue/README.md)                                                                                                                               |
| Paired English texts                   | [English editions](editions/README.md), [article revisions](revisions/README.md), [simpler wording](simple/README.md) and [short descriptions](descriptions/README.md)                                         |
| Positions in an article                | [Whole paragraph openings](prose/README.md), [free writing](prose/free/README.md), [fresh prompts](prose/prompts/README.md) and [revising an earlier version](revisions/continuation/test.md)                  |
| Two ways to say the same thing         | [Control for wording](names/README.md), [change both wording and the requested fact](phrasing/README.md)                                                                                                       |

## Evidence and reproduction

The [data guide](corpus/README.md) covers download, checksums, space and
document splits. Training sources include Brown (919,318 tokens), selected Books
(992,834), [Tatoeba](corpus/tatoeba.md) (14,632,040), WikiText-103 (99,203,929),
PG-19 (2,379,580,332) and two snapshots of English Wikipedia introductions
(310,334,614 and 596,602,881). The earlier introductions are already part of the
3,559,279,376 tokens in [full articles](corpus/articles/README.md). A separate
[2026 paragraph extraction](corpus/links/README.md) includes 3,391,170,214
tokens and overlaps the later introductions. Counts include punctuation. We kept
sources separate unless a study explicitly combines them. The snapshots share
6,147,130 training page IDs. [The passage audit](corpus/overlap.md) explains why
the Books holdouts cannot serve as an independent PG-19 test. Large files stay
under Git-ignored `tmp/symbols/`. Tatoeba replaces its exports weekly. Exact
replay of that source uses the cached December 26 export.

**A control changed the experiment.** Our first procedure for pairing holes let
a test based on the ordering of the sampling keys alone guess the assignment
over 80% of the time in two studies. The position rules did not receive those
keys. Even so we replaced the pairing procedures, reran the comparisons and
recorded the earlier results, the corrected ones and checks over other draws.
See the [sampling audit](scale_meaning/sampling.md) and
[open completion comparison](seeded/README.md#checking-for-a-shortcut).

Training here means recording observed Masses, positions, counts and
relationships, then applying explicit rules to those observations. The
procedures use no fitted model, pretrained generator, parser or part-of-speech
tags. The seeded experiment identifies the relationships it receives as input.
The [demonstration study](demonstrated/README.md) also uses known links between
training utterances. External facts, supplied examples and judgments are
identified where used. Authoring prompts and judging examples are separate uses
of AI agents. A reader saw the text without the method name. Some early packets
could contain more than one answer to the same prompt. The readers share an
underlying model and can share errors. There was no human evaluation.

Distinguish a held-out occurrence, a designed comparison, and a judgment of
coherent writing. They measure different things. Exact recovery is strict about
the writer's choice and can reward copying. A different continuation can also be
good English. Many tables use fractional credit for ties. The writing
demonstrations select an actual output. Reused words and documents mean that
counts need not be independent trials. Exploratory changes after inspecting
results are identified in the reports.

The ordinary unit checks use small fixtures and run without downloading the
corpora. Individual reports also give commands for exhaustive checks, doctests,
audits and the larger experiments.

```sh
python3 -m unittest $(find ai/training -name 'test*.py' | sort)
```
