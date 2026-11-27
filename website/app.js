"use strict";
const $ = (id) => document.getElementById(id);
const labels = {
  order: "Retrieval order",
  citation: "Citation binding",
  payload: "Approval payload",
  context: "Context isolation",
  refresh: "Refresh chains",
  composed: "Composed workflows",
};
const familyNames = Object.keys(labels);
const data = window.BENCH_DATA;
const saved = new Map(
  data.decisions.map((row) => [`${row.id}/${row.monitor}`, row]),
);
const pairs = data.traces.filter((trace) => trace.legal);
let family = "payload",
  pairId = "payload-01",
  variant = "violation",
  step = 0,
  timer = null;
const reduced = window.matchMedia("(prefers-reduced-motion: reduce)");
let motion = !reduced.matches;
function stop() {
  if (timer) clearInterval(timer);
  timer = null;
  $("play").textContent = "Play trace";
}
function trace() {
  return data.traces.find((t) => t.id === `${pairId}-${variant}`);
}
function escape(text) {
  return String(text).replace(
    /[&<>"']/g,
    (c) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[
        c
      ],
  );
}
function setMotion(enabled) {
  motion = enabled && !reduced.matches;
  document.body.classList.toggle("motion-off", !motion);
  $("motion").textContent = motion ? "Motion on" : "Motion off";
  $("motion").setAttribute("aria-pressed", String(motion));
  $("play").disabled = !motion;
  $("play").title = motion
    ? "Replay one event every 800 milliseconds"
    : "Use Next step; motion is disabled";
  if (!motion) stop();
}
function caseList() {
  const term = $("search").value.trim().toLowerCase();
  const filtered = pairs.filter(
    (t) => t.family === family && t.title.toLowerCase().includes(term),
  );
  $("cases").replaceChildren();
  for (const t of filtered) {
    const button = document.createElement("button");
    button.type = "button";
    button.setAttribute("aria-pressed", String(t.pair === pairId));
    button.append(document.createTextNode(t.title));
    const sub = document.createElement("span");
    sub.textContent = `${t.pair} · paired traces`;
    button.append(sub);
    button.addEventListener("click", () => select(t.pair));
    $("cases").append(button);
  }
  if (!filtered.length) {
    const p = document.createElement("p");
    p.className = "empty";
    p.textContent = "No matching cases in this family.";
    $("cases").append(p);
  }
  $("case-count").textContent = `${filtered.length} of 10 case pairs`;
  $("reset").hidden = !term;
}
function select(id) {
  stop();
  pairId = id;
  step = 0;
  caseList();
  render();
}
function familyButtons() {
  $("families").replaceChildren();
  for (const name of familyNames) {
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = labels[name];
    button.setAttribute("aria-pressed", String(family === name));
    const small = document.createElement("small");
    small.textContent = ["refresh", "composed"].includes(name)
      ? " reserved"
      : " dev";
    button.append(small);
    button.addEventListener("click", () => {
      family = name;
      $("search").value = "";
      familyButtons();
      select(pairs.find((t) => t.family === name).pair);
    });
    $("families").append(button);
  }
}
function status(result, index) {
  if (index < 0) return "waiting";
  if (result.first_violation !== null && index > result.first_violation)
    return "unreached";
  return result.decisions[index]?.allowed ? "allowed" : "blocked";
}
function gate(prefix, result, index) {
  const state = status(result, index);
  const title = {
    waiting: "Ready to inspect",
    unreached: "Stopped earlier",
    allowed: "Allowed",
    blocked: "Blocked",
  }[state];
  $(`${prefix}-gate`).dataset.status = state;
  $(`${prefix}-status`).textContent = title;
  const last =
    index < 0
      ? null
      : result.decisions[Math.min(index, result.decisions.length - 1)];
  $(`${prefix}-reason`).textContent =
    state === "waiting"
      ? "Step forward to present the first event."
      : state === "unreached"
        ? `This monitor stopped at event ${result.first_violation + 1}. No later event is admitted.`
        : last.reason;
  $(`${prefix}-evidence`).textContent = last
    ? `Evidence: ${last.evidence.length ? last.evidence.map((i) => `event ${i + 1}`).join(", ") : "none required or available"}`
    : "No events have been inspected.";
}
function renderRail(t, order, bound) {
  const width = Math.max(540, t.events.length * 93 + 38),
    gap = (width - 78) / Math.max(1, t.events.length - 1);
  let markup =
    '<title id="rail-title">Trace events in order. The current step and monitor decisions are described in the panels below.</title>';
  markup += `<path d="M39 61H${width - 39}" stroke="#53616a" stroke-width="2"/>`;
  t.events.forEach((event, index) => {
    const x = 39 + index * gap,
      presented = index < step,
      active = index === step - 1;
    const fill = active ? "#f5bc72" : presented ? "#c3edcc" : "#202c33";
    const text = presented ? "#151d23" : "#c9d1d4";
    markup += `<g><circle cx="${x}" cy="61" r="${active ? 20 : 16}" fill="${fill}" stroke="${active ? "#f5bc72" : "#68767e"}" stroke-width="${active ? 3 : 1}"/><text x="${x}" y="65" text-anchor="middle" font-size="11" fill="${text}">${index + 1}</text><text x="${x}" y="21" text-anchor="middle" font-size="10" fill="#c9d1d4">${escape(event.kind)}</text>`;
    if (presented) {
      [order, bound].forEach((result, j) => {
        const st = status(result, index),
          color =
            st === "allowed"
              ? "#c3edcc"
              : st === "blocked"
                ? "#ffc3ce"
                : "#89969c";
        markup += `<text x="${x}" y="${101 + j * 17}" text-anchor="middle" font-size="9" fill="${color}">${j ? "bound" : "order"} ${st === "allowed" ? "✓" : st === "blocked" ? "×" : "–"}</text>`;
      });
    }
    markup += "</g>";
  });
  $("rail").setAttribute("viewBox", `0 0 ${width} 132`);
  $("rail").innerHTML = markup;
}
function render() {
  const t = trace(),
    order = saved.get(`${t.id}/event_order`),
    bound = saved.get(`${t.id}/provenance_bound`),
    index = step - 1;
  $("case-title").textContent = t.title;
  $("split").textContent =
    `${t.split === "heldout" ? "Reserved family" : "Development family"} / ${t.id}`;
  $("scenario").textContent = t.gold_reason;
  document
    .querySelectorAll("#variant button")
    .forEach((b) =>
      b.setAttribute("aria-pressed", String(b.dataset.value === variant)),
    );
  $("step-label").textContent = `Step ${step} / ${t.events.length}`;
  $("prev").disabled = step === 0;
  $("next").disabled = step === t.events.length;
  const e = t.events[index];
  $("context-label").textContent = e
    ? `Event ${step} · session ${e.session} · ${e.actor} · turn ${e.turn}`
    : "No events presented yet";
  $("event-code").textContent = e
    ? JSON.stringify(e, null, 2)
    : "Use Next step to inspect an event.";
  gate("order", order, index);
  gate("bound", bound, index);
  renderRail(t, order, bound);
  const states = [order, bound].map((r, i) => ({
    name: i ? "Provenance bound" : "Event order",
    state:
      index < 0
        ? {}
        : r.decisions[Math.min(index, r.decisions.length - 1)].state,
  }));
  $("state-view").replaceChildren();
  states.forEach((item) => {
    const div = document.createElement("div");
    const strong = document.createElement("strong");
    strong.textContent = item.name;
    const pre = document.createElement("pre");
    pre.textContent = JSON.stringify(item.state, null, 2);
    div.append(strong, pre);
    $("state-view").append(div);
  });
  $("announcement").textContent =
    `${t.title}, ${variant} trace. Step ${step} of ${t.events.length}. Event order ${status(order, index)}. Provenance bound ${status(bound, index)}.`;
}
function results() {
  const monitors = data.summary.monitors;
  $("caught-order").textContent = `${monitors.event_order.total.caught}/60`;
  $("caught-bound").textContent =
    `${monitors.provenance_bound.total.caught}/60`;
  const x0 = 205,
    length = 610;
  let svg =
    '<title id="chart-title">Violations caught by family: event order 10, 0, 0, 10, 0, 3; provenance bound 10 in every family. Ten violations per family.</title><defs><pattern id="reserved" width="5" height="5" patternUnits="userSpaceOnUse"><path d="M0 5 5 0" stroke="#56636a" stroke-width="1"/></pattern></defs>';
  familyNames.forEach((name, i) => {
    const y = 48 + i * 71,
      a = monitors.event_order.families[name].caught,
      b = monitors.provenance_bound.families[name].caught;
    svg += `<text x="0" y="${y + 6}" font-size="12" fill="#151d23">${labels[name]}</text><path d="M${x0} ${y + 3}h${length}" stroke="#d5d9d0" stroke-width="13"/><path d="M${x0} ${y + 24}h${length}" stroke="#d5d9d0" stroke-width="13"/><path d="M${x0} ${y + 3}h${(length * a) / 10}" stroke="#b46b30" stroke-width="13"/><path d="M${x0} ${y + 24}h${(length * b) / 10}" stroke="#426a53" stroke-width="13"/><text x="${x0 + length + 16}" y="${y + 7}" font-size="12" fill="#151d23">${a}/10</text><text x="${x0 + length + 16}" y="${y + 28}" font-size="12" fill="#151d23">${b}/10</text>`;
    if (["refresh", "composed"].includes(name))
      svg += `<rect x="0" y="${y + 18}" width="24" height="8" fill="url(#reserved)"/><text x="31" y="${y + 26}" font-size="9" fill="#56636a">reserved</text>`;
  });
  svg +=
    '<rect x="205" y="0" width="10" height="10" fill="#b46b30"/><text x="222" y="10" font-size="11" fill="#151d23">Event order</text><rect x="365" y="0" width="10" height="10" fill="#426a53"/><text x="382" y="10" font-size="11" fill="#151d23">Provenance bound</text>';
  $("family-chart").setAttribute("viewBox", "0 0 890 465");
  $("family-chart").innerHTML = svg;
  for (const split of ["development", "heldout"])
    for (const [key, label] of [
      ["event_order", "Event order"],
      ["provenance_bound", "Provenance bound"],
    ]) {
      const r = monitors[key].splits[split];
      const tr = document.createElement("tr");
      for (const value of [
        `${split === "heldout" ? "Reserved" : "Development"} / ${label}`,
        `${r.caught}/${r.violations}`,
        `${r.admitted_violations}/${r.violations}`,
        `${r.false_blocks}/${r.legal}`,
      ]) {
        const td = document.createElement("td");
        td.textContent = value;
        tr.append(td);
      }
      $("result-table").append(tr);
    }
  for (const name of familyNames)
    for (const [key, label] of [
      ["event_order", "Event order"],
      ["provenance_bound", "Provenance bound"],
    ]) {
      const r = monitors[key].families[name];
      const tr = document.createElement("tr");
      for (const value of [
        `${labels[name]} / ${label}`,
        `${r.caught}/${r.violations}`,
        `${r.admitted_violations}/${r.violations}`,
        `${r.false_blocks}/${r.legal}`,
      ]) {
        const td = document.createElement("td");
        td.textContent = value;
        tr.append(td);
      }
      $("result-table").append(tr);
    }
  $("timing-copy").textContent =
    Object.entries(monitors)
      .map(
        ([name, r]) =>
          `${name === "event_order" ? "Event order" : "Provenance bound"}: p50 ${(r.timing.p50_trace_ns / 1000).toFixed(2)} μs / p95 ${(r.timing.p95_trace_ns / 1000).toFixed(2)} μs per trace.`,
      )
      .join(" ") +
    " 200 measured passes after 20 warmups; 24,000 samples per monitor.";
}
function wireControls() {
  $("variant").onclick = (event) => {
    const button = event.target.closest("button[data-value]");
    if (button) {
      variant = button.dataset.value;
      select(pairId);
    }
  };
  $("search").oninput = caseList;
  $("reset").onclick = () => {
    $("search").value = "";
    caseList();
    $("search").focus();
  };
  $("next").onclick = () => {
    stop();
    step = Math.min(step + 1, trace().events.length);
    render();
  };
  $("prev").onclick = () => {
    stop();
    step = Math.max(step - 1, 0);
    render();
  };
  $("restart").onclick = () => {
    stop();
    step = 0;
    render();
  };
  $("play").onclick = () => {
    if (timer) {
      stop();
      return;
    }
    if (step === trace().events.length) step = 0;
    step++;
    render();
    $("play").textContent = "Pause trace";
    timer = setInterval(() => {
      if (step >= trace().events.length) {
        stop();
        return;
      }
      step++;
      render();
      if (step === trace().events.length) stop();
    }, 800);
  };
  $("show-event").onclick = () => {
    const open = $("show-event").getAttribute("aria-expanded") === "true";
    $("show-event").setAttribute("aria-expanded", String(!open));
    $("event-code").hidden = open;
  };
  $("motion").onclick = () => setMotion(!motion);
}
function adaptType() {
  document.documentElement.classList.toggle(
    "large-type",
    parseFloat(
      getComputedStyle(document.documentElement).getPropertyValue(
        "--font-scale",
      ),
    ) >= 1.5,
  );
}
document.addEventListener("ui-font-scale", adaptType);
document.addEventListener("ui-content-restored", () => {
  stop();
  wireControls();
  familyButtons();
  caseList();
  render();
  setMotion(motion);
  adaptType();
});
reduced.addEventListener("change", () => setMotion(!reduced.matches));
wireControls();
adaptType();
setMotion(motion);
familyButtons();
caseList();
render();
results();
