# What happens if agreement is reconsidered at each column?

On development, [the two sets of continuations](../plan.md) often agree at the
first few positions. Choosing alignment offers by their longest agreement with
any outside literal offer raised correct **first** positions from 31,931 to
36,593 out of 128,540, but cost seven exact sixes. This is an exploratory
follow-up after that result. We have not yet compared the following column votes
on this restricted set or seen the full 2026 test.

The [paper's columns](../../../../../../symbols.md#1-similarity-by-column) give
a way to count how many possible next placements have been observed. The mere
presence of many offers beginning with the same spelling may explain the gain.
Check this directly, then try passing the evidence between the two sets as each
successive position becomes fixed.

## Repeated comparison

Use the original two sets of leading offers at each double tie. G contains the
co-leading symbolic alignment proposals with the returned X now spelled out. D
contains the co-leading literal proposals with a supporter outside all retained
training articles. Every offer is a whole sequence, through End or six. Two
different symbolic proposals in G can have the same spelling.

1. At position +1 take all pairs from G and D that agree. Count the matching
   pairs for each common prefix. For a prefix x, if g offers in G and d in D
   begin with x, there are `g × d` such pairs. This is an exact count of pairs.
   It does not make them independent observations.
2. Retain both sides of every prefix with the largest count. Extend to +2 and
   repeat within the surviving sets, comparing the **whole prefix** at every
   stage. Continue through +6 or stop with the last retained offers if no shared
   extension exists. Use zero padding from End as in the original column rule.
   No later position can revive a discarded offer.
3. Resolve remaining alignment choices by the same interval comparison Tie. On D
   use the earliest outside supporter. With no common first position preserve
   Tie and One respectively. Always write a whole observed proposal.

The main diagnostic is first-position recovery for this repeated comparison on G
against counting prefixes among G alone. Also show the converse decision on the
literal side. Keep every doubly tied prompt in the comparison. The original
longest agreement and the previous choices of One and Tie remain controls.
Include first positions through End and distinguish them from the six-real-token
task.

## Controls

- Count prefixes using just G or just the literal set. Try both the complete
  literal set A and D. Compare the established column choices on all suffix
  sites, all retained alignment sites, and the earlier restricted choice of
  leading proposals with and without Tie.
- Use the same common prefixes and count only the supporting G or D offers.
  Count only the first common column. Use all of A in place of D. Reverse the
  real words of the literal offers and restore their order for writing.
- Keep article signs, overlap screens, first active double tie per article,
  first versus later paragraphs and prompts with no common first position. Show
  the maximum depth reached as a description of the retained sets. Report paired
  gains and losses at the first position and at six, as well as two, three and
  through an earlier End. Check selected prompts with explicit pair enumeration.

There is no new decision here outside the double ties. These comparisons
diagnose the sensitivity to ordinary column support within this set. They do not
alter the earlier whole-vote experiment.
