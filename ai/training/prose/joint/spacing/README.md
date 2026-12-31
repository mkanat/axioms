# When the interval changes length

Take two nonempty Collections P and Q in an ending. Must they be the same
distance apart in both paragraphs? The
[paper](../../../../symbols.md#alignment-of-collections) gives the example of
**the fox** and **the quick brown fox**. Here we allow a single intervening
Mass, anywhere in the opening, and ask which words come after Q. No special
status is given to the beginning of a sentence or a particular kind of word.

| Observation   | Visible ending | Training ending |
| ------------- | -------------- | --------------- |
| Replace       | P X Q          | P Y Q           |
| Prompt longer | P X Q          | P Q             |
| Source longer | P Q            | P Y Q           |

The [design](plan.md) uses a fixed one-sixty-fourth of whole articles. For each
nonempty paragraph opening keep every training site with the most matched
positions in P and Q together, requiring more than the best literal ending. Test
each of the three rows above, the two unequal widths together (`shift`), and all
three together (`pooled`). Within a ballot each physical site votes at most
once. Where repeated spellings permit several locations for the change, use the
longest possible Q. The same training occurrence lists suffice to find all three
kinds of matches.

The original [one-difference writer](../gap/) could use one extra position to
locate witnesses. Here all three searches must first find two disjoint short
Collections within the same number of **matching** positions from the cut. This
matches the access cost between the three searches. It can skip a replacement
that was available to the original writer.

## Comparisons

In `pairs` compare `strict / all / replace / pooled` first. Use a unique winning
reply with the earlier [Strict condition](../gap/select.hpp), otherwise keep the
selected literal writer. Use One as the fallback in `raw`, where there is no
further requirement on a winning vote. At one, take the most common Mass at the
first position, including End. At six, take the most common whole reply. Keep
only cases with six real positions left in the author's paragraph at this second
horizon.

In the [additional comparison](extend.md) the original selected joint writer
keeps its answers unless the unequal-width vote passes Strict and has more fixed
positions than **both** replacement searches. The `higher / all / joint` rows of
`extension` show this comparison. The `equal` rows check the same decision at a
tie in matching positions. The `raw` rows use any unequal-width assignment. On
all three readings the `issued` rows also compare the assigned answers against
One.

Let A immediately precede the additional Mass X and B immediately follow it in
the longer version. Did two training articles outside the contributing article
actually use `A B` and `A X B`? The `both` rows require this. In `separate`, the
first article need only give `A X`, the second `X B`. In `reversed` require
`B A` and `B X A`. The `letters` rows require all three Masses to be alphabetic.
The supplied or proposed ending can contain punctuation elsewhere.

Each row counts eligible requests in `n` and requests changing the relevant
reply in `changed`. Counts up and down concern net changes per article. `spaced`
takes every sixth cut beginning with the first in each paragraph. It removes
overlapping author answer positions. It leaves earlier author words shared
between many openings. The `first` comparison selects the first changed answer
on each article before requiring enough author positions.

## Reproduction

Run the [shared observations and selections](../reproduce.md) first. The four
commands below preserve both new comparisons. Only the report steps compare with
held-out words.

```sh
split=dev
python3 -m ai.training.prose.joint.spacing.run write "$split"
python3 -m ai.training.prose.joint.spacing.extend write "$split"
python3 -m ai.training.prose.joint.spacing.run report "$split"
python3 -m ai.training.prose.joint.spacing.extend report "$split"
```

Repeat with `split=test`. For the small pilot prepare the ordinary pilot
writers, then run `python3 -m ai.training.prose.joint.spacing.pilot`. The
[search](search.hpp) saves one fixed record per request and one ordered list of
maximal sites per individual observation. The [additional check](interval.hpp)
records two sites where available for each interval, allowing article identity
to be rechecked. See the [independent tests](check/) for a different
construction of the alignments, including duplicate sites and repeated words.
