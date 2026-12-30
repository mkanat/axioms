# Similarity from Symbols

Max Kanat-Alexander

December 2026

## Abstract

In [Inference from Similarity](inference.md) we went over how to infer
Similarity answers from pre-existing Similarity answers. However, to do that, we
have to somehow generate those Similarity answers.

This paper goes over two questions:

1. What are the aspects of any system of symbols that we need to infer in order
   to be able to coherently use those symbols (to reason with them, to write
   them coherently, etc.)?
2. How would we analyze existing symbols to determine that information?

## Part I: Mass, Meaning, and Mobility

### The Anatomy of Symbols

We start off by borrowing a concept from Hubbard, [insert citation year]. We use
this concept because it works for our purposes in understanding and using
symbols.

A symbol has three components, which we will define specifically in this way for
this paper:

1. **Mass**: The perceivable part of the symbol itself. In the case of a word,
   the actual written letters and form of the word.
2. **Meaning**: The concept the symbol represents. A single Mass can have
   multiple Meanings. The word "elephant" is not an actual elephant, but it does
   represent the concept of an elephant.
3. **Mobility**: What positions the symbol is allowed to occupy and how it is
   allowed to move between those positions. The word "run" cannot be in every
   position in a sentence.

### Similarity of Masses

Masses themselves can have Similarities. For example, we could know that "`A` is
more similar to `a` than it is to `B`." This is perhaps interesting in
algorithms that do things like detect misspellings, where you could have
alphabetical distance, keyboard distance, etc. between letters represented as
Similarity relationships between the _mass_ of symbols. You could do it with
full words, too: `hat` is more similar to `bat` than to `bar`, purely in terms
of spelling. That's just mass.

### Similarity of Meaning

This is the simplest form of Similarity to reason about:

- `cat` is more like `kitten` than `dog`.
- `young` is more like `kitten` than `cat`.

And so forth. All the word examples in [Inference from Similarity](inference.md)
were about Similarity of Meaning.

One could theoretically start off by trying to take every definition in a good
dictionary (like the Oxford English Dictionary) and produce the minimum
Similarity decisions (per [Inference from Similarity](inference.md)) required to
force the universe of decisions.

However, one would eventually run into the fact that dialects exist, words can
have many meanings, etc. For example, a dictionary may say that "twitch" means
"a small, sudden movement of the human body, often involuntary." It is unlikely
to say that "Twitch" means "a website where people can watch other people do
things." However, that is probably (as of this writing) the most common meaning
of the word Twitch (with a capital T) in the world. This problem is
expansive---words could have many, many more meanings than are in any standard
dictionary.

Thus, there must be some way to infer the actual _used_ Meanings of symbols,
without simply relying on a dictionary. Also, it would be quite arduous to get
humans to manually write out all the Similarity relationships needed to force
all the relationships in any serious dictionary.

### Similarity of Mobility

This is where it starts to get interesting. For example, consider the sentence:

"The _____ ran."

There are numerous words you _could_ put there, and still produce a logical
sentence: man, dog, cat, horse, robot, etc. There are words that would fit
_grammatically_ but which would not make a _logical_ sentence: forest, rock,
house, book, etc. And there are words you can't put there at all, grammatically:
blue, the, pretty, around, etc.

We know, because we have an education in grammar, that there is something called
a "noun" that needs to go there. We know that a "noun" is "a person, place, or
thing." That's basic elementary-school education.

Now, we could possibly deduce that something is "a noun" through Similarity of
Meaning. "`house` is more like `animal` than `walk`," and so forth. Maybe that
would get us somewhere. However, it seems very unlikely that it would allow us
to infer the rules for how to actually _construct_ a sentence.

But what if we didn't know that? What if we just had a language to look at, and
we didn't know how to speak it, but we needed to figure out how to write
sentences anyway? After all, that's what any AI model is doing when it tries to
"learn" a language. It needs to pick up the _pattern_ of the language, somehow,
not just a set of concepts for what words mean.

How might we do that? Well, what if instead we considered the _Mobility_ of
words? What positions are they allowed to occupy? How are those positions
allowed to change?

Consider the following:

| Sentence             | dog | truck | blue | quickly | ran |
| -------------------- | --- | ----- | ---- | ------- | --- |
| The ___ disappeared. | ✓   | ✓     |      |         |     |
| I saw a ___.         | ✓   | ✓     |      |         |     |
| A ___ truck.         |     |       | ✓    |         |     |
| He ran ___.          |     |       |      | ✓       |     |
| The dog ___ away.    |     |       |      |         | ✓   |

We could use that table to ask an interesting question: Is the Mobility of "dog"
more similar to the Mobility of "truck" or "ran"? Without knowing anything about
grammar, we can see obviously that "dog" is somehow more similar to "truck."

### The Intersection of Meaning and Mobility

Remember our original sentence in the Mobility section? "The _____ ran."

What if we put the word "car" there? That's a valid sentence, but it changes
which _Meaning_ of "ran" we are using.
