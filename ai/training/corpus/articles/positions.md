# What comes after “the horse jumped over the”?

In six million Wikipedia articles the entire opening occurred once. The next
word was **moon**. The writer would have been completing a screen credit in the
[article on Ed Flanders](https://en.wikipedia.org/?curid=2197689).

Drop the first `the`. A second continuation appears, **railing**, from an
[account of a frightened horse on a bridge](https://en.wikipedia.org/?curid=52984142).
Allow `horse` earlier in the same paragraph at any distance from `jumped`. Eight
rows now qualify. We can get the exact order right and still import a different
situation.

These are training observations on the [November 2023 articles](README.md). They
trace the
[paper’s example](../../../symbols.md#using-sentence-matrixes-to-construct-sentences)
at a much larger scale. The links credit English Wikipedia contributors.
Snippets and table entries use the same tokenization and case folding as the
position index.

## Try every word

Take `the horse jumped over the ___ fence .` and number each position. A
candidate must be three places after `jumped`, one after the nearby `the` and
two before a period. We treat a period as a Mass wherever it occurs in the
paragraph. Keep those requirements while adding others one at a time.

We counted **distinct alphabetic spellings** in training. Under **separate**,
each required displacement can come from any occurrence of the candidate in a
paragraph with its origin. Under **together**, a single occurrence of the
candidate must satisfy every displacement. The sign is candidate position minus
origin position. The two occurrences of `the` supply different origins.

| Add this requirement | Leads separate | Leads together | Articles separate | Articles together |
| -------------------- | -------------: | -------------: | ----------------: | ----------------: |
| +3 from `jumped`     |            143 |            143 |             2,962 |             2,962 |
| +1 from `the`        |            141 |             47 |             2,907 |             1,242 |
| −2 from `.`          |            140 |              2 |             2,883 |                98 |
| −1 from `fence`      |             20 |              0 |               504 |                 1 |
| +2 from `over`       |             20 |              0 |               502 |                 1 |
| +4 from `horse`      |             18 |              0 |               469 |                 0 |
| +5 from `the`        |             18 |              0 |               469 |                 0 |

The one shared witness after adding `fence` was `jumped over the second fence .`
in the [article on Teharje camp](https://en.wikipedia.org/?curid=35991559). It
describes an escape. Adding `horse` removes it. A fully witnessed answer to all
seven requirements would reproduce an eight-token passage. The separate columns
leave us hundreds of alternatives and no decision about which to use.

## Try the four choices in the paper

These counts are **occurrences** in full training articles for the designated
word. Each column is independent.

| Word   |  All uses | +3 from jumped | +1 from the | −2 from period | −1 from fence |
| ------ | --------: | -------------: | ----------: | -------------: | ------------: |
| cold   |   148,390 |              4 |      33,175 |         13,825 |             0 |
| water  |   870,149 |            198 |     116,985 |         51,700 |             2 |
| wooden |    99,446 |              2 |      11,797 |         11,445 |           290 |
| into   | 3,165,203 |             26 |         308 |        150,562 |             4 |

In leads alone, only `water` satisfies the paper’s first three separate
requirements. Adding `fence` leaves none. In the full articles all four satisfy
those three separately and all except `cold` satisfy all **seven** separately.
No single occurrence of any of the four satisfies even the first three together.

The strongest direct evidence for `wooden` here is how often it precedes
`fence`. Even one or two other examples can change a decision based just on
presence. Look at the actual positions.

- The two uses of `water fence` are in the **same paragraph** on
  [Konakovo Power Station](https://en.wikipedia.org/?curid=3310547).
- One use of `into fence` describes a
  [machine that wove wire](https://en.wikipedia.org/?curid=10261720).
- `wooden` after `jumped` at the right distance came from
  [`jumped from tall wooden platforms`](https://en.wikipedia.org/?curid=26978281)
  and
  [`jumped from the wooden bridge at`](https://en.wikipedia.org/?curid=32185529).
- Even `jumped` changes sense. In the leads the most frequent token of letters
  at +3 was `per`, with 38 uses. One instance comes from
  [`gross jumped to 140 per cent`](https://en.wikipedia.org/?curid=23595221).

After seeing the repeated `water fence`, we tried counting distinct articles at
each of the seven positions. For each candidate take the **least** of these
seven counts. It is zero for `cold`, one for `water`, two for `wooden` and four
for `into`. Requiring at least two articles for each position leaves `wooden`
and `into`. Requiring three or four leaves just `into`. Even that much evidence
for every position separately can leave us with “the horse jumped over the into
fence.”

## Which rows belong in the matrix?

The [paper’s six rows](../../../symbols.md#a-multi-sentence-matrix) all contain
`jumped`. We tried the same restriction at different scales, still allowing
separate observations for each displacement. In the article comparison, both
members of a pair must stay in one paragraph, but `jumped` can be anywhere on
the page. For the smallest unit, cut just after every literal period and keep
any final fragment. This cuts at abbreviations too.

Each number below counts distinct alphabetic spellings after three, four or
seven requirements in the original order. The fourth adds `fence`.

| Where must `jumped` occur?                | First three | First four | All seven | Which of the four choices pass the first four? |
| ----------------------------------------- | ----------: | ---------: | --------: | ---------------------------------------------- |
| Only in the pair that requires it         |       2,883 |        504 |       469 | water, wooden, into                            |
| In each contributing article              |       2,495 |        118 |        57 | wooden                                         |
| In each contributing paragraph            |       1,591 |         51 |        14 | wooden                                         |
| In each contributing piece cut at periods |         840 |         26 |         5 | none                                           |

At first it looks as if the paragraph restriction picks the expected word. But
the **one** supporting `wooden fence` in the 17,111 eligible paragraphs comes
from the
[Norfolk & Washington Steamboat Company](https://en.wikipedia.org/?curid=58656672).
Someone **climbed** over a wooden fence. The first `jumped` comes 96 positions
after `wooden`, in a different part of the account. Cutting the rows at periods
removes that evidence. The article comparison used 1,097,389 paragraphs across
15,020 pages and the period comparison used 17,824 eligible pieces.

The paper also qualifies the nearer `the` as following `jumped`. Keeping the
smallest unit, the five spellings satisfying all seven requirements are `and`,
`at`, `back`, `from` and `high`. Allow only a `the` following `jumped` in the
piece for the +1 observation and `at` drops out. Require that `the` occur
exactly two places after `jumped`, as in all six examples, and just `back` and
`high` remain. These observations concern one prompt. The apparent success of
`wooden` depends on both the offered choices and the chosen row boundaries.

## Leave the ending open

In leads, the Collection `jumped over the` occurred five times. In full articles
it occurred 241 times in 228 articles, with 118 distinct next Masses. The
leading three were `moon` (36), `fence` (17) and `wall` (12). The 36 occurrences
of `moon` came from 30 articles. None of the four choices in the paper followed
this Collection even once.

After noticing `moon` we also checked `cow`. For each occurrence of
`jumped over the`, see where the additional word appears. These are descriptions
of the observations. The first row can even use later words in the article. The
other rows require only earlier words.

| Where is the additional word?              | Horse cases | Followed by moon | Cow cases | Followed by moon |
| ------------------------------------------ | ----------: | ---------------: | --------: | ---------------: |
| Anywhere in the article                    |          26 |                4 |        38 |               31 |
| Earlier in the paragraph                   |           8 |                1 |        31 |               30 |
| Immediately before jumped                  |           2 |                1 |        23 |               23 |
| Immediately before jumped, preceded by the |           1 |                1 |        22 |               22 |

The last 22 examples came from 17 articles. A familiar phrase can recur even
across many pages. We cannot infer 22 independent observations of what cows can
do. This is a single worked example, selected in advance by the paper, with an
exploratory comparison to the other animal.

## Repetition across the article splits

We compared every held-out row with **all** training paragraphs. Each nonempty
paragraph earns a full match if its entire case-folded token sequence recurs as
an entire training row. We also looked for a shared interval of at least 32
consecutive tokens, allowing other text on either side in both rows. Matches
stay in one paragraph in each source. Punctuation counts as a position.

| Test paragraphs           |      Rows | Full matches | Any shared interval of 32 or more |
| ------------------------- | --------: | -----------: | --------------------------------: |
| All leads                 |    63,625 |           57 |                             2,276 |
| Body, fewer than 8 tokens |   975,234 |      771,665 |                                 0 |
| Body, 8–31 tokens         |   358,891 |       61,565 |                                 0 |
| Body, at least 32 tokens  |   286,122 |        4,484 |                            18,714 |
| All rows                  | 1,683,872 |      837,771 |                            20,990 |

The last two columns can overlap. Full repeats account for 49.75% of rows but
only 8.60% of tokens. Short headings such as `References` contribute many rows.
Within the last body group 1.57% of rows repeat in full. And although duplicate
**leads** were removed, 57 test leads repeat in full as training body
paragraphs. Intervals of 32 or more turned up on 8,750 test pages.

For development the corresponding counts are 838,567 full repeats in 1,675,644
rows, and 21,184 shared intervals counted once per matching row across 8,757
pages. Counting one longest qualifying interval per row, or the whole of a
shorter repeated row, accounts for at least 3,958,042 of 36,255,189 test tokens
and 3,927,094 of 36,198,367 development tokens. The audit can miss changed
wording, shorter shared passages and repetitions across paragraph boundaries.

### How to reproduce the checks

Run after
[preparing the article text and both kinds of index](README.md#reproduce). The
last two commands run the overlap check using the four full-text indices and
verify its output directly against raw tokenized text.

```sh
python3 -m ai.training.corpus.articles.jumped
python3 -m ai.training.corpus.articles.openings
python3 -m ai.training.corpus.articles.scopes
python3 -m ai.training.corpus.articles.overlap --workers 2
python3 -m ai.training.corpus.articles.verify
```

[The position counts](jumped.py) consider the four words and the open
continuation. [The longer comparison](openings.py) starts with every candidate
three places after `jumped`, permits corroboration in another index part and
requires each column separately or together. We checked the results by a second
direct scan of the indexed rows. [The change of unit](scopes.py) reads the
original article text for pages containing `jumped`. A separate text search and
direct counts from the candidate positions gave the same results.

[The overlap search](overlap.py) takes disjoint 16-token blocks in each eligible
held-out row and looks for each exact block anywhere in a training row. Every
interval of length 32 contains at least one whole such block. Each block lookup
starts with a triple for efficiency. We check the complete block before
extending in both directions. For rows shorter than 32 we search for an exact
full row. [A plain dictionary check](verify.py) agreed on the full-row decision
for **every** development and test paragraph. It also verified the token
sequence, location and both ends of every reported long match against the
original text.

Use `tmp/symbols/articles/overlap/test.tsv` or `dev.tsv` in that folder to
identify a matched row. The tab-separated integers are query row, length,
full-row flag, query start within that row, training row and start within that
training row. All positions start at zero. One row per hit retains the longest
eligible interval, preferring full matches in ties. The other rows have no
record. Files `test.literal` and `dev.literal` beside the text files hold one
byte per row, 1 for a full match and 0 otherwise.
