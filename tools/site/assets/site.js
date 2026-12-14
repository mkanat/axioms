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
  const point = figure.querySelector(".b");
  const answer = figure.querySelector("output");
  let position = { x: 38, y: 30 };

  const clamp = (value, low, high) => Math.min(high, Math.max(low, value));
  const move = (x, y) => {
    // Being equidistant takes an exact position, so snap to it when close.
    const snapped = Math.abs(x - 50) < 1.5 ? 50 : x;
    position = { x: clamp(snapped, 5, 95), y: clamp(y, 16, 90) };
    const left = `${position.x}%`;
    const top = `${position.y}%`;
    for (const line of figure.querySelectorAll(".to-a, .to-z")) {
      line.setAttribute("x2", left);
      line.setAttribute("y2", top);
    }
    for (const circle of point.querySelectorAll("circle")) {
      circle.setAttribute("cx", left);
      circle.setAttribute("cy", top);
    }
    const label = point.querySelector("text");
    label.setAttribute("x", left);
    label.setAttribute("y", top);

    const relation = position.x === 50
      ? "equal"
      : position.x < 50
      ? "a"
      : "z";
    figure.dataset.relation = relation;
    answer.textContent = {
      a: "B is more similar to A.",
      equal: "B is equally similar to A and Z.",
      z: "B is more similar to Z.",
    }[relation];
    point.setAttribute("aria-valuenow", String(Math.round(position.x)));
    point.setAttribute("aria-valuetext", answer.textContent);
  };

  point.addEventListener("pointerdown", (event) => {
    point.setPointerCapture(event.pointerId);
  });
  point.addEventListener("pointermove", (event) => {
    if (!point.hasPointerCapture(event.pointerId)) return;
    const box = svg.getBoundingClientRect();
    move(
      ((event.clientX - box.left) / box.width) * 100,
      ((event.clientY - box.top) / box.height) * 100,
    );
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
    move(position.x + step[0], position.y + step[1]);
  });
  move(position.x, position.y);
}
