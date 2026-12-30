# Experimental snapshot format

This benchmark format covers consistent individual Entity decisions. It uses
little-endian integers, UTF-8, zero-based indices and no native pointers. The
first eight bytes are ASCII `SPACE001`. Next come 16 unsigned 64-bit byte
offsets. Section i starts at offset i and ends just before offset i+1. Offset 15
is the file size. Each section is an array of unsigned 32-bit integers except
section 1. The offsets into arrays count entries, including a final sentinel
equal to the total number of entries. The writer rejects arrays whose index
would overflow.

| Section | Entries                                                                                                              |
| ------- | -------------------------------------------------------------------------------------------------------------------- |
| 0       | Label byte offsets by Entity                                                                                         |
| 1       | Concatenated canonical UTF-8 bytes with up to three trailing padding bytes                                           |
| 2       | Open-addressing label index, Entity ID plus one, zero for an empty slot                                              |
| 3       | Decisions in input order, four integers each (subject, first, second, mask)                                          |
| 4       | Entity component ID per Entity                                                                                       |
| 5       | Offsets into section 6 by component                                                                                  |
| 6       | Decision numbers within each component, ascending                                                                    |
| 7       | Pair offsets by smaller Entity ID                                                                                    |
| 8       | Larger Entity IDs, sorted within each row                                                                            |
| 9       | Group numbers parallel to section 8                                                                                  |
| 10      | Arrow offsets by group                                                                                               |
| 11      | Destination group numbers in ascending order within each row                                                         |
| 12      | Largest reachable group number including self                                                                        |
| 13      | Optional offsets into section 14 by group                                                                            |
| 14      | Optional sorted strict successors. A row containing just 0 means use Graph Search. An empty row means no successors. |

Both optional sections have zero length in a search-only file. Group numbers
increase strictly along arrows. No strict successor can be group zero. Component
IDs connect decisions sharing an Entity, independently of the distance graph. A
decision mask is 1 for first, 2 for tie or 4 for second. An individual question
with all three possible answers gives 7.

For label lookup remove one trailing ASCII `[1]` from a raw sense label. For
each byte of the canonical name, starting with 2166136261, XOR the byte into the
current unsigned 32-bit value and multiply by 16777619 modulo 2^32 (FNV-1a).
Reduce modulo the length of section 2. On collisions compare the full bytes and
advance one slot, wrapping at the end.

A second variant, `SPACE002`, uses reverse depth-first finishing order for the
group numbers. Section 13 contains one inclusive upper endpoint per group and
section 14 is empty. Every group strictly above the source up to that endpoint
is a tree descendant and reachable. Above the endpoint, use the bound in section
12 and ordinary search. Only the Rust reader handles this variant in the
experiment.
