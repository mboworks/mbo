// SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
// SPDX-License-Identifier: Apache-2.0

export const COLORS = [
  "#245bd6",
  "#bf3e33",
  "#14806b",
  "#bd7800",
  "#7e4ec4",
  "#00879c",
  "#b83a81",
  "#516079",
  "#6e8c16",
  "#8e5a20",
  "#111827",
  "#a44b24",
  "#19704b",
  "#68569d",
  "#a22d55",
  "#246b80",
  "#286d80",
  "#816e16",
  "#a3486a",
  "#25714e",
  "#664d91",
  "#a06930",
  "#395fa5",
  "#805f50",
];

export function normalizeState(data, input = {}) {
  const profile = Object.hasOwn(data.profiles, input.profile)
    ? input.profile
    : Object.keys(data.profiles)[0];
  const names = Object.keys(data.profiles[profile].algorithms);
  const defaults =
    data.default_selected ||
    names.filter((name) => name === "fambo" || name.startsWith("tembo_"));
  const selected = names.filter((name) =>
    (Array.isArray(input.selected) ? input.selected : defaults).includes(name),
  );
  let minimum = Math.max(1, Math.min(4096, Number(input.minimum) || 1));
  let maximum = Math.max(1, Math.min(4096, Number(input.maximum) || 4096));
  if (minimum > maximum) {
    minimum = 1;
    maximum = 4096;
  }
  const choose = (value, choices, fallback) =>
    choices.includes(value) ? value : fallback;
  return {
    profile,
    selected,
    minimum,
    maximum,
    metric: choose(input.metric, ["cpu", "throughput"], "cpu"),
    mode: choose(input.mode, ["absolute", "relative"], "absolute"),
    workload: choose(input.workload, ["exact", "short", "web"], "exact"),
    scale: choose(input.scale, ["auto", "linear", "log"], "auto"),
    baseline: choose(input.baseline, [...names, "fastest"], "fambo"),
    highlight: choose(
      input.highlight,
      [...selected, "none"],
      selected.includes("fambo") ? "fambo" : "none",
    ),
  };
}

export function decodeState(data, hash) {
  const params = new URLSearchParams(hash.replace(/^#/, ""));
  const input = Object.fromEntries(params);
  if (params.has("selected"))
    input.selected = params.get("selected").split(",").filter(Boolean);
  return normalizeState(data, input);
}

export function encodeState(state) {
  return new URLSearchParams({
    ...state,
    selected: state.selected.join(","),
  }).toString();
}

export const geometricMean = (values) =>
  Math.exp(
    values.reduce((sum, value) => sum + Math.log(value), 0) / values.length,
  );

export function buildView(data, input) {
  const state = normalizeState(data, input);
  const profile = data.profiles[state.profile];
  const metricKey = state.metric === "cpu" ? "cpu_ns" : "gib_per_second";
  const series = state.selected.map((name) => ({
    name,
    color:
      COLORS[Object.keys(profile.algorithms).indexOf(name) % COLORS.length],
    points: profile.algorithms[name][state.workload]
      .filter(
        (point) => point.bytes >= state.minimum && point.bytes <= state.maximum,
      )
      .map((point) => ({
        ...point,
        raw: point[metricKey],
        value: point[metricKey],
      })),
  }));
  const reference = new Map(
    (profile.algorithms[state.baseline]?.[state.workload] || []).map(
      (point) => [point.bytes, point[metricKey]],
    ),
  );
  if (state.mode === "relative") {
    for (const line of series) {
      for (const point of line.points) {
        const peers = series
          .map(
            (other) =>
              other.points.find((peer) => peer.bytes === point.bytes)?.raw,
          )
          .filter(Number.isFinite);
        const base =
          state.baseline === "fastest"
            ? state.metric === "cpu"
              ? Math.min(...peers)
              : Math.max(...peers)
            : reference.get(point.bytes);
        if (!(base > 0) || !Number.isFinite(point.raw))
          throw new Error(
            "The comparison requires positive matched measurements.",
          );
        point.value = (100 * point.raw) / base;
      }
    }
  }
  const rankings = series
    .filter((line) => line.points.length)
    .map((line) => ({
      name: line.name,
      mean: geometricMean(line.points.map((point) => point.value)),
      rawMean: geometricMean(line.points.map((point) => point.raw)),
      count: line.points.length,
    }))
    .sort((left, right) =>
      state.metric === "cpu" ? left.mean - right.mean : right.mean - left.mean,
    );
  const unit = state.metric === "cpu" ? "CPU ns / hash" : "GiB / second";
  return {
    state,
    title: data.title,
    profile,
    series,
    rankings,
    unit: state.mode === "absolute" ? unit : "%",
    yLabel:
      state.mode === "absolute"
        ? unit
        : `${state.metric === "cpu" ? "CPU time" : "Throughput"} / ${state.baseline === "fastest" ? "fastest selected" : state.baseline} (%)`,
    xLabel:
      state.workload === "exact"
        ? "Key length (bytes)"
        : "Maximum key length (bytes)",
    direction:
      state.metric === "cpu"
        ? "Lower is less CPU time."
        : "Higher is more bytes per second.",
  };
}

export function csvText(view) {
  const rows = [
    [
      "algorithm",
      "workload",
      "bytes",
      "cpu_ns",
      "gib_per_second",
      "displayed_value",
      "displayed_unit",
    ],
  ];
  for (const line of view.series)
    for (const point of line.points) {
      rows.push([
        line.name,
        view.state.workload,
        point.bytes,
        point.cpu_ns,
        point.gib_per_second,
        point.value,
        view.unit,
      ]);
    }
  const cell = (value) =>
    /[",\n]/.test(String(value))
      ? `"${String(value).replaceAll('"', '""')}"`
      : String(value);
  return rows.map((row) => row.map(cell).join(",")).join("\n") + "\n";
}

const escapeHtml = (value) =>
  String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
const format = (value) =>
  Number(value).toLocaleString("en", { maximumSignificantDigits: 5 });
const logTicks = (minimum, maximum) => {
  const result = [];
  for (
    let exponent = Math.floor(Math.log10(minimum));
    exponent <= Math.ceil(Math.log10(maximum));
    exponent++
  ) {
    for (const multiple of [1, 2, 5]) {
      const value = multiple * 10 ** exponent;
      if (value >= minimum && value <= maximum) result.push(value);
    }
  }
  return result;
};

export function chartGeometry(view) {
  const points = view.series.flatMap((line) => line.points);
  if (!points.length) return null;
  const xs = points.map((point) => point.bytes),
    ys = points.map((point) => point.value);
  const xMin = Math.min(...xs),
    xMax = Math.max(...xs);
  const logarithmic =
    view.state.scale === "log" ||
    (view.state.scale === "auto" &&
      view.state.metric === "cpu" &&
      view.state.mode === "absolute");
  let yMin = logarithmic ? Math.min(...ys) * 0.9 : 0;
  let yMax = Math.max(...ys) * 1.05;
  if (view.state.mode === "relative") {
    yMin = Math.min(...ys, 100) * 0.95;
    yMax = Math.max(...ys, 100) * 1.05;
  }
  const transform = (value) => (logarithmic ? Math.log10(value) : value);
  // Keep drawing coordinates stable across JS engines; data and CSV retain the measurements.
  const pixel = (value) => Number(value.toFixed(3));
  return {
    width: 1000,
    height: Math.max(540, 90 + view.series.length * 21),
    left: 76,
    right: 804,
    top: 64,
    bottom: 470,
    xMin,
    xMax,
    yMin,
    yMax,
    logarithmic,
    x: (value) =>
      pixel(
        76 +
          ((Math.log10(value) - Math.log10(xMin)) /
            (Math.log10(xMax) - Math.log10(xMin) || 1)) *
            728,
      ),
    y: (value) =>
      pixel(
        470 -
          ((transform(value) - transform(yMin)) /
            (transform(yMax) - transform(yMin) || 1)) *
            406,
      ),
    ticks: logarithmic
      ? logTicks(yMin, yMax)
      : Array.from(
          { length: 6 },
          (_, index) => yMin + ((yMax - yMin) * index) / 5,
        ),
  };
}

export function renderSvg(view) {
  const geometry = chartGeometry(view);
  if (!geometry) return "";
  const { x, y, left, right, top, bottom, width, height } = geometry;
  const svg = [
    `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${height}" width="${width}" height="${height}" font-family="system-ui,sans-serif" role="img" aria-label="${escapeHtml(view.yLabel)}">`,
    `<rect width="${width}" height="${height}" fill="white"/>`,
    `<text x="500" y="23" text-anchor="middle" font-size="14" font-weight="650" fill="#18263a">${escapeHtml(view.title || "Fambo comparisons")} / ${escapeHtml(view.profile.label)}</text>`,
    `<text x="500" y="44" text-anchor="middle" font-size="11" fill="#607087">${escapeHtml(view.direction)} ${escapeHtml(view.state.workload)} workload; nine rounds.</text>`,
  ];
  for (const tick of geometry.ticks) {
    svg.push(
      `<line x1="${left}" y1="${y(tick)}" x2="${right}" y2="${y(tick)}" stroke="#e7ecf4"/>`,
      `<text x="${left - 8}" y="${y(tick) + 4}" text-anchor="end" font-size="10" fill="#607087">${format(tick)}</text>`,
    );
  }
  const xTicks = [
    ...new Set([
      geometry.xMin,
      ...[1, 4, 16, 64, 256, 1024, 4096].filter(
        (value) =>
          value > geometry.xMin &&
          value < geometry.xMax &&
          x(value) - x(geometry.xMin) > 35 &&
          x(geometry.xMax) - x(value) > 35,
      ),
      geometry.xMax,
    ]),
  ];
  for (const tick of xTicks) {
    svg.push(
      `<line x1="${x(tick)}" y1="${top}" x2="${x(tick)}" y2="${bottom}" stroke="#f0f3f8"/>`,
      `<text x="${x(tick)}" y="${bottom + 20}" text-anchor="middle" font-size="10" fill="#607087">${format(tick)}</text>`,
    );
  }
  if (view.state.mode === "relative")
    svg.push(
      `<line x1="${left}" y1="${y(100)}" x2="${right}" y2="${y(100)}" stroke="#aab6c6" stroke-dasharray="5 4"/>`,
    );
  const ordered = [...view.series].sort(
    (a, b) =>
      Number(a.name === view.state.highlight) -
      Number(b.name === view.state.highlight),
  );
  for (const line of ordered) {
    const selected = line.name === view.state.highlight,
      muted = view.state.highlight !== "none" && !selected;
    svg.push(
      `<polyline data-algorithm="${escapeHtml(line.name)}" points="${line.points.map((point) => `${x(point.bytes)},${y(point.value)}`).join(" ")}" fill="none" stroke="${muted ? "#94a3b8" : line.color}" opacity="${muted ? 0.3 : 1}" stroke-width="${selected ? 3.5 : 1.6}"/>`,
    );
    if (line.points.length === 1)
      svg.push(
        `<circle cx="${x(line.points[0].bytes)}" cy="${y(line.points[0].value)}" r="3" fill="${line.color}"/>`,
      );
  }
  view.series.forEach((line, index) =>
    svg.push(
      `<g data-highlight="${escapeHtml(line.name)}" style="cursor:pointer"><rect x="818" y="${65 + index * 21}" width="174" height="20" fill="transparent"/><line x1="825" y1="${75 + index * 21}" x2="841" y2="${75 + index * 21}" stroke="${line.color}" stroke-width="${line.name === view.state.highlight ? 3.5 : 1.6}"/><text x="847" y="${79 + index * 21}" font-size="11" font-weight="${line.name === view.state.highlight ? 700 : 400}" fill="${line.name === view.state.highlight ? line.color : "#607087"}">${escapeHtml(line.name)}</text></g>`,
    ),
  );
  svg.push(
    `<text x="440" y="514" text-anchor="middle" font-size="11" fill="#18263a">${escapeHtml(view.xLabel)} / logarithmic scale</text>`,
    `<text x="17" y="267" transform="rotate(-90 17 267)" text-anchor="middle" font-size="11" fill="#18263a">${escapeHtml(view.yLabel)} / ${geometry.logarithmic ? "logarithmic" : "linear"} scale</text>`,
    `<text x="76" y="535" font-size="9" fill="#607087">${escapeHtml(view.profile.revision.slice(0, 12))} / CPU: mean fastest 3; throughput: mean highest 3.</text>`,
    "</svg>",
  );
  return svg.join("\n");
}

function startVisualizer(data) {
  const element = (id) => document.getElementById(id);
  if (data.title) {
    document.title = data.title;
    document.querySelector("h1").textContent = data.title;
  }
  element("quality-note").textContent = data.quality_note || "";
  const fields = [
    "profile",
    "metric",
    "mode",
    "workload",
    "baseline",
    "highlight",
    "minimum",
    "maximum",
    "scale",
  ];
  const options = (select, entries) =>
    select.replaceChildren(
      ...entries.map(([value, label]) => {
        const option = document.createElement("option");
        option.value = value;
        option.textContent = label;
        return option;
      }),
    );
  options(
    element("profile"),
    Object.entries(data.profiles).map(([id, profile]) => [id, profile.label]),
  );
  for (const group of data.groups) {
    const fieldset = document.createElement("fieldset"),
      legend = document.createElement("legend");
    const choices = document.createElement("div");
    choices.className = "choices";
    if (group.algorithms.length > 3) fieldset.className = "wide";
    legend.textContent = group.label;
    fieldset.append(legend, choices);
    for (const name of group.algorithms) {
      const label = document.createElement("label"),
        checkbox = document.createElement("input");
      checkbox.type = "checkbox";
      checkbox.value = name;
      checkbox.name = "algorithm";
      label.append(checkbox, document.createTextNode(name));
      choices.append(label);
    }
    element("algorithms").append(fieldset);
  }
  let state = decodeState(data, location.hash),
    view;
  const tooltip = element("tooltip");
  const update = (input) => {
    state = normalizeState(data, input);
    view = buildView(data, state);
    const names = Object.keys(view.profile.algorithms);
    options(element("baseline"), [
      ["fastest", "Fastest"],
      ...names.map((name) => [name, name]),
    ]);
    options(element("highlight"), [
      ["none", "None: show all colors"],
      ...state.selected.map((name) => [name, name]),
    ]);
    for (const field of fields) {
      const control = element(field);
      control.value = state[field];
      if (control.selectedOptions)
        control.title = control.selectedOptions[0]?.textContent || "";
    }
    element("baseline").disabled = state.mode !== "relative";
    for (const checkbox of element("algorithms").querySelectorAll("input"))
      checkbox.checked = state.selected.includes(checkbox.value);
    const pointCount = view.series[0]?.points.length || 0;
    element("message").textContent = !state.selected.length
      ? "Select at least one algorithm."
      : !pointCount
        ? "No measured sizes fall in this range."
        : "";
    element("chart").innerHTML = renderSvg(view);
    element("export-svg").disabled = !pointCount;
    element("export-csv").disabled = !pointCount;
    element("direction").textContent =
      view.direction +
      (state.mode === "relative"
        ? state.baseline === "fastest"
          ? " 100% is fastest selected at each point."
          : ` 100% is ${state.baseline}.`
        : "");
    element("provenance").textContent =
      `${view.profile.label} / ${data.algorithms.length} algorithms / 64 exact lengths / nine rounds`;
    element("source").textContent =
      `Measured ${view.profile.measured.slice(0, 10)} from revision ${view.profile.revision.slice(0, 12)}. Captures and source hashes are retained in the comparison report.`;
    const headers = [
      "Algorithm",
      "Samples",
      `Geometric mean (${view.unit})`,
      state.metric === "cpu" ? "Extra CPU vs fastest" : "Throughput vs fastest",
    ];
    const header = document.createElement("tr");
    for (const label of headers) {
      const cell = document.createElement("th");
      cell.scope = "col";
      cell.textContent = label;
      header.append(cell);
    }
    element("ranking").tHead.replaceChildren(header);
    const rows = view.rankings.map((row) => {
      const tr = document.createElement("tr");
      if (row.name === state.highlight) tr.className = "selected";
      const label = document.createElement("td"),
        button = document.createElement("button");
      button.type = "button";
      button.textContent = row.name;
      button.setAttribute("aria-label", `Highlight ${row.name}`);
      button.addEventListener("click", () =>
        update({ ...state, highlight: row.name }),
      );
      label.append(button);
      tr.append(label);
      const delta = 100 * (row.mean / view.rankings[0].mean - 1);
      for (const value of [
        String(row.count),
        format(row.mean),
        `${delta >= 0 ? "+" : ""}${delta.toFixed(2)}%`,
      ]) {
        const cell = document.createElement("td");
        cell.textContent = value;
        tr.append(cell);
      }
      return tr;
    });
    element("ranking").tBodies[0].replaceChildren(...rows);
    tooltip.hidden = true;
    history.replaceState(null, "", `#${encodeState(state)}`);
  };
  const readControls = (event) => {
    event.preventDefault();
    const form = element("controls");
    element("maximum").setCustomValidity(
      Number(element("minimum").value) > Number(element("maximum").value)
        ? "Maximum bytes must be at least the minimum."
        : "",
    );
    if (!form.reportValidity()) return;
    update({
      ...Object.fromEntries(
        fields.map((field) => [field, element(field).value]),
      ),
      selected: [
        ...element("algorithms").querySelectorAll("input:checked"),
      ].map((input) => input.value),
    });
  };
  element("controls").addEventListener("change", readControls);
  element("controls").addEventListener("submit", readControls);
  element("algorithms").addEventListener("change", readControls);
  for (const button of document.querySelectorAll("[data-group]"))
    button.addEventListener("click", () => {
      const group = button.dataset.group;
      const selected = data.algorithms.filter(
        (name) =>
          group === "all" ||
          (group === "tembo" &&
            (name === "fambo" || name.startsWith("tembo_"))) ||
          (group === "references" && !name.startsWith("tembo_")),
      );
      update({ ...state, selected });
    });
  element("reset").addEventListener("click", () => update({}));
  element("chart").addEventListener("click", (event) => {
    const legend = event.target.closest("[data-highlight]");
    if (legend) update({ ...state, highlight: legend.dataset.highlight });
  });
  element("chart").addEventListener("pointermove", (event) => {
    const svg = element("chart").querySelector("svg"),
      geometry = chartGeometry(view);
    if (!svg || !geometry) return;
    const box = svg.getBoundingClientRect();
    const position = {
      x: ((event.clientX - box.left) / box.width) * geometry.width,
      y: ((event.clientY - box.top) / box.height) * geometry.height,
    };
    if (
      position.x < geometry.left ||
      position.x > geometry.right ||
      position.y < geometry.top ||
      position.y > geometry.bottom
    ) {
      tooltip.hidden = true;
      return;
    }
    const closest = view.series[0].points.reduce((best, point) =>
      Math.abs(geometry.x(point.bytes) - position.x) <
      Math.abs(geometry.x(best.bytes) - position.x)
        ? point
        : best,
    );
    const rows = view.series.map((line) => ({
      name: line.name,
      point: line.points.find((point) => point.bytes === closest.bytes),
    }));
    tooltip.innerHTML = `<strong>${closest.bytes} bytes</strong><table>${rows.map(({ name, point }) => `<tr><td>${escapeHtml(name)}</td><td>${format(point.value)} ${escapeHtml(view.unit)}</td></tr>`).join("")}</table>`;
    tooltip.hidden = false;
    tooltip.style.left = `${Math.min(event.clientX + 15, innerWidth - tooltip.offsetWidth - 12)}px`;
    tooltip.style.top = `${Math.min(event.clientY + 15, innerHeight - tooltip.offsetHeight - 12)}px`;
  });
  element("chart").addEventListener("pointerleave", () => {
    tooltip.hidden = true;
  });
  const download = (contents, type, extension) => {
    const url = URL.createObjectURL(new Blob([contents], { type })),
      anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = `fambo-${state.profile}-${state.metric}-${state.mode}-${state.workload}.${extension}`;
    document.body.append(anchor);
    anchor.click();
    anchor.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  };
  element("export-svg").addEventListener("click", () =>
    download(renderSvg(view), "image/svg+xml", "svg"),
  );
  element("export-csv").addEventListener("click", () =>
    download(csvText(view), "text/csv", "csv"),
  );
  window.addEventListener("hashchange", () =>
    update(decodeState(data, location.hash)),
  );
  update(state);
}

if (typeof document !== "undefined")
  startVisualizer(
    JSON.parse(document.getElementById("measurement-data").textContent),
  );
