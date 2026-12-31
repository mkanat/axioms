# When an exact copy loses its position

All 1,647 pilot openings identical to the first six source positions resumed
unchanged under the second discovery. Why might that happen? If the opening
matches the first six positions of the source, the entire opening is a longest
literal match at offset zero. Its alignment ends at (6, 6). When the original
writing was at a proposal boundary with exactly six positions consumed on each
side, the next vote has the same origins and Masses as before. The remaining
votes must agree too.

There is a qualification. **The same six Masses need not have consumed six
source positions.** We tried the following example after the development counts.
It is separate from the planned comparisons.

| Longer rendering                       | Shorter rendering                 |
| -------------------------------------- | --------------------------------- |
| they knew that that path was open .    | they knew that path was open .    |
| they heard that that road was closed . | they heard that road was closed . |

Supply these two examples, then exchange the columns and repeat. Each direction
has two votes for changing the length of the Collection. Both queries begin
`we told our friends yesterday that`. In the first direction the source
continues `that ship would arrive tomorrow .`. In the second it continues
`ship would arrive tomorrow .`. The first candidate occurrence of `that` can
mark the start of a reported statement. The second can point to a particular
ship.

| Training      | Continuation from the carried position | Continuation from a fresh opening | Coordinates of the proposal containing position seven |
| ------------- | -------------------------------------- | --------------------------------- | ----------------------------------------------------- |
| Long to short | ship would arrive tomorrow .           | that ship would arrive tomorrow . | (7, 6)                                                |
| Short to long | that ship would arrive tomorrow .      | ship would arrive tomorrow .      | (5, 5)                                                |

Both continuations undo a learned change on resumption. Both versions can also
preserve the same claim. A change in text alone would overstate a loss of
Meaning here.

In the expansion direction, finishing the second `that` and only then realigning
has its own problem. The extra `that` in the supplied opening has no second
occurrence in the source. The writer passes over `ship` while accounting for it.
Its continuation from the original pause is `that would arrive tomorrow .`,
dropping the noun.

## Reproduce both directions

Use the [writer built for the pilot](../). These supplied pairs are constructed
evidence, with no corpus import.

```sh
x=tmp/symbols/editions/unpaired/write
exe="$x/bbe-ylt/resume/program"
printf 'they knew that that path was open .\tthey knew that path was open .\nthey heard that that road was closed .\tthey heard that road was closed .\n' > "$x/long-short.tsv"
awk -F '\t' '{print $2 "\t" $1}' "$x/long-short.tsv" > "$x/short-long.tsv"
printf 'we told our friends yesterday that that ship would arrive tomorrow .\t\n' | "$exe" "$x/long-short.tsv"
printf 'we told our friends yesterday that ship would arrive tomorrow .\t\n' | "$exe" "$x/short-long.tsv"
```
