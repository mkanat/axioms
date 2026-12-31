"use strict";
const $ = (id) => document.getElementById(id);
const { rows, options, corpora } = JSON.parse($("data").textContent);
const labels = {
  paper: "Paper",
  brown: "Brown",
  books: "Books",
  user: "Your text",
};
const horse = "The horse jumped over the ___ fence .";
const presets = [
  { source: "paper", title: "Paper · Horse", line: horse, chosen: [3, 5, 8] },
  {
    source: "brown",
    title: "Brown · Club",
    line: "club will ___ formally recognized",
    answer: "be",
    dev: 40,
  },
  {
    source: "brown",
    title: "Brown · Bounds",
    line: "sliced out ___ bounds .",
    answer: "of",
    dev: 72,
  },
  { source: "brown", title: "Brown · Horse", line: horse },
  {
    source: "books",
    title: "Books · As fast as",
    line: "as fast as you ___",
    answer: "can",
    dev: 82,
  },
].filter((p) => p.source === "paper" || corpora[p.source]);
const customIndex = presets.length;
$("text").value = rows.join("\n");
corpora.paper = [rows.join("\n"), ""];
for (const [key, title] of Object.entries(labels)) {
  if (key === "user" || corpora[key]) $("corpus").add(new Option(title, key));
}
for (const [i, p] of presets.entries()) {
  $("examples").add(new Option(p.title, i));
}

function el(tag, text, style) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (style) node.className = style;
  return node;
}

const label = (w) => w === start ? "Start" : w === end ? "End" : w;
const signed = (d) => d > 0 ? "+" + d : String(d).replace("-", "−");
const fmt = (n) => n.toLocaleString("en-US");
let preset, tokens, ids, lines, corpus, selected, origins, found, current;
let pageSize = 8;
const hidden = new Set();
const originLabel = (o) => label(tokens[o.j]) + " " + signed(o.d);
const rowName = (n) => (ids[n] ? ids[n] + " · " : "") + "#" + n;

function load(p) {
  preset = p;
  tokens = readPrompt(p.line);
  const [content, tags] = corpora[p.source];
  lines = content.trim().split("\n").map(padded);
  ids = tags.trim().split("\n");
  hidden.clear();
  selected = new Set(p.chosen || visible());
  $("exact").checked = p.exact ?? p.source === "paper";
  $("limit").checked = p.limited ?? p.source === "paper";
  $("held").hidden = !p.answer;
  $("only").checked = false;
  $("search").value = "";
  $("axis").replaceChildren();
  updateCase();
}

function visible() {
  return tokens.map((_, i) => i).filter((i) =>
    i > 0 && i < tokens.length - 1 && tokens[i] !== gap
  );
}

function updateCase() {
  corpus = prepare(lines, $("exact").checked);
  update();
}

function update() {
  pageSize = 8;
  const exact = $("exact").checked;
  origins = requirements(tokens, selected, exact);
  found = observe(corpus, origins, $("limit").checked ? options : [], hidden);
  const size = lines.length - hidden.size;
  $("source").textContent = labels[preset.source] + " · "
    + fmt(size) + (size === 1 ? " training row" : " training rows");
  $("restore").hidden = !hidden.size;
  $("restore").textContent = "Restore " + hidden.size + " hidden";
  $("original").hidden = true;
  $("reveal").textContent = "Reveal original";
  const axis = $("axis").value;
  $("axis").replaceChildren();
  for (const o of origins) $("axis").add(new Option(originLabel(o), o.j));
  if (selected.has(Number(axis)) && axis !== "") $("axis").value = axis;
  $("chips").replaceChildren();
  for (const [j, word] of tokens.entries()) {
    if (word === gap) {
      const slot = el("span", "___", "gap");
      slot.append(el("small", "blank"));
      $("chips").append(slot);
      continue;
    }
    const d = signed(tokens.indexOf(gap) - j);
    const chip = el(
      "button",
      label(word),
      typeof word === "symbol" ? "edge" : "",
    );
    chip.append(el("small", d));
    chip.setAttribute("aria-pressed", selected.has(j));
    if (selected.size === 1 && selected.has(j)) {
      chip.setAttribute("aria-disabled", true);
      chip.title = "Choose another origin before removing the last one.";
    }
    chip.onclick = () => {
      if (selected.has(j)) {
        if (selected.size === 1) return;
        selected.delete(j);
      } else selected.add(j);
      update();
      $("chips").children[j].focus({ preventScroll: true });
    };
    $("chips").append(chip);
  }
  $("summary").replaceChildren(
    el("strong", fmt(found.separate)),
    (found.separate === 1 ? " matches" : " match")
      + (origins.length === 1
        ? " the column. "
        : " all " + origins.length + " columns. "),
    el("strong", fmt(found.together)),
    found.together === 1 ? " fits in one place." : " fit in one place.",
  );
  candidates();
}

function candidates() {
  const search = $("search").value.trim().toLowerCase();
  const list = search
    ? found.all.filter((a) => a.word.toLowerCase().includes(search))
    : found.all;
  if (search) {
    const first = list.findIndex((a) =>
      a.word === spelling($("search").value.trim(), $("exact").checked)
    );
    if (first > 0) list.unshift(...list.splice(first, 1));
  }
  const shown = list.slice(0, pageSize);
  if (
    search && list.length === 0 && !$("limit").checked
    && alphabetic.test(search)
  ) {
    shown.push(
      evidence(
        spelling($("search").value.trim(), $("exact").checked),
        origins.length,
      ),
    );
  }
  $("more").hidden = shown.length >= list.length;
  $("more").textContent = "Show more · " + fmt(shown.length) + " of "
    + fmt(list.length);
  const table = $("candidates");
  table.replaceChildren();
  const header = table.createTHead().insertRow();
  header.append(el("th", "Mass"));
  for (const o of origins) {
    const th = el("th", label(tokens[o.j]));
    th.append(el("span", signed(o.d), "coord"));
    header.append(th);
  }
  header.append(el("th", "Together"));
  const body = table.createTBody();
  function choose(item) {
    current = item;
    for (const [i, tr] of [...body.rows].entries()) {
      tr.classList.toggle("selected", shown[i] === item);
      tr.querySelector("button").setAttribute(
        "aria-pressed",
        shown[i] === item,
      );
    }
    witnesses();
    matrix();
  }
  for (const item of shown) {
    const tr = body.insertRow();
    const cell = el("th");
    cell.append(el("button", item.word));
    tr.append(cell);
    tr.onclick = () => choose(item);
    for (const n of item.counts) {
      tr.append(el("td", fmt(n), n ? "" : "missing"));
    }
    tr.append(el("td", fmt(item.joint), item.joint ? "agree" : "missing"));
  }
  choose(shown[0]);
}

function witnesses() {
  const panel = $("witnesses");
  panel.replaceChildren();
  $("current").textContent = "Evidence";
  if (!current) {
    $("diagnosis").textContent = $("search").value
      ? "No matching word in the list."
      : "No alphabetic Mass at these positions. Try a different origin.";
    return;
  }
  $("current").append(" for ", el("strong", current.word));
  const missing = origins.filter((_, k) => !current.counts[k]);
  if (missing.length) {
    $("diagnosis").textContent = "Missing evidence for "
      + missing.map(originLabel).join(", ") + ".";
  } else if (current.joint) {
    $("diagnosis").textContent =
      "A single occurrence satisfies every position. Here is the first.";
  } else {
    $("diagnosis").textContent =
      "Every column has evidence. No single occurrence satisfies them all.";
  }
  // A single occurrence can supply several of the separate columns.
  const records = new Map();
  origins.forEach((o, k) => {
    const witness = current.witness ?? current.first[k];
    if (!witness) return;
    const [n, i] = witness;
    const key = n + "/" + i;
    if (!records.has(key)) records.set(key, { n, i, matches: [] });
    records.get(key).matches.push(o);
  });
  for (const { n, i, matches } of records.values()) {
    const record = el("div", undefined, "record");
    const head = el("div", undefined, "case");
    head.append(
      el("strong", matches.map(originLabel).join(" · ")),
      el("span", rowName(n)),
    );
    const phrase = el("div", undefined, "snippet");
    const places = matches.map((o) => i - o.d);
    const row = lines[n];
    const low = Math.max(0, Math.min(i, ...places) - 2);
    const high = Math.min(row.length - 1, Math.max(i, ...places) + 2);
    if (low > 1) phrase.append("… ");
    for (let j = low; j <= high; ++j) {
      const text = label(row[j]);
      if (j === i) phrase.append(el("mark", text, "blank"));
      else if (places.includes(j)) phrase.append(el("mark", text, "origin"));
      else if (typeof row[j] === "string") phrase.append(text);
      phrase.append(" ");
    }
    if (high < row.length - 2) phrase.append("…");
    record.append(head, phrase);
    panel.append(record);
  }
}

function matrix() {
  const axis = origins.find((o) => o.j === Number($("axis").value));
  $("only").disabled = !current;
  const filter = current && $("only").checked ? current.word : null;
  const low = Math.min(-4, axis.d - 2);
  const high = Math.max(4, axis.d + 3);
  const table = $("matrix");
  table.replaceChildren();
  const header = table.createTHead().insertRow();
  header.append(el("th", "Hide row"));
  const style = (d) => d === 0 ? "origin" : d === axis.d ? "blank" : "";
  for (let d = low; d <= high; ++d) {
    header.append(el("th", signed(d), style(d)));
  }
  const body = table.createTBody();
  let total = 0;
  for (const [n, j] of aligned(corpus, axis, filter, hidden)) {
    if (++total > 12) continue;
    const tr = body.insertRow();
    const first = el("th");
    const remove = el("button", "− " + rowName(n));
    remove.title = "Hide all positions from this row";
    remove.onclick = () => {
      hidden.add(n);
      update();
    };
    first.append(remove);
    tr.append(first);
    for (let d = low; d <= high; ++d) {
      const word = lines[n][j + d];
      const edge = typeof word === "symbol" ? " edge" : "";
      tr.append(el("td", label(word), style(d) + edge));
    }
  }
  $("legend").replaceChildren(
    "Align ",
    el("mark", label(tokens[axis.j]), "origin"),
    " at zero. The blank is at ",
    el("mark", signed(axis.d), "blank"),
    ".",
  );
  $("sample").textContent = (total > 12 ? "First 12 of " : "") + fmt(total)
    + (total === 1 ? " occurrence. " : " occurrences. ")
    + "Each occurrence has a line. Row numbers start at zero.";
}

$("examples").onchange = () => load(presets[Number($("examples").value)]);
$("reset").onclick = () => load(preset);
$("restore").onclick = () => {
  hidden.clear();
  update();
};
$("visible").onclick = () => {
  selected = new Set(visible());
  update();
};
$("adjacent").onclick = () => {
  selected = new Set(
    visible().filter((i) => Math.abs(i - tokens.indexOf(gap)) === 1),
  );
  update();
};
$("limit").onchange = update;
$("exact").onchange = updateCase;
$("search").oninput = () => {
  pageSize = 8;
  candidates();
};
$("more").onclick = () => {
  pageSize += 24;
  candidates();
};
$("axis").onchange = matrix;
$("only").onchange = matrix;
$("reveal").onclick = () => {
  $("original").hidden = !$("original").hidden;
  $("reveal").textContent = $("original").hidden
    ? "Reveal original"
    : "Hide original";
  const key = spelling(preset.answer, $("exact").checked);
  const hit = found.all.some((r) =>
    r.word === key && r.hits === origins.length
  );
  $("original").textContent = preset.answer + " · "
    + (hit ? "Retained" : "Excluded")
    + " · " + labels[preset.source] + " development mask #" + preset.dev;
};

function chooseCorpus() {
  $("custom").hidden = $("corpus").value !== "user";
}
$("corpus").onchange = chooseCorpus;
$("edit").onclick = () => {
  $("question").value = preset.line;
  $("corpus").value = preset.source;
  $("error").textContent = "";
  chooseCorpus();
  $("editor").showModal();
};
$("cancel").onclick = () => $("editor").close();
$("form").onsubmit = (event) => {
  event.preventDefault();
  const line = $("question").value.trim();
  const source = $("corpus").value;
  try {
    readPrompt(line);
  } catch (e) {
    $("error").textContent = e.message;
    return;
  }
  if (source === "user") {
    const text = $("text").value.split("\n").map((s) => s.trim()).filter(
      Boolean,
    );
    if (!text.length) {
      $("error").textContent = "Add at least one training row.";
      return;
    }
    corpora.user = [text.join("\n"), ""];
  }
  $("editor").close();
  if (!presets[customIndex]) {
    $("examples").add(new Option("Custom prompt", customIndex));
  }
  presets[customIndex] = {
    source,
    line,
    exact: $("exact").checked,
    limited: false,
  };
  $("examples").value = String(customIndex);
  load(presets[customIndex]);
};

load(presets[0]);
