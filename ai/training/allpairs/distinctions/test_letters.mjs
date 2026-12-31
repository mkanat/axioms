import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";

const file = name => readFileSync(new URL(name, import.meta.url), "utf8");
const rows = name =>
  file(name).trim().split("\n").slice(1).map(line =>
    line.split("\t").map(Number)
  );
const html = file("letters.html");
function script(id) {
  return html.split("<script id=\"" + id + "\"")[1].split("</script>")[0].split(
    ">",
  ).slice(1).join(">");
}
const { samples, parse, read } = Function(
  script("model") + "\nreturn {samples,parse,read}",
)();
const data = parse(script("data"));
const raw = rows("masks.tsv");
const witnesses = rows("eight.tsv");

test("inspect all five matrices and every subset of the eight clues", () => {
  assert.equal(samples.length, 5);
  assert.equal(raw.length, 5 * 256);
  for (const [p, letters, phrase, revision] of samples) {
    const table = data.get(p);
    const records = raw.filter(x => x[0] === p);
    assert.equal(records.length, 256);
    assert.ok(phrase.toLowerCase().replace(/[^a-z]/g, "").includes(letters));
    for (let m = 0; m < 256; m++) {
      const count = (mask, y) =>
        records.reduce(
          (n, row) => n + ((row[1] & mask) === mask ? row[y + 2] : 0),
          0,
        );
      for (const y of [0, 1]) {
        const view = read(table, m, y);
        assert.equal(view.pooled, true);
        assert.equal(view.left, count(m & 15, y));
        assert.equal(view.right, count(m & 240, y));
        assert.equal(view.joint, count(m, y));
        if (m !== 255) assert.ok(view.joint > 0);
      }
    }
    const cases = witnesses.filter(x => x[0] === p);
    assert.equal(cases.length, 9);
    const correct = table[255][0] > 0 ? 0 : 1;
    assert.equal(table[255][1 - correct], 0);
    for (const [, version, k, same, other] of cases) {
      assert.equal(revision, version);
      const miss = k ? 1 << (k - 1) : 0;
      const row = records[255 ^ miss];
      assert.equal(row[correct + 2], same);
      assert.equal(row[3 - correct], other);
    }
  }
});
