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
  const headings = [...document.querySelectorAll("main :is(h2, h3)[id]")]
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
  const answer = figure.querySelector("output");
  const reset = figure.querySelector("button");
  const first = figure.querySelector(".point");
  const blank = first.cloneNode(true);
  const start = { x: 38, y: 30 };
  // A and Z are the fixed points.
  const names = "BCDEFGHIJKLMNOPQRSTUVWXY";
  const positions = new Map();

  const clamp = (value, low, high) => Math.min(high, Math.max(low, value));
  const pointerPosition = (event) => {
    const box = svg.getBoundingClientRect();
    return {
      x: ((event.clientX - box.left) / box.width) * 100,
      y: ((event.clientY - box.top) / box.height) * 100,
    };
  };

  /** Compare a point with A and Z, making it the one the figure describes. */
  const select = (point) => {
    const { x, y } = positions.get(point);
    for (const other of positions.keys()) {
      other.classList.toggle("selected", other === point);
    }
    for (const line of figure.querySelectorAll(".to-a, .to-z")) {
      line.setAttribute("x2", `${x}%`);
      line.setAttribute("y2", `${y}%`);
    }
    const relation = x === 50 ? "equal" : x < 50 ? "a" : "z";
    figure.dataset.relation = relation;
    const name = point.querySelector("text").textContent;
    answer.textContent = {
      a: `${name} is more similar to A.`,
      equal: `${name} is equally similar to A and Z.`,
      z: `${name} is more similar to Z.`,
    }[relation];
    point.setAttribute("aria-valuenow", String(Math.round(x)));
    point.setAttribute("aria-valuetext", answer.textContent);
  };

  const move = (point, { x, y }) => {
    // Being equidistant takes an exact position, so snap to it when close.
    const snapped = Math.abs(x - 50) < 1.5 ? 50 : x;
    const position = { x: clamp(snapped, 5, 95), y: clamp(y, 16, 90) };
    positions.set(point, position);
    for (const circle of point.querySelectorAll("circle")) {
      circle.setAttribute("cx", `${position.x}%`);
      circle.setAttribute("cy", `${position.y}%`);
    }
    const label = point.querySelector("text");
    label.setAttribute("x", `${position.x}%`);
    label.setAttribute("y", `${position.y}%`);
    select(point);
  };

  const addPoint = (point, position) => {
    const name = names[positions.size];
    point.querySelector("text").textContent = name;
    point.setAttribute("aria-label", `Point ${name}`);
    point.addEventListener("focus", () => select(point));
    point.addEventListener("pointerdown", (event) => {
      point.setPointerCapture(event.pointerId);
      select(point);
    });
    point.addEventListener("pointermove", (event) => {
      if (point.hasPointerCapture(event.pointerId)) {
        move(point, pointerPosition(event));
      }
    });
    point.addEventListener("keydown", (event) => {
      const step = {
        ArrowLeft: [-2, 0],
        ArrowRight: [2, 0],
        ArrowUp: [0, -4],
        ArrowDown: [0, 4],
      }[event.key];
      if (!step) return;
      event.preventDefault();
      const { x, y } = positions.get(point);
      move(point, { x: x + step[0], y: y + step[1] });
    });
    move(point, position);
    reset.hidden = positions.size === 1;
  };

  svg.addEventListener("click", (event) => {
    if (event.target.closest(".point")) return;
    if (positions.size === names.length) return;
    const point = blank.cloneNode(true);
    svg.append(point);
    addPoint(point, pointerPosition(event));
  });
  reset.addEventListener("click", () => {
    for (const point of positions.keys()) {
      if (point !== first) point.remove();
    }
    positions.clear();
    move(first, start);
    reset.hidden = true;
    first.focus();
  });
  addPoint(first, start);
}
