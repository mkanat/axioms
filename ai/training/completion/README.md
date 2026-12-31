# Continuing an unfinished prompt

What comes after the last visible Mass? The writer receives only the prompt. It
can produce several words, change the origin after each, add a closing
Collection, stop, or find no evidence. It never receives the length of the
desired continuation or a list of answers.

## Try it

[Prepare](../corpus/README.md) just the source you want, then build its position
index once. Wiki uses about 771 MiB on disk. The full PG-19 index takes about 19
GiB on disk and a similar amount of memory to build. The large builder needs a
C++20 compiler. For a small trial, replace `wiki` with `brown` or `books` in the
first two commands.

```sh
python3 -m ai.training.completion.index wiki
python3 -m ai.training.completion.run --corpus wiki --limit 16 --explain 'The first person to land on the moon was' 'The Nile is a river that'
python3 -m ai.training.completion.build_large pg19
python3 -m ai.training.completion.run --corpus pg19 --limit 16 'A gull followed the little boat until' 'When liquid water boils , it turns into'
```

Separate punctuation with spaces. Each prompt starts a fresh construction. Here
are selected results of the default `close` rule with a 16-token limit.

| Source | Prompt                                   | Continuation                       |
| ------ | ---------------------------------------- | ---------------------------------- |
| Wiki   | The first person to land on the moon was | neil armstrong .                   |
| Wiki   | The Nile is a river that                 | runs through england .             |
| Wiki   | The horse jumped                         | to number one .                    |
| PG-19  | A gull followed the little boat until    | it neared the opening to the bay . |
| PG-19  | Miriam set down her cup and listened for | the sound of his footstep .        |
| PG-19  | When liquid water boils , it turns into  | a beautiful maiden .               |
| PG-19  | A newborn kitten grows into an adult     | plant .                            |
| PG-19  | A newborn puppy grows into an adult      | plant .                            |

The first two are demonstrations outside the scored panel. Wiki paragraph 630194
has eight positions aligned before `neil`. Its next position gives `armstrong`.
Paragraph 227737 then supplies a period. In the Nile example the choice of
`runs` was a three-way tie. The winning row 169862 supplied both following words
as well. Reproducing the rest of a good positional match can import the wrong
river.

## Change the origin after each word

Use [signed positions](../../symbols.md#4-combining-the-matrices) within a
case-folded training row. The index holds the row of every occurrence. A suffix
of length three is a Collection with offsets −3, −2 and −1 from the desired
position. Collect its witnesses. If there are fewer than eight, retain them and
also try length two, then one under the same condition. For an unknown last
Mass, move the origin back to the nearest known Mass and preserve the gap. Drop
positions past End.

Take at most 1,024 occurrences at each width, evenly spaced in the index's order
including the endpoints. The order within an origin is by the IDs of its two
predecessors, nearest first, then by position. IDs follow first appearance. This
cap uses a deterministic spread. Repeated positions count once. For a proposed
next Mass, each row supplies just its best aligned witness. The scores below are
explicit experimental choices built on the paper's alignments.

- `count` prefers the most supporting rows.
- `single` prefers the greatest number of matching signed positions among the
  last twelve, then the number of rows reaching that score, then all its rows.
- `paired` prefers the **second** greatest number of matches, then the number of
  rows reaching at least that value, then the greatest number of matches. A
  single row has second score zero. `nearest` uses this rule with just the last
  three positions and abstains when the final Mass is unknown.
- `paragraph` adds to the twelve-position score one point for each of up to five
  distinctive Masses seen anywhere in the witness row. Select the least frequent
  distinct known Masses of the original prompt excluding the final three. Apply
  the paired rule to the sums.

Break remaining ties by earliest retained occurrence. Append the chosen Mass to
the prompt and align again. For these rules forbid supplying the same word twice
after the same last pair during construction. Stop on End, a period, question
mark, exclamation point, lack of evidence or the token limit.

### A Collection can supply a stopping point

Use up to the four least frequent known Masses of the full prompt, at most half
its distinct known Masses, as additional origins anywhere in the row. Count one
point per shared origin in addition to exact signed matches.

- `row` looks for a witnessed interval of 1–12 tokens followed by one of the
  three terminal marks. It takes the best such interval by combined score.
- `close` tests a closing interval of up to six tokens and a terminal mark at
  each of zero through eight provisional steps, within the output cap. For each
  provisional step choose the best next nonterminal using the `single` rule on
  combined scores. For a closing proposal subtract one for each nonterminal it
  supplies and one for each agreement with a provisional word supported by that
  very row as first witness. A Mass the row itself just supplied would otherwise
  reinforce its own position. Break ties by signed agreements less those echoes,
  then shortest ending and earliest occurrence.
- `new` adds one constraint to `close`. After stripping exterior punctuation the
  proposed continuation must contain text and must occur nowhere in training as
  a single interval.

Every rule here uses the same stored observations, including periods and
punctuation. End and the literal final mark are different symbols. The
[exchange experiment](exchange.md) tests stronger conditions on reuse.

## Can we predict what an author actually wrote?

Keep the first twelve tokens of each eligible test paragraph, requiring token
twelve to be alphabetic. Include End as the target if the paragraph ends there.
Use all 1,542 eligible WikiText-103 openings and ten openings per PG-19 test
book selected by a hash of book ID and row number. Exclude 41 books with
[large overlaps](../corpus/overlap.md) for the main PG-19 comparison, leaving
590 prompts. Predict at most 16 tokens. All comparisons are case folded. Every
abstention counts as a miss. Each column counts exact matches.

| Rule      | Wiki next /1,542 | Alphabetic /1,271 | First 3 /1,524 | PG next /590 | Alphabetic /476 | First 3 /567 |
| --------- | ---------------: | ----------------: | -------------: | -----------: | --------------: | -----------: |
| count     |              400 |               307 |             28 |          145 |             100 |            6 |
| single    |              389 |               311 |             84 |          124 |              84 |           10 |
| paired    |              409 |               315 |             41 |          131 |              91 |            9 |
| paragraph |              419 |               330 |             45 |          144 |              95 |            9 |
| row       |              283 |               238 |             48 |           75 |              54 |            7 |
| close     |              385 |               318 |             75 |          110 |              81 |           10 |
| new       |              396 |               327 |             89 |          114 |              83 |           11 |

The alphabetic columns condition on the author's next token. The three-token
columns require three remaining tokens and can include punctuation. The program
receives neither condition. These are exploratory comparisons. The author may
have chosen any of many sensible endings.

**Inspect the successes.** In the full 100-book PG-19 sample, `close` got 63/963
triples. In 52 successes even **all fifteen** positions together already
occurred in a training row. After screening, 4 of 10 successes had this
property. For `new`, 67 of 77 became 5 of 11. All eleven retained successes had
at least the last prompt Mass plus the three words together in training. On Wiki
all 89 triples from `new` had that four-position support too, and 37 included
the full fifteen. A _continuation_ can be new even if its opening has been seen
many times.

### Does the amount of text matter?

Take nested prefixes of the same hash-ordered PG-19 training books, stopping at
the first paragraph boundary at or above each size. Use the same 590 openings.
The last line switches source at roughly the 100 million scale.

| Training tokens  | Next by count | Next by close |
| ---------------- | ------------: | ------------: |
| 1 million        |            82 |            60 |
| 10 million       |           102 |            82 |
| 100 million      |           127 |           101 |
| 1 billion        |           139 |           106 |
| All 2.38 billion |           145 |           110 |
| Wiki, 99 million |            69 |            44 |

For `count`, moving from a million to all of PG-19 improved 40 books, tied 17
and hurt two. There is one training order here. The differences combine size,
subject mix and the writers available at each size. Using comparably much
encyclopedia text did considerably worse on book openings.

### Do the first nine positions contribute?

As a follow-up take **all remaining distinct openings** from the screened books.
Exclude the initial trial openings, duplicates and every opening seen as a
contiguous interval in full training. Selection uses only the visible opening
and the book screen. This removes 635 earlier or repeated openings and 167
training matches. There are 48,351 cases from 58 books, including 38,321
alphabetic targets. If the final word is unknown at a given training size all
rules abstain. Otherwise the witnesses are identical between rules at that size.
Only the counts credited to them change.

| Training tokens |  count | nearest 3 | Reverse first 9 | All 12 | 3 + shared | 12 + shared |
| --------------- | -----: | --------: | --------------: | -----: | ---------: | ----------: |
| 1 million       |  7,542 |     7,696 |           7,501 |  7,511 |      7,230 |       7,282 |
| 10 million      |  9,879 |    10,005 |           9,600 |  9,689 |      9,242 |       9,291 |
| 100 million     | 11,291 |    11,464 |          10,902 | 11,069 |     10,690 |      10,866 |
| 1 billion       | 12,342 |    12,434 |          11,820 | 12,145 |     11,529 |      11,917 |
| Full            | 12,668 |    12,746 |          11,997 | 12,325 |     11,786 |      12,097 |

Use `paired` throughout except in the count column. The reversed control keeps
the same nine Masses in the opposite order before the same final three. The two
shared columns add the five earlier origins of `paragraph`. The full table left
94 last Masses and 66 targets unknown.

At full size the earlier **order** helped over reversal by 328 cases. But
counting the nearer three alone did better by 421 cases than counting all
twelve. This advantage survived restricting the targets to alphabetic words
(8,556 vs 8,302), and appeared in 46 books, with nine losses and three ties.
Giving each book equal weight gave 25.92% vs 24.62%. A more selective use of
[earlier positions](../long_origins/README.md) tests whether to let them
overturn a local choice.

## Would we want to read the result?

An agent wrote [80 independent prompts](prompts.tsv), twenty each of simple
facts, paired contrasts, prose and explanations. The ten contrast pairs change
something important while retaining a similar ending. Neither a reference
continuation nor the category goes to the writer. The prompt set was used during
exploration, so it is a diagnostic panel. Later panels used fresh prompts. A
coherent sentence need not supply the requested fact.

Two AI readers for each source judged the deduplicated complete displays without
knowing the rule. Zero means broken, incomplete or truncated, one means formed
but dubious or incoherent, and two means formed and plausible. Allow spacing,
capitalization and minor tokenization artifacts. Require at least one new
alphanumeric token in the sense of a token supplied by the writer. Take the
lesser grade. Agreement was 257/265 for [Wiki](wiki.tsv) and 262/273 for
[PG-19](pg19.tsv).

Agreement alone was misleading. Both initially accepted a sentence starting “Of
all the things I left behind” and ending in a broken quotation about viewership.
A [second reading](strict.tsv) covered **every** distinct display. Mix both
sources, sort by display hash and deal to three pairs of fresh readers. Reject
dangling quotations, unverifiable leaps and sentences needing invented
circumstances to make sense. The two readers per display agreed on 523/538
grades. Their shared model can still make shared errors. All results below are
out of 80, including failures.

| Source | Rule   | Formed, first | Plausible, first | Formed, strict | Plausible, strict | All four, ended | Of these, unseen tail |
| ------ | ------ | ------------: | ---------------: | -------------: | ----------------: | --------------: | --------------------: |
| Wiki   | single |            46 |                5 |             39 |                 3 |               3 |                     0 |
| Wiki   | row    |            70 |               14 |             69 |                 8 |               8 |                     0 |
| Wiki   | close  |            67 |               15 |             67 |                 7 |               7 |                     0 |
| Wiki   | new    |            62 |                9 |             50 |                 2 |               2 |                     2 |
| PG-19  | single |            42 |                8 |             34 |                 5 |               5 |                     2 |
| PG-19  | row    |            68 |               21 |             65 |                10 |              10 |                     0 |
| PG-19  | close  |            63 |               21 |             55 |                11 |              11 |                     0 |
| PG-19  | new    |            55 |                8 |             50 |                 4 |               4 |                     4 |

The `new` rule produced 80 unseen endings per source, but 53 Wiki and 45 PG-19
endings had all but one token in a contiguous training interval. Among the four
rules, **no ending** on either source passed all four readers and kept its
longest training interval at or below three quarters of its length. This
motivated [a stricter construction test](exchange.md).

The `close` rule supplied identical continuations for seven of ten contrast
pairs on Wiki and six on PG-19. It began with the full reference answer on
**0/40** factual or contrast prompts on each source. Exact spelling makes a
difference. PG-19 completed “The positive square root of 25 is” with `5 .`,
where the reference was `five`. Conversely, an answer can start right and go on
to contradict itself.

### Is the first Mass at least available?

[anchors.py](anchors.py) tried selecting the least common four alphanumeric
prompt Masses occurring fewer than 50,000 times, counting rows shared with each
other alphabetic Mass absent from the prompt, and dividing each count by the sum
of their occurrence counts. Sum across origins. Among the first 300 candidates,
test which ones occur after the prompt's last Mass, before it, or after it and
before a period. The latter observations can occur in different rows unless
specified. Each candidate is a **single Mass** here.

Every reference first word occurred in Wiki training. On the original 40
questions the unfiltered order put one first word at the top and seven within
five. Requiring a following position gave two and eight. On a
[fresh 80](replication.tsv), 40 individual questions and twenty contrasting
pairs, these were one and eight before filtering, two and eight after. Requiring
the last prompt Mass, the answer and a period all in one interval gave one and
seven. `close` alone recovered two first words in this second panel. Broad
co-presence gave little help. A separate
[study of alternative orders](../facts/README.md) holds the relation fixed.

## Reproduce

Use the commands at the top to build the two indexes. The full builder and the
scale variants use [a stable three-pass sort](order.cpp) to locate matching
Collections. They produce the same native 32-bit integer layout as
[index.py](index.py) for small inputs. The programs check a spread of 10,000
positions on the large builds, and the tests compare both builders byte for byte
and check all short spans against a direct scan. The index format needs fewer
than 2³² positions including row separators. Each corpus has its own vocabulary.

```sh
python3 -m unittest ai.training.completion.test_completion
python3 -m ai.training.completion.evaluate wiki
python3 -m ai.training.completion.evaluate --source wiki pg19
python3 -m ai.training.completion.evaluate --source pg19 pg19
python3 -m ai.training.completion.evaluate panel
python3 -m ai.training.completion.evaluate --source pg19 panel
python3 -m ai.training.completion.anchors
python3 -m ai.training.completion.positions pg19
for n in 1 10 100 1000; do
    python3 -m ai.training.completion.build_large pg19 --millions "$n"
    python3 -m ai.training.completion.evaluate --source "pg${n}m" pg19
    python3 -m ai.training.completion.positions "pg${n}m"
done
```

The extra four indexes total about 8.6 GiB. The [evaluator](evaluate.py) writes
per-document counts and blinded displays under
`tmp/symbols/completion/<source>/`. The [longer comparison](positions.py) writes
`origins.tsv` there. Each rating file contains a display ID (the first twelve
hexadecimal digits of the SHA-256 of the exact display) and two grades.
Regenerating displays with the same text recovers the original judgments. A
changed display needs a fresh reading.
