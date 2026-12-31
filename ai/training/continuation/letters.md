# Were the words of a possible ending new?

The [Pair rule](README.md#could-a-better-choice-have-recovered-a-new-ending)
allowed six new endings even if we gave it the right length and made every
choice correctly. In five of the six, the words already occurred together in a
training sentence. Requiring the word sequence to be new leaves **one possible
ending in 8,746 answered cases**, or **one in 9,013** including abstentions.
Pair's actual choices recovered none.

We rechecked the same five-token openings after seeing the original results.
Each row below counts reference endings containing at least one alphabetic
token. **Answered** means the fifth token occurred in training. **Possible**
means that every step to the author's ending had the witnesses Pair requires.

| Absent from the same corpus's training rows | Brown all | Answered | Possible | Books all | Answered | Possible |
| ------------------------------------------- | --------: | -------: | -------: | --------: | -------: | -------: |
| Literal ending, including punctuation       |     5,010 |    4,823 |        0 |     4,401 |    4,310 |        6 |
| Word sequence at the end of a row           |     4,937 |    4,752 |        0 |     4,262 |    4,175 |        2 |
| Word sequence anywhere in a row             |     4,864 |    4,681 |        0 |     4,149 |    4,065 |        1 |

The last two checks keep only tokens for which `isalpha()` is true after case
folding. This drops numbers, punctuation and words with internal apostrophes or
hyphens. Apply this to the reference ending and to each training row separately.
All positions and distances used to test Pair still include every token.

## A path through four observations

In Jane Austen's _Persuasion_, the opening `in the mean while she` continues
`was in the carriage .` This is the one remaining case. Both Last and Nearest
picked `was`. Pair took its first word from Repeated, which chose `had`, and
predicted 17 remaining tokens where the author wrote five. The table shows how
the right choices could have worked, giving the first training witness for each
required triple counting back from End.

| First position | Required triple | Books training row |
| -------------: | --------------- | -----------------: |
|             −6 | she was in      |              7,267 |
|             −5 | was in the      |             27,758 |
|             −4 | in the carriage |             35,037 |
|             −3 | the carriage .  |              4,151 |

Start with the last visible token and append the reference ending. Pair requires
every overlapping triple at its exact distance from End. The first triple also
witnesses the initial pair and its remaining length. Each following triple
permits the next choice, and the last ends the row. For endings of three tokens
or fewer the final witness alone already contains the entire ending, so none can
qualify as new.

After [preparing Brown and Books](../corpus/README.md), run the
[independent scan](letters.py) from the repository root. It prints the counts
and zero-based test and training row numbers for every possible path. The
example above is test row 1,420.

```sh
python3 -m ai.training.continuation.letters
python3 -m ai.training.continuation.run --corpus books --prefix 'In the mean while she'
```
