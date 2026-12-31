# Check the expansion ballots on invented rows

The [reference reader](direct.py) receives the two original rows of each
article. It enumerates the possible unchanged ends of the description, then
checks all prose cuts. Each proposed exchange builds a new row together with a
table mapping every cut back to the original. This lets the reference reader
check the [writer](../write.cpp) even when the visible text ends partway through
a longer replacement.

For example, take short rows `1 2 3`, `1 5 3` and `1 6 6 3`. Each number
represents a written Mass. Each long row has the form `4 8 X 7 7 X 10` with its
own middle Collection X. Supply `1 91 92 3` and the opening `4 8 91`. All three
rows, after the exchange, agree on `92 7 7 91 92 10`. The first position
finishes a partially visible Collection. The fourth position starts its next
occurrence.

```sh
python3 -m unittest ai.training.descriptions.expand.replay.test_replay
```

The [ten tests](test_replay.py) compile the C++ writer, build tiny position
tables, and run 768 prompts twice, with and without allowing exact descriptions
in the paired search. All 32,256 replies across the 21 rules agreed, including
the donor and vote fields. Cases include duplicate placements, unseen spellings,
End, abstention, distance and width limits, ties, and a cached range of 1,024
occurrences. The paired search can still fall back to the unrestricted prose
ballot when exact descriptions are suppressed. For controls that change the
spelling after the vote, the evidence fields describe the vote that selected the
donor.

This checks implementation behavior. The invented rows have no independent
Meaning judgments and cannot measure the quality of English writing.
