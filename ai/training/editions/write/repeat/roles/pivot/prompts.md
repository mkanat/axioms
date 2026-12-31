# One different word before a repeated "you"

Write 12 short, natural instructions about modern situations. You will specify
changes to each one to obtain six different modern instructions. Check all six
readings carefully. Each instruction should naturally address one or more
people. Follow the [earlier wording rules](../../prompts.md) about direct
address, punctuation, lengths and using "you" exactly twice. In particular, use
at least **ten words** between occurrences and at least **six words** following
the second "you". Include **only one** finite present-tense verb after the
second "you", immediately following it. This same verb must have a distinct
older singular form. Use twelve different verbs, alphabetic words with American
spelling and a single final period.

This time supply seven tab-separated fields per line, without a heading.

1. Author code and two-digit number from 01 to 12.
2. Full original modern instruction. It must have this shape.

   You [identifying phrase], [request] P E [group] before you [verb and rest].

   Some rows use "after" instead of "before". In this sentence the second "you"
   is the subject of the verb. The listener performs the action.
3. The single word P as written. Check its position by the rules below.
4. A replacement Q for P. This changes the second "you" into the **object** of
   "before" or "after". Now the group does the action. The group should comprise
   several people who are placed before or after the listener in some order.
5. Another replacement R. On **odd** lines the listener performs the action just
   as with P. On **even** lines the group performs it just as with Q. P, Q and R
   must all differ.
6. Four extra words to insert immediately **before** "before" or "after" in all
   three versions, such as a description of the group. The meaning can be more
   specific. Who performs the action must stay clear and unchanged.
7. The older second-person singular form of the verb alone.

For example, a request could start with "check on", "check whether" and "check
for". Or use "ask about", "ask if" and "ask whether". "See to", "see whether"
and "see if" are another possibility. Pick natural alternatives and vary the
preceding verb. Within the twelve lines use at least three different words as P,
at least two different words as Q and at least six different combinations of P
and Q. Prefer unambiguous readings. Avoid any reference to second persons
elsewhere.

| Rows       | Group after E      | E                       | Before or after |
| ---------- | ------------------ | ----------------------- | --------------- |
| 01, 05, 09 | as specified below | the                     | before          |
| 02, 06, 10 | as specified below | the                     | after           |
| 03, 07, 11 | as specified below | my, our, these or those | after           |
| 04, 08, 12 | as specified below | my, our, these or those | before          |

In rows 01–04 use one word after E to name the group. In rows 05–08 use two
words, and in rows 09–12 use three words. Use at least three of "my", "our",
"these" and "those" across the six opportunities. The phrase between P and the
second "you" must have exactly three, four or five words, respectively. No
punctuation inside this phrase. The four-word insertion always goes **after**
this group's name and before "before" or "after".

Run the verifier from the repository root with the author code.

```sh
python3 -m ai.training.editions.write.repeat.roles.pivot.inputs code
```
