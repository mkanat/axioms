# Can a second article correct the first answer?

Start with `The Last of the Mohicans`. We want the author's birth year, then in
a separate trial the author's death year. The strongest completion of the first
step is `Cooper in 1826`. Requiring an article with that heading changes it to
`Cooper`. Look one step further.

| Candidate heading from the novel's paragraph | First step | Birth year support | Death year support |
| -------------------------------------------- | ---------: | -----------------: | -----------------: |
| Cooper                                       |          6 |                  0 |                  0 |
| James                                        |          5 |                  0 |                  0 |
| James Fenimore Cooper                        |          3 |                 11 |                 21 |
| Fenimore                                     |          2 |                  0 |                  0 |

Only **James Fenimore Cooper** leads to continuations in the requested
positions. His article supplies **1789** and **1851**. All eight example authors
have two-word names. The second article has helped us decide how many words to
take from the first.

On 120 questions, choosing the first answer by signed positions and then
following it gave **42.2** correct chains. Requiring a matching heading gave
**64**. Requiring that the second article could also supply a date gave **76**.
This was enough to recover every available chain in this sample. It also
frequently gave a convincing wrong answer when an article was missing.

## How the two steps work

We reuse [the previous experiment's demonstrations](../relations/README.md). The
user supplies a starting title and two sets of example rows. For a novel the
first set pairs eight other works with their authors. For a film it pairs eight
films with their directors. The second set pairs eight composers with either
their birth years or their death years. The program receives no intermediate
name, list of people, words such as `directed` to search for, or candidate
dates.

[Similarity from Symbols](../../symbols.md) lets us treat a Collection as one
position and change the origin. Here the first answer, a span from one
paragraph, becomes the origin for looking up another paragraph. The choice of
which first answers to keep is our experiment.

1. **Learn both positions from examples.** For each example, look up its exact
   title in the 2023 English Wikipedia training split. Align the opening
   paragraph on the example answer. Count how many examples witness each (signed
   displacement, Mass) within four positions of the answer, once per example.
   Keep case. A multiword answer occupies one position.
2. **Propose a name.** In the work's opening paragraph try all spans of one
   through five Masses, punctuation included. Add the example counts at matching
   signed positions around each span. Let A be the strongest such sum for each
   distinct span. The optional form restriction requires the same sequence of
   initial letter cases, decimal widths and punctuation as a demonstration
   answer.
3. **Follow the proposed name.** Look up a distinct training article with that
   exact tokenized heading. Ambiguous headings are ineligible. Try answers with
   a form observed in the second examples, here four digits. The
   [alignment inside a Mass](../relations/README.md#changing-the-unit-of-mass)
   also allows the birth year at the start of a longer digit string. For
   example, `186815` in the Gaston Leroux article yields `1868`. Let B be the
   greatest positive signed support for any such answer in this article, or zero
   in its absence.
4. **Use the second step in the first.** The `supported` rule chooses the
   largest positive A among headings with positive B. The `joint` rule maximizes
   A × B instead. This counts pairs of matching observations across the two
   steps. In both cases output the strongest date or dates at the selected
   heading. All positions come from the two sets of prompt examples and the
   articles. [Implementation](links.py)

## What could be recovered?

We tried the rules first on the 60 works of the earlier panel, for which we have
creator labels only. Among the 33 works with creator headings, checking for a
compatible date did better at identifying the creator than multiplying support.
We retained both comparisons.

A separate agent chose [30 new films and 30 new novels](panel/README.md) with 60
different deceased creators, all distinct from earlier subjects and creators.
The agent used published credits, dates and the work title index, without
reading paragraphs. They froze answers before checking creator title
availability. We froze the predictions before receiving the answers. The
held-out items are questions about articles already in the corpus. These are
selected works by known authors and directors.

- All 60 works have a training article. In 59 the reference name appears as a
  span. The Werther article omits `von` from `Johann Wolfgang von Goethe`.
- Forty names match an exact article heading. Of those, 39 can be reached from
  the work with the reference spelling. The Henry James opening omits both
  dates. This leaves 38 works and **76 available answers**.
- Only two requested years occur even as substrings in the first article or
  visible prompt, both in `The Red Badge of Courage`. Applying the second rule
  directly to the work gives 28 guesses and two exact years. Providing the true
  intermediate name to the second step gives **78** years, including Goethe's.

## Did the second step help?

Credit is divided equally among tied intermediate answers, then among tied dates
for that name. The chain must contain both the correct person and the correct
year. Missing evidence earns zero. “Answered” uses the same tie fractions for
paths that reach any date. “Both” counts works for which the creator and both
years were uniquely correct in their separate trials.

| Rule                                               | Person / 120 | Answered | Chain / 120 | Both / 60 |
| -------------------------------------------------- | -----------: | -------: | ----------: | --------: |
| First matching form at both steps                  |           77 |       58 |       26.50 |         1 |
| Count positions among matching forms at both steps |           28 |       38 |          22 |        11 |
| Follow strongest A                                 |        63.37 |    42.70 |       42.20 |        18 |
| Follow strongest A with matching name form         |           89 |       65 |          62 |        31 |
| Require a distinct heading                         |           66 |       72 |          64 |        29 |
| Also require the work mentioned in its article     |           30 |    54.67 |          30 |        15 |
| Require a compatible date form there (`dated`)     |           76 |       96 |          76 |        38 |
| Require positive B (`supported`)                   |           76 |       97 |          76 |        38 |
| Require positive B and the name form               |           62 |       84 |          62 |        31 |
| Choose by B alone among all spans                  |        50.53 |       99 |       50.53 |        19 |
| Multiply A × B (`joint`)                           |           73 |       97 |          73 |        35 |
| Multiply using unordered nearby Masses             |           73 |      112 |          72 |        35 |
| Multiply using absolute displacements              |           73 |      103 |          72 |        34 |
| Reverse first-step signs in the product            |           29 |       84 |          29 |        14 |
| Reverse second-step signs in the product           |        29.50 |       75 |           9 |         0 |

The first-form rule excludes candidates sharing a token with the title, ignoring
case. The ordinal rule counts examples with the answer at the same index among
compatible spans ordered by start and width. The `dated` check looks for any
compatible form surviving the title exclusion. The backward check searches for
the work title up to a parenthesized qualifier in the second paragraph. It keeps
the first step's signed ranking.

The form restriction helps in the forward direction. It gives **89** correct
person credits even though only 80 questions have the required heading. When the
goal is the entire chain, the unrestricted first step can follow names whose
form differed from every example. The `supported` rule gets 42 chains for the
films and 34 for the novels. It also answers 21 unavailable questions
incorrectly. Requiring the mere presence of a compatible form works just as well
here and makes one fewer attempt.

Multiplication can favor an easier date over the stronger name. For
`Casablanca (film)`, the heading `Michael` scores 20 but has no supported birth
year. Michael Curtiz scores 19 and his 1886 scores 2. Peter Lorre scores 7 and
his 1904 scores 8. The product picks Lorre, **56 to 38**. The positive-support
test picks Curtiz.

### Alternatives and accidental matches

We rotated the B counts among the eligible headings with positive A, in
tokenized alphabetical order. Average over every cyclic shift including the
original. After selecting by the product, always get the year from the selected
article itself. This gives 18.39 correct chains. Rotating only among headings
with positive B keeps eligibility fixed and gives 67.91, closer to the actual
product's 73. Of the 76 available questions, 47 have at least two headings with
positive A and B. There the comparison is 38.91 for the latter rotation, 44 for
multiplication and 47 for `supported`.

On all 118 questions where the prompt and work omit the requested year,
`supported` gets 74. Among the 76 available questions we also excluded any work
named in the creator article. The remaining **44** questions pass both checks.
Requiring just a heading gets 34, multiplication 42 and `supported` 44. Of these
44, 31 also have a year unique among all 120 answers. The 31 successes survive
that restriction.

The same year can be right for the wrong reason. For the death-year question
about `The Sound of Music (film)`, the unordered product returns 2005 via Ernest
Lehman. The intended intermediate was Robert Wise. Scoring the year alone would
hide that mistake.

## Further checks after seeing the results

Hold the `dated` requirement fixed. Vary one step and use signed positions at
the other. The table shows complete chain credit out of 120.

| Rule varied                   | Change name selection | Change date selection |
| ----------------------------- | --------------------: | --------------------: |
| First matching form           |                    56 |                    38 |
| Position among matching forms |                 39.33 |                    74 |
| Nearby Masses in any order    |                    67 |                    75 |
| Absolute displacements        |                    73 |                    75 |
| Signed displacements          |                    76 |                    76 |
| Reverse the signs             |                    15 |                    11 |

Just using the earliest span leading to a compatible date gives 53. Date
extraction itself is easier. Even in the 20 reachable biographies offering more
than two distinct compatible answers, the ordinal rule gets 38/40 and the
unordered rule gets all 40.

Two checks expose the risk of returning an answer despite missing evidence.

- Require a unique common choice from `supported` and the forward rule with
  form, each giving just one name. This preserves 62 chains on 64 attempts,
  little change from the latter alone. Both rules select William Heinemann for
  `The War of the Worlds`.
- For the 76 available questions remove the winning heading from `supported`.
  This is equivalent to deleting the correct creator article on these trials
  because the other candidates' scores are independent. The rule still answers
  47 times. None has the right chain. Date-only scoring gives 1.5 points,
  including 1870 from `Chapman & Hall` for `Great Expectations`.

## Reproduce it

Prepare the [2023 encyclopedia](../corpus/README.md) first. From the repository
root, the single-title commands print the count at each step. The panel commands
write predictions before [scoring](score.py). The
[panel record](panel/README.md#blind-scoring) contains the hashes. Use
`--details` on the score command for individual trials.

```sh
python3 -m unittest ai.training.chains.test_links
python3 -m ai.training.chains.run --novel 'The Last of the Mohicans'
python3 -m ai.training.chains.run --film 'Casablanca (film)'
python3 -m ai.training.chains.run --dev
python3 -m ai.training.chains.score --dev --group article
python3 -m ai.training.chains.run
python3 -m ai.training.chains.score --controls
python3 -m ai.training.chains.score --controls --group available
python3 -m ai.training.chains.score --controls --group many available
python3 -m ai.training.chains.score --group available competing
python3 -m ai.training.chains.score --group strict
```

`--group` intersects any of the flags printed by the score command, including
`hidden` for years absent from the prompt and first article and `distinct` for
unique years within the strict check. Use `--controls` for the subsequent
checks. `left_` varies the first step, `right_` the second, `agree` requires
agreement and `remove` omits the winning heading or headings.
