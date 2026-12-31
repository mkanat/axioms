# Three proposed returns and one false start

These are selected development examples. [The scores](README.md) count every
eligible request. Text is adapted from the linked revisions by English Wikipedia
contributors under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). We have
separated punctuation, marked intervals and folded the case of answers.
Positions within the proposed continuation count from zero.

## A new spelling takes two positions with its neighbor

A later paragraph of
[Barapujia](https://en.wikipedia.org/w/index.php?oldid=1249312408) gives request
1,126,775. The training witness here is from
[Baragounia](https://en.wikipedia.org/w/index.php?oldid=1264064632).

| Interval       | Prompt                                       | Witness                                      |
| -------------- | -------------------------------------------- | -------------------------------------------- |
| Opening X or Y | Niz Barapujia                                | Baragounia                                   |
| B              | village has higher literacy rate compared to | village has higher literacy rate compared to |
| G              | Assam                                        | Orissa                                       |
| C              | . In 2011 , literacy                         | . In 2011 , literacy                         |
| Next six       | rate of niz barapujia village was            | rate of baragounia village was 75            |

The literal comparison keeps the five positions of C. Its first winning source
is [Kausani](https://en.wikipedia.org/w/index.php?oldid=1326330687) and its
reply is `rate of kausani state village was`. With the separated alignment, 12
positions match. The selected observations include 72 returning examples and two
others from 74 separate training articles. **71 choose the same six positions**
after representing the opening as two positions of X.

In the displayed witness, replace `baragounia` at offset two by `niz barapujia`.
The two following words each move one position right. The 75 falls beyond the
six positions we score. The result matches the entire author's answer. Training
contains 100 copies of `niz` and **zero** of `barapujia`. Given the name in the
prompt, the writer can place it in a new position without prior evidence for
that spelling on its own.

## Repeating X can change the other words too

In [Airamia](https://en.wikipedia.org/w/index.php?oldid=1055921369), request
268,721, the nine Masses after X already match the strongest literal ending.

`Airamia | is a | | monotypic moth genus of the family Noctuidae`

| Source of the answer                                                                    | Next six                          |
| --------------------------------------------------------------------------------------- | --------------------------------- |
| Literal winner from [Tolnaodes](https://en.wikipedia.org/w/index.php?oldid=1346407164)  | erected by george hampson in 1913 |
| Example supporter from [Coarica](https://en.wikipedia.org/w/index.php?oldid=1267008706) | . its only species , coarica      |
| Vote by position of X                                                                   | . its only species , airamia      |
| Reference                                                                               | . its only species , airamia      |

The writer has 277 retained sites. **167 agree** about all six positions once
the last place is treated as the returning X. The other five positions let us
check the choice, too. Overwriting just the sixth Mass of the literal reply
cannot recover them. The winning writer changes the very first position. The
supplied spelling `airamia` was absent in training.

## Same Mass in a different Collection

In [Livingston, Alabama](https://en.wikipedia.org/w/index.php?oldid=1343491344)
the opening `Sumter County School District` is linked. Request 8,148,252 reaches
`High School and`. One prefers `madison consolidated high school` from
[Canaan, Indiana](https://en.wikipedia.org/w/index.php?oldid=1342934357). The
two-part match with
[York, Alabama](https://en.wikipedia.org/w/index.php?oldid=1351615183) gives
`sumter central high school . it`, all six correct.

This witness already says `sumter`. The choice of source did the work. The later
label identifies a school while the earlier one identifies a district. Their
common token is real, as is their connection. Recovery of the letters does not
by itself identify either referent. [The separate audit](reference/) examines
this distinction.

## A plausible pattern misplaces X

Request 1,204,171 in
[Süyümbike](https://en.wikipedia.org/w/index.php?oldid=1159989356) begins
`Süyümbike is a common Turkish given name`. Of 15 retained sites, four support
the winning proposal, including
[Yalım](https://en.wikipedia.org/w/index.php?oldid=1258341495). The writer
supplies `. in turkish , " süyümbike`. The literal reply from
[Aybike](https://en.wikipedia.org/w/index.php?oldid=1266249791) gives
`. the name is produced by` and is correct. In both this case and `Airamia`, all
positions following X were matched literally, X was absent from training and the
writer proposed a return in the sixth position.

## Recheck these cases

After [running the transfer](reproduce.md), display source revisions, witness
positions, vote counts and alternatives with

```sh
python3 -m ai.training.prose.opening.show dev 1126775 268721 8148252 1204171
```
