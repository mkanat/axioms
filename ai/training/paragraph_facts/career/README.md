# Can we find both ends of a playing career?

Cliff Aberson played for the Chicago Cubs from 1947 to 1949. His opening
paragraph ends with **1946**, a football season. Which years should complete
these sentences?

- The Major League Baseball debut of Cliff Aberson was in **1947**.
- The final Major League Baseball game of Cliff Aberson was in **1949**.

Neither `debut` nor `final` occurs anywhere in his article. The program got both
years by finding a position in common with other articles. On Eddie Ainsmith it
made a revealing mistake. The first parenthesized span of game years, 1910–1918,
gives his seasons with Washington. He played through 1924.

The program found both correct, different years for **1,860** of
[9,174 players](../baseball/README.md). That is 20.3% of all names and 30.8% of
the 6,032 with different years. A simple rule taking the first and last years
after the first closing parenthesis recovered 1,780 pairs. The program alone
recovered 383 pairs and the simple rule alone recovered 303. We supplied two
fixed requests, the subject boundaries, the topic and the four-digit answer
shape.

## Which position belongs to which word?

Following [Similarity from Symbols](../../../symbols.md), we aligned on the same
written Mass, then changed the origin. We withheld all exact panel headings and
earlier names. Of the remaining 6,240,667
[training articles](../../corpus/articles/README.md), 15,006 had the shared
phrase `Major League Baseball` in the opening.

For each possible origin in the opening, take the first and last four-digit
tokens after it. On pages where these differ, which spelling repeats near a word
unique to one request in a later paragraph? The strongest opposing preferences
came from `league` and two of the three possible cue words.

| Later cue | First after league | Last after league |
| --------- | -----------------: | ----------------: |
| debut     |                805 |                83 |
| final     |                 55 |               230 |

Twenty-three origins met the [support rule](plan.md) with that direction. Giving
each opening the next article's later observations left zero qualifying origins.
Realigning on the two positions yielded six short forms including `from X to Y`.
On each new page take the outer years after a supported origin in the first
usable paragraph of five, preferring the first such short form. A lone year
fills both positions.

## What did it recover?

We [locked the predictions](outputs.sha256) before scoring against SABR's game
years. Exact headings found 8,067 articles. A name can identify someone else,
and an alternate title can escape the discovery exclusion. For all 7,148
proposed pairs, both years appear in the recorded paragraph. A missing page or
answer scores zero.

| Reference years | Names | Debut right | Final right | Both right | Abstained |
| --------------- | ----: | ----------: | ----------: | ---------: | --------: |
| Different       | 6,032 |       2,702 |       2,062 |      1,860 |     1,180 |
| Same            | 3,142 |       1,301 |       1,239 |      1,159 |       846 |
| All             | 9,174 |       4,003 |       3,301 |      3,019 |     2,026 |

Frank Abercrombie's fifth paragraph supplied 1871 for both requests. Such cases
give no evidence about direction. Among different-year records, both spellings
occur in 2,380 openings, 2,964 sets of five paragraphs and 3,389 whole articles.
Among the 3,544 matched articles in this group with neither cue, 1,209 yielded
both years correctly.

| Way of choosing the years           | Both different | Both same |
| ----------------------------------- | -------------: | --------: |
| Ranked origins and intervals        |          1,860 |     1,159 |
| Omit intervals                      |          1,850 |     1,162 |
| Opening only                        |          1,779 |     1,051 |
| Use only `league` as origin         |          1,568 |       932 |
| Outer years after first `)`         |          1,780 |     1,110 |
| Skip two opening years              |          1,768 |     1,108 |
| Outer years after the shared phrase |          1,538 |       928 |
| Outer years in opening              |             10 |        11 |
| Nearest year to each cue            |            141 |        26 |
| Most frequent year                  |              0 |       209 |
| Exchange requests                   |              1 |     1,159 |
| Circulate pages by length           |              3 |        20 |

The interval preference changed 960 distinct-year pairs. It gained 314 and
lost 304. An [audit after scoring](audit.py) shows how the effects cancel.
`from X to Y` gained 178 and lost 89. `between X and Y` gained 53 and lost one.
Parenthesized ranges gained 18 and lost 185. In 146 of those losses another
opening parenthesis followed by a year appears later in the same paragraph. For
Tommie Aaron the selected interval described his years as a manager. Finding a
recurring form still leaves the question of what that particular occurrence
describes.

## Reproduce

Prepare the linked articles and baseball panel first. Run from the repository
root. The first command uses only invented examples. A second run with a
different Python hash seed reproduced the discovery table and every prediction
byte for byte.

```sh
python3 -m unittest ai.training.paragraph_facts.career.test_career
python3 -m ai.training.paragraph_facts.career.discover
sha256sum -c ai/training/paragraph_facts/career/before.sha256
python3 -m ai.training.paragraph_facts.career.predict
sha256sum -c ai/training/paragraph_facts/career/outputs.sha256
python3 -m ai.training.paragraph_facts.career.score
python3 -m ai.training.paragraph_facts.career.audit
```
