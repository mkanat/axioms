const contents = document.querySelector(".contents");
if (contents) {
  const wide = matchMedia("(min-width: 70rem)");
  const sync = () => {
    contents.open = wide.matches;
  };
  wide.addEventListener("change", sync);
  sync();

  const links = new Map(
    [...contents.querySelectorAll("a")].map((link) => [
      decodeURIComponent(link.hash.slice(1)),
      link,
    ]),
  );
  const headings = [...document.querySelectorAll("main :is(h2, h3, h4)[id]")]
    .filter((heading) => links.has(heading.id));
  let current;
  const markCurrent = () => {
    const passed = headings.filter(
      (heading) => heading.getBoundingClientRect().top < 120,
    );
    const link = links.get(passed.at(-1)?.id);
    if (link === current) return;
    current?.removeAttribute("aria-current");
    link?.setAttribute("aria-current", "true");
    current = link;
    if (link && wide.matches) {
      const offset = link.getBoundingClientRect().top
        - contents.getBoundingClientRect().top;
      if (offset < 40 || offset > contents.clientHeight - 80) {
        contents.scrollTop += offset - contents.clientHeight / 3;
      }
    }
  };
  addEventListener("scroll", markCurrent, { passive: true });
  markCurrent();
}

const figure = document.querySelector(".similarity");
if (figure) {
  figure.hidden = false;
  const svg = figure.querySelector("svg");
  const lines = figure.querySelector(".lines");
  const order = figure.querySelector("output");
  const comparisons = figure.querySelector("ul");
  const reset = figure.querySelector("button");
  const blank = figure.querySelector(".point");
  blank.remove();

  const NAMES = "AZBCDEFGHIJKLMNOPQRSTUVWXY";
  // Positions are fractions of the drawing's width and height.
  const START = [
    { x: 0.22, y: 0.76 },
    { x: 0.78, y: 0.76 },
    { x: 0.38, y: 0.32 },
  ];
  // Snapping moves a point less than one key step, so keys can always leave.
  const KEY_STEP = 10;
  const SNAP_TO_TIE = 4;
  const SNAP_ALONG_TIE = 5;
  const TIE_TOLERANCE = 0.01;

  /** @type {{name: string, x: number, y: number, element: Element}[]} */
  let points = [];
  let selected;

  const clamp = (value, low, high) => Math.min(high, Math.max(low, value));
  const toPixels = ({ x, y }) => ({
    x: x * svg.clientWidth,
    y: y * svg.clientHeight,
  });
  const distance = (p, q) => {
    const [a, b] = [toPixels(p), toPixels(q)];
    return Math.hypot(a.x - b.x, a.y - b.y);
  };
  const pointerPosition = (event) => {
    const box = svg.getBoundingClientRect();
    return { x: event.clientX - box.left, y: event.clientY - box.top };
  };

  /** The lines of positions equally similar to each pair of points. */
  const tieLines = (others) =>
    others.flatMap((p, index) =>
      others.slice(index + 1).flatMap((q) => {
        const [a, b] = [toPixels(p), toPixels(q)];
        const length = Math.hypot(b.x - a.x, b.y - a.y);
        if (length < 1) return [];
        const normal = { x: (b.x - a.x) / length, y: (b.y - a.y) / length };
        const offset = (normal.x * (a.x + b.x) + normal.y * (a.y + b.y)) / 2;
        return [{ normal, offset }];
      })
    );

  /** Ties need an exact position, so move a nearby position onto one. */
  const snap = (position, others) => {
    const ties = tieLines(others).map((tie) => ({
      ...tie,
      gap: tie.offset - tie.normal.x * position.x - tie.normal.y * position.y,
    }));
    ties.sort((s, t) => Math.abs(s.gap) - Math.abs(t.gap));
    const [nearest, ...rest] = ties;
    if (!nearest || Math.abs(nearest.gap) > SNAP_TO_TIE) return position;

    const { normal, gap } = nearest;
    const onTie = {
      x: position.x + normal.x * gap,
      y: position.y + normal.y * gap,
    };
    // Where two of these lines cross, three or more points can tie.
    const shifts = rest.map((tie) => {
      const slope = tie.normal.y * normal.x - tie.normal.x * normal.y;
      const remaining = tie.offset - tie.normal.x * onTie.x
        - tie.normal.y * onTie.y;
      return Math.abs(slope) < 1e-6 ? Infinity : remaining / slope;
    });
    const shift = shifts.reduce(
      (best, next) => Math.abs(next) < Math.abs(best) ? next : best,
      Infinity,
    );
    if (Math.abs(shift) > SNAP_ALONG_TIE) return onTie;
    return { x: onTie.x - normal.y * shift, y: onTie.y + normal.x * shift };
  };

  /** Group the other points from most to least similar to the given point. */
  const rank = (point) => {
    const others = points.filter((other) => other !== point)
      .map((other) => ({ other, gap: distance(point, other) }))
      .sort((p, q) => p.gap - q.gap);
    const groups = [];
    for (const { other, gap } of others) {
      if (gap - groups.at(-1)?.gap < TIE_TOLERANCE) {
        groups.at(-1).members.push(other);
      } else {
        groups.push({ gap, members: [other] });
      }
    }
    return groups.map(({ members }) => members);
  };

  const describe = (groups) => {
    const ranked = groups.flatMap((members, group) =>
      members.map(({ name }) => ({ name, group }))
    );
    const sentences = ranked.flatMap((p, index) =>
      ranked.slice(index + 1).map((q) =>
        p.group === q.group
          ? `equally similar to ${p.name} and ${q.name}`
          : `more similar to ${p.name} than to ${q.name}`
      )
    );
    const { name } = selected;
    const only = sentences.length === 1;
    order.textContent = only
      ? `${name} is ${sentences[0]}.`
      : `From most to least similar to ${name}: ${
        groups.map((members) => members.map((p) => p.name).join(" = "))
          .join(", ")
      }`;
    comparisons.hidden = only;
    comparisons.replaceChildren(...sentences.map((sentence) => {
      const item = document.createElement("li");
      item.textContent = sentence[0].toUpperCase() + sentence.slice(1);
      return item;
    }));
  };

  const drawLine = (p, q, className) => {
    const line = document.createElementNS(svg.namespaceURI, "line");
    line.setAttribute("class", className);
    for (const [end, { x, y }] of [["1", p], ["2", q]]) {
      line.setAttribute(`x${end}`, `${x * 100}%`);
      line.setAttribute(`y${end}`, `${y * 100}%`);
    }
    return line;
  };

  const render = () => {
    const groups = rank(selected);
    const others = points.filter((point) => point !== selected);
    lines.replaceChildren(
      ...others.flatMap((p, index) =>
        others.slice(index + 1).map((q) => drawLine(p, q, "other"))
      ),
      ...others.map((p) =>
        drawLine(selected, p, groups[0].includes(p) ? "closest" : "compared")
      ),
    );
    for (const point of points) {
      const { element, x, y } = point;
      element.classList.toggle("selected", point === selected);
      for (const circle of element.querySelectorAll("circle")) {
        circle.setAttribute("cx", `${x * 100}%`);
        circle.setAttribute("cy", `${y * 100}%`);
      }
      const label = element.querySelector("text");
      label.setAttribute("x", `${x * 100}%`);
      label.setAttribute("y", `${y * 100}%`);
      element.setAttribute("aria-valuenow", String(Math.round(x * 100)));
    }
    describe(groups);
    selected.element.setAttribute("aria-valuetext", order.textContent);
    reset.hidden = points.length === START.length;
  };

  const select = (point) => {
    if (point === selected) return;
    selected = point;
    render();
  };

  /** Move a point to a pixel position, or onto a tie just beside it. */
  const move = (point, { x, y }) => {
    const { clientWidth: width, clientHeight: height } = svg;
    const snapped = snap(
      { x: clamp(x, 16, width - 16), y: clamp(y, 40, height - 16) },
      points.filter((other) => other !== point),
    );
    point.x = snapped.x / width;
    point.y = snapped.y / height;
    selected = point;
    render();
  };

  const addPoint = (position) => {
    const name = NAMES[points.length];
    const element = blank.cloneNode(true);
    const point = { name, element, ...position };
    element.querySelector("text").textContent = name;
    element.setAttribute("aria-label", `Point ${name}`);
    element.addEventListener("focus", () => select(point));
    element.addEventListener("pointerdown", (event) => {
      element.setPointerCapture(event.pointerId);
      select(point);
    });
    element.addEventListener("pointermove", (event) => {
      if (element.hasPointerCapture(event.pointerId)) {
        move(point, pointerPosition(event));
      }
    });
    element.addEventListener("keydown", (event) => {
      const step = {
        ArrowLeft: [-KEY_STEP, 0],
        ArrowRight: [KEY_STEP, 0],
        ArrowUp: [0, -KEY_STEP],
        ArrowDown: [0, KEY_STEP],
      }[event.key];
      if (!step) return;
      event.preventDefault();
      const { x, y } = toPixels(point);
      move(point, { x: x + step[0], y: y + step[1] });
    });
    points.push(point);
    svg.append(element);
    return point;
  };

  const startOver = () => {
    for (const { element } of points) element.remove();
    points = [];
    selected = START.map(addPoint).at(-1);
    render();
  };

  svg.addEventListener("click", (event) => {
    if (event.target.closest(".point")) return;
    if (points.length === NAMES.length) return;
    const position = pointerPosition(event);
    move(addPoint({ x: 0, y: 0 }), position);
  });
  reset.addEventListener("click", () => {
    startOver();
    selected.element.focus();
  });
  // Distances depend on the drawing's shape.
  addEventListener("resize", render);
  startOver();
}
