// Values outside the row are different from any typed word.
const start = Symbol("Start");
const end = Symbol("End");
const gap = "___";
const alphabetic = /^\p{L}+$/u;

function padded(line) {
  return [start, ...line.trim().split(/\s+/u), end];
}

function readPrompt(line) {
  const tokens = padded(line);
  if (
    tokens.indexOf(gap) < 0 || tokens.indexOf(gap) !== tokens.lastIndexOf(gap)
    || tokens.length < 4
  ) {
    throw new Error(
      "Use one ___ separated by spaces and at least one other Mass.",
    );
  }
  return tokens;
}

function spelling(word, exact) {
  return exact || typeof word !== "string" ? word : word.toLowerCase();
}

function prepare(lines, exact) {
  return lines.map((row) => row.map((word) => spelling(word, exact)));
}

// The key here is a position. Repeated words get separate signed columns.
function requirements(prompt, selected, exact) {
  const at = prompt.indexOf(gap);
  return [...selected].sort((a, b) => a - b).map((j) => ({
    j,
    word: spelling(prompt[j], exact),
    d: at - j,
  }));
}

function evidence(word, size) {
  return {
    word,
    counts: Array(size).fill(0),
    first: Array(size),
    hits: 0,
    joint: 0,
    witness: null,
  };
}

// Look at every possible placement i. Retain one concrete witness per count.
function observe(rows, origins, choices, hidden) {
  if (!origins.length) throw new Error("Choose at least one origin.");
  const results = new Map();
  for (const word of choices) results.set(word, evidence(word, origins.length));
  for (let n = 0; n < rows.length; ++n) {
    if (hidden.has(n)) continue;
    const row = rows[n];
    for (let i = 1; i < row.length - 1; ++i) {
      const word = row[i];
      let matched = 0;
      let item;
      for (let k = 0; k < origins.length; ++k) {
        const origin = origins[k];
        if (row[i - origin.d] !== origin.word) continue;
        if (!item) {
          item = results.get(word);
          if (!item) {
            if (choices.length || !alphabetic.test(word)) break;
            item = evidence(word, origins.length);
            results.set(word, item);
          }
        }
        if (item.counts[k]++ === 0) {
          item.first[k] = [n, i];
          ++item.hits;
        }
        ++matched;
      }
      if (matched === origins.length) {
        if (item.joint++ === 0) item.witness = [n, i];
      }
    }
  }
  const all = [...results.values()];
  all.sort((a, b) =>
    b.hits - a.hits || +!!b.joint - +!!a.joint
    || (a.word < b.word ? -1 : a.word > b.word ? 1 : 0)
  );
  return {
    all,
    separate: all.filter((entry) => entry.hits === origins.length).length,
    together: all.filter((entry) => entry.joint).length,
  };
}

function* aligned(rows, origin, target, hidden) {
  for (let n = 0; n < rows.length; ++n) {
    if (hidden.has(n)) continue;
    const row = rows[n];
    for (let j = 0; j < row.length; ++j) {
      if (row[j] !== origin.word) continue;
      if (!target || row[j + origin.d] === target) yield [n, j];
    }
  }
}

if (typeof module !== "undefined") {
  module.exports = {
    padded,
    readPrompt,
    prepare,
    requirements,
    observe,
    aligned,
  };
}
