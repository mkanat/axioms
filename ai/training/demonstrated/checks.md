# Controls for the demonstrated associations

Read [the findings](README.md) and [the procedure](methods.md) first. D denotes
direct English references. I denotes indirect references shared through at least
two languages and lacking a direct link.

## How much evidence was needed?

Of 98,475 demonstrations, 98,441 differ after case folding. In 56,913 only one
side of the minimal change is occupied. The single word `that` accounts for
54,157 of those. We work from the remaining 41,528 pairs with both sides
present. They supply 10,722 distinct associations of any length, including 1,565
eligible lexical changes. After one and two learned passes the lexical counts
rise to 1,889 and 1,996.

Draw the given number of links from all 98,475, leaving positions in ordinary
text unchanged. Entries are exact recoveries averaged over five draws, or the
one run with all links. The marked columns compare the initial inventory with
two learned passes. Movements use the five observations on new crossings.

|  Links | Marked D / 1,394 |  Marked I / 5,068 | Movement D / 170 | Movement I / 127 |
| -----: | ---------------: | ----------------: | ---------------: | ---------------: |
|    100 |    200.8 → 200.8 |       46.4 → 46.4 |              9.0 |              1.6 |
|  1,000 |    600.2 → 605.6 |     301.4 → 304.6 |             69.8 |             11.2 |
| 10,000 |    879.0 → 890.4 | 1,020.0 → 1,083.4 |            103.4 |             29.6 |
| 50,000 |    967.4 → 980.4 | 1,620.6 → 1,673.4 |            116.2 |             41.4 |
| 98,475 |      997 → 1,007 |     1,880 → 1,911 |              115 |               44 |

With 100 links the marked D count ranged from 32 to 358, representing only 3.2
different correct exchanges on average. At full size the corresponding count of
different exchanges was 136. A few frequent changes can make a small sample look
effective.

## Which part of the position check helped?

Hold the two-pass proposals fixed. The broader marked panel allows apostrophes,
related spelling and shared words.

| Preference                                       | Lexical D / 1,394 | Lexical I / 5,068 | Broader D / 7,600 | Broader I / 12,192 |
| ------------------------------------------------ | ----------------: | ----------------: | ----------------: | -----------------: |
| Earlier pass and support                         |               993 |             1,544 |             6,293 |              3,297 |
| More occurrences in English                      |               500 |             1,232 |             3,238 |              2,362 |
| Matching letters at the same positions           |               802 |             1,311 |             5,660 |              2,495 |
| Reverse left and right                           |               741 |             1,371 |             4,572 |              2,746 |
| Ignore order                                     |             1,004 |             1,882 |             6,227 |              3,845 |
| Individual signed positions                      |             1,004 |             1,773 |             6,282 |              3,682 |
| One joint witness                                |             1,007 |             1,881 |             6,286 |              3,834 |
| Joint, then individual                           |             1,007 |             1,911 |             6,241 |              3,875 |
| Positions only to break ties in pass and support |               997 |             1,598 |             6,300 |              3,384 |

Reversing the signs was harmful. Dropping them had a smaller effect. The
position check helped I more than D. In the broader D panel, ranking positions
first actually lost 52 recoveries against the two-pass support rule. With no
recursive passes, the position rule recovered 6,315 D and 3,827 I.

Among lexical queries, 149 D and 745 I had proposals but no literal joint
witness for any proposal. Trying a learned alternative for **one neighboring
origin** after the individual position check changed only 2 and 28 decisions
respectively. It lost one D and gained one I on balance. Five reassignments of
the alternative origins gave 1,911–1,915 correct overall under I, including the
result of 1,912 with genuine origins. There is little evidence for this use of
the learned correspondences.

## What repeats across components?

The main two-pass rule offered a lexical replacement in 1,230 D and 3,677 I
directions. Its inventory contained the reference in 1,110 D and 2,588 I. It
fixed 14 and 35 misses from pass zero and lost four successes in each panel.
Under D all 14 new successes came from pass one. Under I six new successes used
a second pass, five of those involving one exchange.

| Lexical references                                        | D total | D pass zero | D two passes | I total | I pass zero | I two passes |
| --------------------------------------------------------- | ------: | ----------: | -----------: | ------: | ----------: | -----------: |
| Remove ten most frequent changes                          |     774 |         381 |          392 |   4,240 |       1,357 |        1,389 |
| Exchange unseen between both immediate neighbors          |     676 |         302 |          312 |   4,562 |       1,458 |        1,489 |
| Desired interval unseen between both neighbors in English |     239 |          74 |           72 |   1,212 |         223 |          224 |
| Both rows by CK                                           |     838 |         729 |          730 |   1,732 |         780 |          793 |
| Neither row by CK                                         |     430 |         212 |          215 |   2,058 |         698 |          708 |
| Different known owners other than CK                      |     138 |          53 |           54 |     740 |         265 |          273 |
| Different owners plus strict template and ID checks       |     102 |          34 |           35 |     642 |         212 |          218 |

The rows overlap. Giving each component equal weight yields 74.15% D and 38.58%
I with two passes. Giving each distinct lexical exchange equal weight gives
39.52% and 18.96%. Many different components repeat the same exchange.

Removing CK also from training leaves 16,275 links and 1,037,744 English rows.
On references with neither row by CK, this changes the two-pass totals to 197 D
and 689 I. With no such training exclusion, the
[unlinked frames](../rephrase/exchanges.py) alone yield 196 D and 803 I on these
references.

## Does a correspondence justify a cut?

With full training evidence, two learned passes yielded 1,007 D and 1,911 I.
Using the same widths at the wrong end gave 999 and 1,887. Permuting shorter
associations five ways gave ranges of 997–998 and 1,880–1,881. Allowing
**every** cut for one pass gave 1,000 and 1,907. Repeating the learned rule to
pass eight gave 1,009 and 1,925. The inventory grew much faster than exact
recoveries.

With all direct lexical demonstrations removed simultaneously, we can count
proposals and check them against the 1,565 removed exchanges. The stricter
exclusion removes additional links connected by English ID, leaving 89,823
nonidentical demonstrations instead of 92,849.

| Procedure                  | Proposed | Corroborated | Proposed after stricter exclusion | Corroborated after stricter exclusion |
| -------------------------- | -------: | -----------: | --------------------------------: | ------------------------------------: |
| One learned pass           |      375 |          177 |                               217 |                                    68 |
| Two learned passes         |      475 |          202 |                               273 |                                    81 |
| Shared Mass                |      821 |          236 |                               628 |                                   120 |
| Pool both independent runs |    1,042 |          289 |                               756 |                                   141 |
| Allow reciprocal use       |    1,182 |          294 |                               858 |                                   146 |
| Try every cut once         |   10,476 |          320 |                             8,873 |                                   166 |

At an equal budget of 273 proposals after the stricter exclusion, the mean
numbers corroborated under uniform resolution of final ties are 81 for two
learned passes, 63 for shared Mass and 22.36 for unrestricted cuts. The actual
ties permit 29–109 for shared Mass and 18–27 for unrestricted cuts. A claim of
superiority over shared Mass would depend on tie handling. Of the 30 two-pass
proposals with at least two wider sources, 16 have corroboration.

Here is transfer from that stricter exclusion to the marked lexical **test**
references. Count uses only retained links. Positions also uses every unlinked
English training row, including rows whose links were withheld. Where extra
origins come from text, both columns use the text for that step.

| Procedure                                                | D count | D positions | I count | I positions |
| -------------------------------------------------------- | ------: | ----------: | ------: | ----------: |
| One learned pass                                         |     287 |         306 |     727 |         830 |
| Two learned passes                                       |     448 |         594 |     773 |         885 |
| Two, omitting apostrophes from the supplying differences |     277 |         296 |     572 |         584 |
| Two, adding proposals with a common third interval       |     449 |         596 |     780 |         906 |
| Two, allowing origins from repeated unlinked frames      |     561 |         723 |     915 |       1,106 |
| Same with reassigned extra origins                       |     448 |         600 |     771 |         878 |
| Shared Mass                                              |     492 |         683 |     716 |         992 |
| Pool independent runs                                    |     552 |         717 |     812 |       1,074 |
| Allow reciprocal use                                     |     565 |         723 |     976 |       1,133 |
| Reciprocal use, keeping old support on shared proposals  |     552 |         717 |     811 |       1,082 |
| Reciprocal use, excluding new proposals                  |     565 |         724 |     977 |       1,125 |

Two lessons qualify the apparent gain. Of 288 D successes using a second learned
pass, 231 involve the same exchange. Removing the ten most frequent changes
reduces the difference between one and two passes with positions to 125 versus
136 of 774. And for reciprocal use, most of the improvement on I comes from
changed **support for already proposed alternatives**. Just adding the new
proposals moves 1,074 to 1,082.

## Movement controls

All 1,898 distinct demonstrated movements were also recoverable by finding
complete pairs of training rows in opposite orders. The latter search produced
5,970 observations with 639 possible movers, versus 173 movers for the
demonstrations. Restricting the unlinked observations to those same 173 words
gave 77/170 D and 41/127 I new crossings. Requiring an exact previously observed
crossing could recover none of these by design.

| New crossing screen                              | D total | D given | D unlinked | I total | I given | I unlinked |
| ------------------------------------------------ | ------: | ------: | ---------: | ------: | ------: | ---------: |
| All                                              |     170 |     115 |         81 |     127 |      44 |         46 |
| Cross at least two words                         |     164 |     113 |         79 |      95 |      36 |         39 |
| Omit three most observed movers                  |      96 |      62 |         43 |     125 |      42 |         44 |
| Both outside neighbors together unseen for mover |      34 |      14 |         11 |      54 |       8 |          7 |
| No CK reference                                  |      20 |      10 |         10 |      58 |      16 |         18 |
| Also remove CK from training                     |      20 |      12 |         10 |      58 |       6 |         18 |

The 115 successes in the first D row represented 60 different order changes,
with at most four successes for any one. Requiring the three new adjacencies to
take priority over pattern agreement gave 110 D and 48 I.

### Follow-up after the test

An audit identified a built-in disadvantage for the larger inventory. A known
crossing takes priority in the fixed rule, but eligibility for a **new**
crossing makes any such choice wrong. With supplied links there were 22 D and 11
I opportunities to copy. With unlinked text there were 71 D and 35 I. The
[follow-up](sensitivity.py) leaves all candidates in play and removes only this
first priority. These are exploratory comparisons on the same rows.

| Without priority for copying                                 | D given | D unlinked | I given | I unlinked |
| ------------------------------------------------------------ | ------: | ---------: | ------: | ---------: |
| All reachable, 748 D and 221 I                               |     647 |        637 |     123 |        141 |
| New, 170 D and 127 I                                         |     130 |        126 |      47 |         52 |
| New, two outer positions and tie rules                       |     130 |        123 |      50 |         62 |
| New, five positions with no evidence counts to resolve ties  |     115 |        108 |      39 |         47 |
| New, five positions in reverse order                         |      36 |         23 |      18 |         19 |
| New with no copy option from either inventory, 99 D and 92 I |      75 |         81 |      34 |         46 |

Even if we give no preference to copying, the two outer positions account for
much of the result. Which inventory does better depends on the selection of
references. A broader test would need new sources without any prior guarantee
that someone had found an alternate order.

### Does the copying effect recur across components?

We then [rotated the eight original training buckets](rotation.md), using each
bucket as direct references once and the other seven for observations. This is a
retrospective check on data used while designing the study. All 98,475 direct
training links entered one reference bucket. Across 164,748 source IDs with a
different English alternative, 5,914 had a reachable movement. Of these, 1,419
had only new crossings.

The entries give exact recoveries and the range of success rates across the
eight buckets. “Given” uses direct links and “Unlinked” finds every whole-row
pair in opposite orders. The first row retains the preference for copying. All
remaining rows omit it.

| Same 1,419 new crossings                           |          Given |       Unlinked |
| -------------------------------------------------- | -------------: | -------------: |
| Original rule                                      |   936 (60–72%) |   767 (48–60%) |
| Five observations                                  | 1,023 (67–77%) | 1,013 (66–78%) |
| Two outer positions and tie counts                 | 1,073 (73–80%) | 1,031 (67–77%) |
| Five observations without evidence counts for ties |   910 (59–69%) |   883 (59–67%) |
| Reverse the five positions                         |   270 (14–24%) |    188 (9–17%) |

The unlinked inventory offered a distracting known crossing 432 times. The
supplied links offered one 176 times. Dropping the preference for copying
improved both rules in all eight buckets. With the original rule, supplied links
led in all eight. With that preference removed, supplied links led in three
buckets, tied in one and trailed in four.

Which positions matter depends on what is already familiar. On 1,102 sources at
least one valid movement had its mover and both outside words previously
observed together in an unlinked movement. The two outside positions with tie
counts recovered 1,006 with supplied links and 1,001 without them. On the
remaining 317 the same comparison gave just 67 and 30. Including the inner edges
and width raised these last counts to 106 and 94. This division uses the
reference for diagnosis. A writer facing a new prompt does not know the right
movement in advance.

With all five observations and no preference for copying, the totals including
familiar crossings were 5,102 and 5,084 of 5,914. On the 215 new crossings
outside CK, the totals were 137 and 144. Removing CK also from the evidence gave
128 and 140.

## Reproduce

Use Python 3.12 or later from the repository root. Follow
[the corpus instructions](../corpus/tatoeba.md) for the matching export. The
first four preparation commands are shared with other English experiments and
can be skipped when those outputs already exist.

```sh
unset REPHRASE_TRAIN
python3 -m ai.training.corpus.tatoeba
python3 -m ai.training.utterances.observe --build
python3 -m ai.training.utterances.observe --build --without-ck
python3 -m ai.training.rephrase.exchanges

python3 -m unittest discover -s ai/training/demonstrated
python3 -m ai.training.demonstrated.motion --build
out=tmp/symbols/demonstrated
for task in study checks reciprocal withheld transfer sensitivity
do
    python3 -m "ai.training.demonstrated.$task" test > "$out/$task-test.log"
done
python3 -m ai.training.demonstrated.rotation > "$out/rotation.log"
python3 -m ai.training.demonstrated.review prepare
python3 -m ai.training.demonstrated.review report > "$out/reading-results.log"
sha256sum -c ai/training/demonstrated/results.sha256
```

Use `dev` in place of `test` for the development comparison. The test commands
use under 1.2 GiB each on our run, excluding shared preparation. The
[manifest](results.sha256) covers generated logs, tables, per-utterance movement
records, novel exchange traces, the reading assignment and
[recorded judgments](judgments.tsv). For each of 689 displays the latter gives
the first 16 hexadecimal digits of SHA-256 of the two tab-separated folded
texts, then the two grades. Eight independent sessions of the same AI model each
read one batch of 172 or 173 pairs. Each display went to two sessions. The
report reuses their recorded answers. Fresh readers may grade differently. The
logs and tables matched byte for byte under Python 3.12 and 3.14. An independent
enumeration of both movement panels and a separate scan of English rows for the
marked tests also reproduced both eligibility counts and all six lexical
pass-zero through pass-two totals.

To inspect the two examples or print the five corroborated exchanges unique to
reciprocal use under the strict exclusion, run the following commands.

```sh
python3 -m ai.training.demonstrated.trace --training full --method linked --pair fancy like
python3 -m ai.training.demonstrated.trace --pair mad crazy
python3 -m ai.training.demonstrated.trace
```
