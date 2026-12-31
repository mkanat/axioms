// The Python test passes the original training rows and compares every result.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const {
  padded,
  readPrompt,
  prepare,
  requirements,
  observe,
  aligned,
} = require("./model.js");
const [rows, line] = JSON.parse(fs.readFileSync(0, "utf8"));
const prompt = readPrompt(line);
const indices = prompt.map((_, j) => j).filter(j => prompt[j] !== "___");
const results = [];
for (const exact of [true, false]) {
  const data = prepare(rows.map(padded), exact);
  for (let mask = 1; mask < 2 ** indices.length; mask++) {
    const positions = indices.filter((_, k) => mask & (1 << k));
    const origins = requirements(prompt, positions, exact);
    const { all } = observe(data, origins, [], new Set());
    for (const item of all) {
      origins.forEach((o, k) => {
        const cases = [...aligned(data, o, item.word, new Set())];
        assert.equal(item.counts[k], cases.length);
        if (cases.length) {
          const [n, j] = cases[0];
          assert.deepEqual(item.first[k], [n, j + o.d]);
        }
      });
      if (item.witness) {
        const [n, i] = item.witness;
        assert.equal(data[n][i], item.word);
        for (const o of origins) assert.equal(data[n][i - o.d], o.word);
      }
    }
    results.push([
      all.filter(r => r.hits === origins.length).map(r => r.word).sort(),
      all.filter(r => r.joint).map(r => r.word).sort(),
    ]);
  }
}
const only = observe(
  prepare(rows.map(padded), true),
  requirements(prompt, [3, 5, 7, 8], true),
  ["cold", "wooden"],
  new Set([4]),
);
assert.equal(only.separate, 0);
assert.throws(() => readPrompt("___ ___ ."));
assert.throws(() => readPrompt("the cat"));
process.stdout.write(JSON.stringify(results));
