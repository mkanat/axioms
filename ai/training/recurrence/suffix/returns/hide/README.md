# Does the earlier Collection B help?

**Yes, after the opening and widths have been chosen.** On 231,001 test openings
with six tokens to write, enforcing B supplied 891 exact answers that hiding it
lost. Hiding B supplied 308 that enforcing it lost. Both methods still beat a
literal answer.

The [parent study](../../../README.md) aligns each opening as `X B … C`. X
starts the lead and can return later, B immediately follows X and C ends at the
cut. A [comparison with C alone](../README.md) changed the counting of possible
X widths as well as the earlier anchor. Here the [paired test](plan.md) changes
only one of those things.

## Same positions, different constraint

For each visible opening use the parent's lengths of X, B and C. At every
training appearance of C, count **each** legal donor width of X leaving room for
B. X can occupy one to five positions, must begin and end with letters, and must
contain an alphabetic Mass observed fewer than 100,000 times.

- **Exact** requires that the positions for B give the same Masses as in the
  visible opening.
- **Hidden** allows any Masses at those positions.

Both methods still use the same C, the same space for B, the same recipient
width and the same rules for transferring X. Each permitted donor width supplies
a vote whether or not X returns. A marked continuation must win the complete
vote at least twice, with ties resolved in training order. Otherwise use
[Whole](../../README.md). This reproduces the parent's Prefer rule on the Exact
side.

For example, in the [toy test](test_hide.py), `weeping willow is near`
contributes two possible starting Collections before `the old town`. With two
positions reserved for B, each of `weeping` and `weeping willow` has room.
Requiring `is near` for B leaves only the latter.

The opening screen and width choices already used B. These results measure the
value of **requiring its spellings again at voting time**. See the
[unrestricted test](../../open/README.md) for leaving B out of the entire return
search.

## Results

Next and Full include any early End. Six requires the exact next six real
tokens. Switch counts include only these longer references. In the following
table, a switch means a marked winner supplied the reply, even if its spelling
happened to agree with Whole.

| Split and rule       |    Next |    Full |     Six | Switches |
| -------------------- | ------: | ------: | ------: | -------: |
| Development openings | 274,823 | 274,823 | 234,165 |          |
| Whole                | 122,882 |  43,085 |  22,592 |        0 |
| Hidden               | 123,991 |  44,879 |  24,141 |   12,617 |
| Exact                | 124,440 |  45,417 |  24,666 |   17,807 |
| Test openings        | 271,011 | 271,011 | 231,001 |          |
| Whole                | 121,209 |  42,605 |  22,500 |        0 |
| Hidden               | 122,267 |  44,376 |  23,994 |   12,024 |
| Exact                | 122,758 |  44,961 |  24,577 |   17,462 |

Hiding B enlarged the training pool on 230,563 of those 231,001 test openings.
More witnesses did not translate into more marked winners. Of 15,976 different
final replies, neither matched the source in 14,777 cases. Earlier spellings
mattered both to choosing when to return X and to choosing how the rest of the
reply went.

| Six ahead                  | Openings | Different replies | Only Exact right | Only Hidden right |
| -------------------------- | -------: | ----------------: | ---------------: | ----------------: |
| Development                |  234,165 |            16,177 |              847 |               322 |
| Test                       |  231,001 |            15,976 |              891 |               308 |
| Test after overlap screen  |  213,122 |            15,014 |              772 |               218 |
| Test, single Mass X        |   76,323 |             5,160 |              519 |               148 |
| Test, longer X             |  154,678 |            10,816 |              372 |               160 |
| Test, only Exact switches  |    9,982 |             9,912 |              596 |               225 |
| Test, only Hidden switches |    4,544 |             4,537 |              120 |                34 |
| Test, both switch          |    7,480 |             1,527 |              175 |                49 |

The last three rows compare the actual outputs, including Whole when the other
rule declines. Counting only when a writer acts would miss cases where keeping
Whole works better. If both methods always take their raw winners, including
unmarked or single-vote ones, they disagree on 124,543 test cuts. Exact alone is
right 4,605 times and Hidden alone 810 times. Cuts can share nearly all their
context on one page.

## Reproduce

First build the [parent](../../../README.md) and [literal](../../README.md)
results. The [scanner](vote.cpp) starts from the positions of C. Restoring B
must reproduce the independently built parent table on every cut, including
site, page and return counts, the winning vote count, ties, earliest witness and
complete reply. This check passed on all 274,823 development and 271,011 test
openings.

A [second check](check.cpp) reuses the same C positions and alphabetic flags but
searches for returns and counts the Hidden votes afresh. It puts literal and
marked replies in one tally per combination of C, required space for B and
recipient width. Every reported ballot matched on all 107,447 development and
105,950 test combinations.

```sh
python3 -m unittest ai.training.recurrence.suffix.returns.hide.test_hide
sha256sum -c ai/training/recurrence/suffix/returns/hide/before.sha256
out=tmp/symbols/recurrence/suffix/returns/hide
mkdir -p "$out"
g++ -O3 -std=c++20 ai/training/recurrence/suffix/returns/hide/check.cpp -o "$out/check"
for split in dev test
do
    python3 -m ai.training.recurrence.suffix.returns.hide.write "$split"
    python3 -m ai.training.recurrence.suffix.returns.hide.score "$split" > "$out/$split.score"
    "$out/check" tmp/symbols/encyclopedia/index tmp/symbols/recurrence/encyclopedia "$out/$split"
done
sha256sum -c ai/training/recurrence/suffix/returns/hide/results.sha256
```
