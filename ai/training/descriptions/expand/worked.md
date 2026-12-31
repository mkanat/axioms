# Follow a changed word into the next sentence

[Thirteen invented pairs](small.tsv) suffice to run the same writers locally. No
downloads or credentials are needed.

```sh
python3 -m ai.training.descriptions.expand --small --again --limit 24
```

Look at the third request.

| Visible row       | Words                             |
| ----------------- | --------------------------------- |
| Short description | village near the **Indigo** River |
| Opening           | Cedar Vale is a village near the  |

None of the observations contains `Indigo`. Four descriptions share the
surrounding positions. Line numbers below count from zero, as in the program.

| Row | Between `the` and `river` | Corresponding beginning in the longer row |
| --: | ------------------------- | ----------------------------------------- |
|   9 | Alder                     | High Field is a village near the          |
|  10 | Birch                     | Stone Vale is a village near the          |
|  11 | Holly                     | Iron Gate is a village near the           |
|  12 | Twin Pine                 | East Bank is a village near the           |

To see why row 10 wins, put the last supplied position at zero and read
backwards. All four candidates have `the`, `near`, `village`, `a` and `is` at
the required locations. Row 10 alone has `Vale` at −5. This gives it six
consecutive agreements and the others five. `Vale` and `vale` have the same Mass
in this experiment.

The aligned vote keeps the source prose unchanged. The reciprocal vote tries the
exchange in this source as well as each of the others, **before** comparing the
agreement. The exchange in row 10 changes two places.

| Rule       | +1         | +2    | +3 | +4  | +5         | +6    |
| ---------- | ---------- | ----- | -- | --- | ---------- | ----- |
| Aligned    | Birch      | River | .  | The | Birch      | River |
| Reciprocal | **Indigo** | River | .  | The | **Indigo** | River |

Now let the writer open the question again with its six new positions included.
The earlier exchange makes
`Vale is a village near the Indigo River . The Indigo River` agree across twelve
positions. No new observation was added to training. The next proposed words are
`marks its northern boundary .` followed by End.

There are two lessons in this example.

- A correspondence between the short and long rows can constrain two positions
  spanning a sentence boundary, including a Mass the corpus never saw. The
  fourth request starts where the first occurrence of Indigo is already visible.
  Replacing it in the older row affects how far back the writer can find
  agreement.
- The claim about a northern boundary appears in every one of the four
  observations. Neither of the supplied rows says which side of Cedar Vale the
  river is on. Even a perfect match on the earlier words does not supply that
  fact. It would be misleading to treat a continuation as a verified statement
  about Cedar Vale.

## Why try a second writer?

For the first two requests the name is `Mira Penn`. One description starts with
`engraver` and the other with `an engraver`. Neither has enough outside
agreement to identify a paired passage. The fallback chooses the earliest
continuation after two words, `is a baker .`

The [statement writer](methods.md) takes the same two positions as an explicit
name. It has seen `etcher`, `engineer` and `editor` following `is an`. The first
request produces `Mira Penn is an engraver from the south.` For the second
request the original rule gives `is a an engraver`. The
[occupied-position rule](occupied/) uses observed alternatives for the final
position of `is a`. The supplied `an` can occupy it. The writer now inserts only
`is` and supplies the same full statement for both requests.

These observations were invented to make the operations visible. The separate
[article comparisons](README.md) and [blind readings](reading.md) measure how
well they work beyond the examples. Text here restores capitalization and
punctuation spacing.
