# Plan before constructing any of the new sentences

The earlier constructor keeps every adjacent pair of Masses from training. It
can never reproduce a new adjacency. The goal here is to test that specific gap
in the paper's proposal for learning more Mobility from existing Mobility.

[Selection](panel.py) fixed 64 independent sets of three words. Each yields a
novel pair and a matched pair. The constructor sees only the alphabetically
ordered request. Both assignments are possible. Retain all requests including
failures and abstentions. The two input digests are

- panel `ae424bd5248834282b4dc2637c092503ef2db2b73e0186a190629db1105fab68`
- requests `6500bc821551c623c00fc92b56489f0473a5bef38254bcab7e23a17bc70d0f7a`.

The source criterion is adjacent words in a held-out sentence. This gives a
natural use for comparison and an order to recover. It leaves the relation
ambiguous in some cases. Two readers independently flag clear relationships
before seeing outputs. Score relationship preservation on their intersection.

Compare these rules on the same requests.

1. Earlier single-origin Mass alignment.
2. Earlier inner Mass interval exchange.
3. Join a row ending its retained portion in `x` to one beginning its retained
   portion with `y`. Their immediate discarded neighbors are `p` and `q`, so
   `x p` and `q y` are observed. Require four distinct words.
4. Same, requiring `q p` somewhere in a row containing neither requested word.
   This gives two position agreements between the rows, one for each change.
5. Take such a `q p` row and replace the two middle words with `x y`, requiring
   observed adjacency to each retained neighboring word.

Score the last three by the smaller of the immediate Mobility overlaps of `x`
with `q` and `p` with `y`, then the larger. Highest output hash wins ties as
before. Test orientation separately by comparing the counts of available `q,p`
pairs, the counts with `q p` evidence, and the fraction with evidence. Split
tied decisions evenly. Measure coverage, relation, coherence and novelty
separately. Compare group totals, including failures, and distinguish changes in
candidate availability. Use strict independent blind judgments for coherence and
separate judgments for the relationship to the natural use. Accept only when
both judges pass the output on that criterion. No labels go to the generator.

## Follow-up after the first results

The first sample favored the count of available pairs as a way to recover
orientation. Local agreement often succeeded while the rest of the sentence
failed. This second study is an exploratory response to those results.

[Selection](follow.py) finds 278 disjoint further pairs, absent from every
training row. Exclude all Masses from previous requests, all previous reference
rows and rows with the same word sets as the earlier quality controls. Sort by
the hash of the source record and retain the first use of each word and row.
Measure direction on the full 278, separately for Brown and Books. The first 80
go to the constructor and fresh blind judges. The two new digests before
construction are

- pool `79535b833534bc9b1fda8701ef10bb12db5eda63aeaae8ad1d29e121f51ec035`
- requests `07387e9fcb14c665b90f74dbb6b06fac78ace45a654d5182c14d1e93e147d5e3`.

Use exactly the previous rule 3 proposals, the same two orderings, constraints
and final tie breakers. Compare four ways to choose.

1. Previous rule 3 without any change.
2. First prefer the direction with more available `p,q` pairs.
3. Prefer that direction, then check both requested words across the join. For
   each word, what fraction of the signed offsets to the opposite retained side
   are attested by other training rows? Include Start on the left and the
   terminal mark on the right. Ignore the one unknown link itself. Compare the
   weaker fraction first and the stronger second.
4. Prefer that direction, then count how far the two donor rows agree by exact
   Mass immediately outside the proposed `x y` on each side. Compare the shorter
   matching run first and longer run second.

Use the same judgment criteria with new agents and count abstentions as
failures. Measure gains and losses against rule 1 on the same requests.

## A two-word Collection in one position

The order test gave 204/278, but stronger cross-join support did not make the
constructions reliably better. Use positions 81–160 of that same shuffled pool
for fresh construction tests. Their aggregate directional performance
contributed to the earlier analysis. Keep this exploratory. The request digest
before construction is
`385b27bc358b423757b5c997df512253d1e3fa3bf169afee672abab5298d6da3`.

Try an independent experiment suggested by treating `x y` as a Collection. Use
the leftward Mobility of `x` and rightward Mobility of `y` for the Collection's
outer Mobility. Find complete rows `A h D` and replace the one internal Mass `h`
with the Collection. Exclude both requested words from the row, require an
observed immediate neighbor on both sides, and keep the same length,
distinctness and novelty filters. Prefer the order with more available neighbors
as above. Compare four choices of frame.

1. An arbitrary allowed frame by output hash.
2. Maximum overlap of immediate outer Mobility with that of `h`.
3. Maximum fraction of observed signed offsets to `A` from `x` and to `D` from
   `y`, starting at distance one. Break ties by rule 2.
4. Maximum fraction in a single observed run outwards on each side. Break ties
   by rule 2.

Include Start and the terminal mark, compare weaker fractions first and stronger
second and break residual ties by output hash. Also run the original direct join
as a comparison. Use fresh judgments as above.

## Length and location controls

Both stronger Collection rules produced much shorter outputs on average. Test
them on positions 161–278, the remainder of the pool. The request digest before
construction is
`a170f90009bd60288d69616667a2abad62fccd3663105817fe2b39a3e2886cc2`.

For each of the signed-column and contiguous-run choices compare

- the original arbitrary eligible frame,
- the highest-hash eligible output with the same requested order and length,
- the highest-hash eligible output also matching the two words' absolute
  positions and the terminal mark.

Allow the control to return the same output as the method. All seven choices
share the proposal filters. Report paired changes for coherence and for the
intersection with relation. Use new readers and the same questions as above.
