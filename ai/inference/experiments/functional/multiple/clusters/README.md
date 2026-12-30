# Different functions for pairs of learned groups

In four of the [24 blind tests](blind.csv) we found two groups of Entities and a
different linear rule for each of the three kinds of pair. Each description took
**116 bytes** for 294,528 ranks. It reproduced every rank without storing any
exceptions.

Learning the groups and letting one kind of formula use different parameters in
each region accounted for most of the saving on the blind tests. Letting the
program also choose the kind of formula independently for each region had a
larger effect on examples constructed to exercise that ability.

## Finding regions

Number the Entities starting at zero. The [program](clusters.cpp) reads only the
list of ranks in pair order and its header. Work with the rank minus one, a
number from 0 through 15. Give every Entity zero at its unused self position.

1. Describe each Entity by the 128 values it has with the same evenly spaced
   sample of Entities. For fewer than 128 Entities this repeats some columns.
2. For one search, count how often two descriptions disagree. For another, sum
   the squares of their differences.
3. Start with a randomly selected description. Choose further centers with
   probability proportional to the square of the number of disagreements with
   the closest center in the first search, or the sum of squared differences in
   the second. If all these distances vanish, stop adding centers.
4. Assign each Entity to its nearest center. In each group recompute each
   coordinate of the center from the most frequent value or rounded mean,
   respectively. Reassign the Entities. Stop after convergence or five updates.
   Try 2, 4, 16 and 64 centers, with fixed pseudorandom seeds.
5. Make one region for each unordered pair of groups, including a group with
   itself. Ignore empty regions. For example, one group might contain Entities
   2, 9 and 80, another 1 and 6. Their region consists of the six pairs joining
   the two groups, scattered through the original list.

Each Entity needs just one group number. At two groups this takes one bit per
Entity even though each Entity participates in hundreds or thousands of pairs.
Within a region, use the lower group number for the row and the higher group
number for the column. Within a single group use the smaller Entity number as
the row. Visit rows, then columns, in ascending Entity order.

## Finding a function for each region

We try four kinds of function.

- **Constant** uses the most frequent value in the region.
- **Sum** assigns a four-bit number to each row and another to each column. Add
  them and keep the remainder after division by 16.
- **Exclusive OR** combines the row and column numbers by comparing their four
  bits and setting one bit wherever they differ.
- **Linear** uses the smaller and larger original Entity numbers $a<b$,
  regardless of which one is the row. Calculate $pa+qb+c$ modulo 16. Try all 256
  pairs of coefficients $p,q$ from 0 through 15. For each pair choose the most
  frequent remainder of the target minus $pa+qb$ as $c$. Pick the most accurate
  triple over a sample of up to 64 pairs drawn with replacement.

For Sum we start with the first row of the region as the column numbers.
Subtract the column numbers from the observed entries of each row modulo 16.
Choose the most frequent result as the row number. Repeat in the opposite
direction to refine the column numbers, then update rows once more. Each update
samples up to 11 evenly spaced positions along the opposite axis, omitting self
comparisons. For Exclusive OR use the same procedure with exclusive OR in place
of subtraction.

Compute the error at every pair as the actual value minus the prediction,
modulo 16. Store a zero-error tag if all are correct. Otherwise try packing two
errors per byte, compressing the unpacked errors with Zstandard level 2, or
compressing the packed errors with the same compressor. Store whichever takes
the fewest bytes, including its tag and a four-byte length if compressed. We
select rules by the size of this entire description. A function can make many
errors yet give a short description when the errors repeat.

## Comparisons

For each partition, store the results of using each of the four families across
all the regions. Also store the results of independently choosing the smallest
complete description per region. This fifth candidate costs an extra byte per
occupied region to specify its function. Each region has its own parameters and
correction stream even when all regions use the same family. We also try the
five choices without any partition. All 45 byte arrays per input are read back
and compared against every original pair.

The common eight-byte header contains a four-byte code, a two-byte Entity count,
a group count and a family code. Group numbers use the indicated fixed bit width
and are packed together. A constant takes one byte, a linear formula three. Sum
and Exclusive OR store two parameters per byte, rounded up per region. Every
region has a one-byte error tag. The size comparison excludes the shared program
and temporary arrays.

The [summary](summary.py) reports bytes for the following alternatives.

| Column       | Allowed representations                                                      |
| ------------ | ---------------------------------------------------------------------------- |
| `packed`     | The original four-bit SR01 file including its ten-byte header                |
| `baseline`   | The smaller of packed and the four global functions with corrections         |
| `one_family` | All baseline options and learned groups using the same family in all regions |
| `mixed`      | Learn the family per region, including all selection bytes                   |
| `final`      | The smaller of `one_family` and `mixed`                                      |

The remaining columns describe the selected archive. The last four count the
regions using each function. A packed result has zeros in these fields.

| Input                 |  Baseline | One family |     Final |
| --------------------- | --------: | ---------: | --------: |
| Blind u107            |     9,067 |        116 |       116 |
| Blind u109            |    59,683 |     37,028 |    34,374 |
| Graph                 | 3,415,822 |  2,306,158 | 2,298,767 |
| Word vectors          | 7,415,675 |  6,453,086 | 6,453,086 |
| Mixed word list       |    97,855 |     79,382 |    78,891 |
| Handwritten digits    | 5,252,138 |  3,585,013 | 3,544,666 |
| Votes                 |    35,432 |     26,880 |    26,465 |
| Interleaved control 0 |    15,806 |      3,874 |       614 |

On the [17 original lists](panel.csv), fitting local parameters improved on the
global baseline nine times. Allowing different families gave further savings on
four lists, at most 1.55%. The clustering step also changes the order in which
errors reach the compressor. Its savings include both this effect and the local
parameters. Other specialized methods in the [original studies](../../) still
beat these sizes on both original word lists.

We froze the search before running the [blind inputs](../). Twelve of 24
improved with grouping. Six benefited further from switching families, by up to
7.17%. On u104, u107, u111 and u114 the 116 bytes break down as eight header
bytes, 96 for 768 group labels, nine for three linear formulas, and three
zero-error tags. These are outcomes on particular tests. A zero-error formula
does not establish that the program recovered the original generator.

## Testing interleaved groups

We also [constructed](control.py) ten cases with four equally sized groups
interleaved by shuffling the Entity numbers. Between different groups, use a
constant for each pair of groups. Within one group use the sum of hidden
four-bit numbers, in a second use exclusive OR, in a third use a linear function
of the original Entity numbers and in the fourth use a constant. These examples
were designed around the available functions. The fitting program received only
the ranks.

All [ten runs](controls.csv) recovered four groups and used all four families.
Each result had eight header bytes, 192 for group labels, ten family choices,
394 parameter bytes and ten zero-error tags. All 294,528 ranks came back
exactly. Using one family with the same set of partition choices took 3,780 to
4,246 bytes.

## Reproduction

Prepare the [original panel](../../panel/) and the [blind cases](../). From the
repository root with Bash, GCC, Zstandard 1.6.0 and Python 3.12 or later, run
the following commands.

```sh
set -eo pipefail
export LC_ALL=C
d=ai/inference/experiments/functional/multiple/clusters
out=tmp/fc-clusters
mkdir -p "$out"
g++ -O3 -march=native -std=c++20 -Wall -Wextra "$d/clusters.cpp" -lzstd -o "$out/clusters"
python3 "$d/control.py" "$out"
"$out/clusters" "$out"/control-*.bin | python3 "$d/summary.py" > "$out/controls.csv"
"$out/clusters" tmp/fc-panel/*.bin tmp/word-ranks/ranks.bin tmp/semantic-ranks/ranks.bin | python3 "$d/summary.py" > "$out/panel.csv"
"$out/clusters" tmp/fc-multi/blind/*.bin | python3 "$d/summary.py" > "$out/blind.csv"
for name in panel controls blind; do
    diff "$d/$name.csv" "$out/$name.csv"
done
```

For an individual file, pass the path to the compiled program. It accepts the
four-bit SR01 format with rank cap 16 and 120 through 6,119 Entities. The
current implementation builds the full symmetric table in memory and performs
multiple passes over its entries. It is a sequential archive experiment with
quadratic working memory.
