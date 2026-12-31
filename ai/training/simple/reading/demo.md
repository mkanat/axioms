# Watch a word move

Give the [four-position procedure](collections.md) just these invented training
articles. The example works without a download. We know which rows describe the
same event.

| Ordinary account                 | Alternative account               |
| -------------------------------- | --------------------------------- |
| Hall 1001 opened on 7 June 1900. | Hall 1001 opened on June 7, 1900. |
| Hall 1002 opened on 7 June 1901. | Hall 1002 opened on June 7, 1901. |
| Hall 1003 opened on 9 July 1902. | Hall 1003 opened on July 9, 1902. |
| Hall 1004 opened on 9 July 1903. | Hall 1004 opened on July 9, 1903. |

Use the year as origin. Each word, numeral and punctuation mark occupies one
position. The four-digit labels on the halls can also serve as origins, but
there are too few preceding words to learn a three-word pattern around them.

| Position or operation      | −3   | −2 | −1   | 0    |
| -------------------------- | ---- | -- | ---- | ---- |
| First ordinary observation | on   | 7  | June | 1900 |
| Corresponding observation  | June | 7  | ,    | 1900 |
| Observed instruction       | −1   | −2 | `,`  | keep |
| New ordinary account       | on   | 7  | July | 1921 |
| Constructed continuation   | July | 7  | ,    | 1921 |

The three positions before the origin are a Collection. One move brings the word
at −1 to −3. Another placement keeps −2 unchanged. The comma comes from the
other account's own wording. The table records `july` in the appropriate
ordinary position twice, both times with a 9, and `7` twice, both times with
June. Thus the table allows a combination we never showed it. It needs no names
for the classes of things we recognize as dates or months.

## Try the observations

From the repository root, using Python 3.12 or later, run

```bash
python3 -m ai.training.simple.reading.complete --toy
```

This supplies `Hall 1050 opened on 7 July 1921.` as the ordinary row and
`Hall 1050 opened on` as the known opening. The answer is `july 7 , 1921`. The
zero-based ordinary origin is 6. Its six visible ordinary positions are
`hall opened on 7 july .` with the two four-digit positions withheld. Three
visible prefix positions also have the required witnesses. This gives the nine
observed positions in the output. The last line gives the signed ordinary
positions and the added Mass, in order.

Try retaining each observed three-word spelling as a unit. Both of the familiar
combinations have comparable evidence. They tie.

```bash
python3 -m ai.training.simple.reading.complete --toy --fixed
```

Now ask for the 8th. No observation licensed transferring the spelling `8` in
this position, so the movement procedure passes.

```bash
python3 -m ai.training.simple.reading.complete --toy \
  --source "Hall 1050 opened on 8 July 1921." \
  --prefix "Hall 1050 opened on"
```

Omit `--toy` and supply both texts to use the
[paired training openings](../../corpus/simple/README.md) instead. The program
learns the observations anew. Add `--require change` to exclude a continuation
already present as a complete run through that ordinary position. Use
`--require move` to require a changed offset as well. The
[competition study](competition.md) checks the cost of these extra requests.

The toy corpus was constructed to make the operation visible. These examples do
not establish that an unprompted writer would decide to give a date, nor that
the same evidence usually determines the desired placement in natural prose. The
[free writer](../write/procedure.md) gets no length, final shape or request for
a change.
