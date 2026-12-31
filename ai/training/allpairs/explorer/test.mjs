import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";

const html = readFileSync(new URL("index.html", import.meta.url), "utf8");
const script = html.split("<script id=\"model\">")[1].split("</script>")[0];
const { mill, engineered, build, cell } = Function(
  script + "\nreturn {mill, engineered, build, cell}",
)();

test("every subset, pair transition and minimum length against direct scans", () => {
  for (const sample of [
    mill,
    engineered(3),
    { ...mill, gap: 0 },
    { ...mill, gap: 4 },
  ]) {
    const model = build(sample);
    const seen = new Map();
    const labels = sample.sentence.split(" ").map((
      mass,
      i,
    ) => [mass, i - sample.gap]).filter(([, d]) => d);
    for (let mask = 0; mask < 2 ** labels.length; mask++) {
      const required = labels.filter((_, k) => mask & (1 << k));
      const ids = [];
      sample.lines.forEach((line, r) => {
        const row = line.split(" ");
        row.forEach((mass, i) => {
          if (
            /^[a-z]+$/.test(mass)
            && required.every(([s, d]) => row[i + d] === s)
          ) {
            ids.push([r + 1, i + 1].join("."));
          }
        });
      });
      let node = model.root;
      for (let k = 0; node && k < labels.length; k++) {
        if (mask & (1 << k)) node = cell(node, k, k);
      }
      assert.deepEqual(node?.hits.map(o => o.id) ?? [], ids);
      if (!ids.length) continue;
      const key = ids.join(",");
      if (!seen.has(key)) seen.set(key, { node, min: Infinity });
      const item = seen.get(key);
      assert.equal(node, item.node);
      item.min = Math.min(item.min, required.length);
    }
    assert.equal(model.count, seen.size);
    for (const { node, min } of seen.values()) {
      assert.equal(node.shortest, min);
      labels.forEach(([s, d], a) => labels.forEach(([t, e], b) => {
        const direct = node.hits.filter(o =>
          o.row[o.i + d] === s && o.row[o.i + e] === t
        );
        assert.deepEqual(cell(node, a, b)?.hits ?? [], direct);
        assert.equal(cell(node, a, b), cell(node, b, a));
      }));
    }
  }
});

test("pooling fabricates two answers, one within a single line", () => {
  const { root, pooled } = build(mill);
  const child = cell(root, 1, 3);
  assert.deepEqual(child.hits.map(o => o.id), ["1.3", "5.3"]);
  assert.deepEqual(pooled([1, 3]).map(([m]) => m), ["bank", "mill", "barn"]);
  assert.equal(cell(child, 0, 2), child);
  assert.deepEqual(pooled([1, 3, 0, 2]).map(([m]) => m), [
    "bank",
    "mill",
    "barn",
  ]);
});

test("path matters even when the matrix is shared", () => {
  const { root, pooled } = build({
    ...mill,
    lines: [
      "the old bank is quiet .",
      "my old mill is noisy .",
      "my new mill is quiet .",
    ],
  });
  assert.equal(cell(root, 1, 3), cell(root, 0, 1));
  assert.equal(pooled([1, 3]).length, 2);
  assert.equal(pooled([0, 1]).length, 1);
});

test("exact depth for every offered size", () => {
  for (let d = 2; d <= 6; d++) {
    const { root, count, labels } = build(engineered(d));
    assert.equal(count, 2 ** labels.length);
    let node = root;
    for (let i = 0; i < labels.length; i += 2) {
      assert.ok(node.hits.some(o => o.mass === "no"));
      node = cell(node, i, Math.min(i + 1, labels.length - 1));
    }
    assert.deepEqual(node.hits.map(o => o.mass), ["yes", "yes"]);
    assert.equal(node.shortest, 2 * d - 1);
  }
});
