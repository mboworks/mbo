// SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
// SPDX-License-Identifier: Apache-2.0
import assert from "node:assert/strict";
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { createServer } from "node:http";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { gzipSync, gunzipSync } from "node:zlib";
import { fileURLToPath } from "node:url";
import { chromium } from "playwright";
import {
  availableNames,
  CONFIDENCE_T,
  intervalBounds,
  buildView,
  buildConfigurationView,
  changeView,
  buildComparison,
  comparisonByteRange,
  comparisonConfigs,
  comparisonCsv,
  decodePayload,
  chartGeometry,
  smoothPoints,
  rangeSeries,
  renderRangeBands,
  chartOptionsText,
  linearAxis,
  hoveredAlgorithm,
  completeViewerHref,
  csvText,
  decodeState,
  encodeSavedUi,
  decodeSavedUi,
  encodeState,
  normalizeState,
  loadProfileMeasurements,
  profileViewerHref,
  renderSvg,
} from "../../mbo/hash/measurements/visualizer/viewer.mjs";

const measurementRoot = new URL(
  "../../mbo/hash/measurements/",
  import.meta.url,
);
let retainedBundle;
function bundleData() {
  return (retainedBundle ||= JSON.parse(
    gunzipSync(
      readFileSync(
        new URL("hash_all_20261231/measurements.json.gz", measurementRoot),
      ),
    ),
  ));
}
async function localData(url) {
  const html = readFileSync(url, "utf8");
  const tag = html.match(
    /<script[^>]+id="measurement-data"[^>]*>([\s\S]*?)<\/script>/,
  );
  const data = await decodePayload(
    tag[1],
    tag[0].includes('data-encoding="gzip-base64"') ? "gzip-base64" : undefined,
  );
  for (const name of Object.keys(data.profiles))
    await loadProfileMeasurements(data, name, url.href, async (file) => {
      const text = readFileSync(new URL(file, url), "utf8");
      const match = text.match(/MBO_HASH_CHUNKS\["([a-f0-9]+)"\] = "(.*?)";/);
      (globalThis.MBO_HASH_CHUNKS ||= {})[match[1]] = match[2];
    });
  return data;
}
async function settle(page) {
  await page.waitForFunction(() => {
    const controls = document.querySelector("#controls"),
      chart = document.querySelector("#chart");
    return controls && !controls.inert && chart && !chart.hidden;
  });
}
async function canonicalProfile(page, name) {
  const bundle = bundleData();
  const reference = bundle.views[page].profiles[name].reference;
  return (
    await decodePayload(
      JSON.stringify({
        profiles: { [name]: bundle.catalog.profiles[reference] },
      }),
    )
  ).profiles[name];
}

const cases = (cpu, speed) =>
  [16, 64, 128].map((bytes, index) => ({
    bytes,
    cpu_ns: cpu * (index + 1),
    gib_per_second: speed * (index + 1),
  }));
const fixture = {
  algorithms: ["fambo", "tembo_3_4"],
  groups: [],
  profiles: {
    test: {
      label: "Fixture",
      revision: "abcdef123456",
      measured: "2026-12-29",
      algorithms: {
        fambo: { exact: cases(2, 4), short: cases(2, 4), web: cases(2, 4) },
        tembo_3_4: { exact: cases(4, 8), short: cases(4, 8), web: cases(4, 8) },
      },
    },
  },
};

function sampleFixture() {
  const data = structuredClone(fixture);
  data.sample_choices = ["3", "5", "7", "9", "all"];
  const stats = (times, speeds) =>
    [16, 64, 128].map((bytes, index) => ({
      bytes,
      cpu_best3_ns: times[0] * (index + 1),
      cpu_best5_ns: times[1] * (index + 1),
      cpu_ns: times[2] * (index + 1),
      cpu_best9_ns: times[3] * (index + 1),
      mean_cpu_ns: times[4] * (index + 1),
      gib_best3_per_second: speeds[0] * (index + 1),
      gib_best5_per_second: speeds[1] * (index + 1),
      gib_per_second: speeds[2] * (index + 1),
      gib_best9_per_second: speeds[3] * (index + 1),
      mean_gib_per_second: speeds[4] * (index + 1),
    }));
  const profile = data.profiles.test;
  profile.optimization = "O2";
  profile.profile_family = "test";
  profile.aggregation = { repetitions: 11, kept: 7 };
  profile.algorithms.fambo = Object.fromEntries(
    ["exact", "short", "web"].map((workload) => [
      workload,
      stats([1, 2, 3, 4, 9], [9, 8, 7, 6, 5]),
    ]),
  );
  profile.algorithms.tembo_3_4 = Object.fromEntries(
    ["exact", "short", "web"].map((workload) => [
      workload,
      stats([2, 3, 4, 5, 6], [15, 14, 13, 12, 7]),
    ]),
  );
  const optimized = structuredClone(profile);
  optimized.optimization = "O3";
  for (const workloads of Object.values(optimized.algorithms))
    for (const points of Object.values(workloads))
      for (const point of points)
        for (const key of Object.keys(point))
          if (key.startsWith("cpu_") || key === "mean_cpu_ns")
            point[key] *= 0.5;
          else if (key.includes("gib_")) point[key] *= 2;
  data.profiles["test-o3"] = optimized;
  return data;
}

function confidenceFixture() {
  const data = sampleFixture();
  data.default_selected = data.algorithms;
  data.groups = [
    { id: "all", label: "Algorithms", algorithms: data.algorithms },
  ];
  for (const profile of Object.values(data.profiles)) {
    profile.confidence_interval = {
      method: "student-t",
      degrees_of_freedom: 10,
      repetitions: 11,
      mean: "all",
    };
    for (const workloads of Object.values(profile.algorithms))
      for (const points of Object.values(workloads))
        for (const point of points)
          Object.assign(point, {
            cpu_min_ns: point.cpu_ns / 2,
            cpu_max_ns: point.mean_cpu_ns * 2,
            gib_min_per_second: point.mean_gib_per_second / 2,
            gib_max_per_second: point.gib_per_second * 2,
            cpu_standard_error_ns: point.mean_cpu_ns * 0.05,
            gib_standard_error_per_second: point.mean_gib_per_second * 0.05,
            cpu_mean_rounding_ns: 0,
            gib_mean_rounding_per_second: 0,
          });
  }
  return data;
}

async function fixturePage(data, hash, run) {
  const source = (name) =>
    readFileSync(
      new URL(name, new URL("visualizer/", measurementRoot)),
      "utf8",
    );
  const html = source("template.html")
    .replace("/*__STYLE__*/", source("style.css"))
    .replace("/*__SCRIPT__*/", source("viewer.mjs"))
    .replace('"__DATA__"', JSON.stringify(data));
  const server = createServer((_request, response) => {
    response.setHeader("Content-Type", "text/html");
    response.end(html);
  });
  await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
  const browser = await chromium.launch({ headless: true });
  try {
    const page = await browser.newPage({
      viewport: { width: 1920, height: 1000 },
    });
    const errors = [];
    page.on("pageerror", (error) => errors.push(error.message));
    await page.goto(`http://127.0.0.1:${server.address().port}/#${hash}`);
    await page.waitForFunction(
      () => !document.querySelector("#export-comparison").disabled,
    );
    await run(page);
    assert.deepEqual(errors, []);
  } finally {
    await browser.close();
    await new Promise((resolve) => server.close(resolve));
  }
}

function comparisonRangeFixture() {
  const data = structuredClone(fixture);
  data.default_selected = data.algorithms;
  data.groups = [
    { id: "all", label: "Algorithms", algorithms: data.algorithms },
  ];
  const points = (sizes, times) =>
    sizes.map((bytes, index) => ({
      bytes,
      cpu_ns: times[index],
      gib_per_second: 100 / times[index],
    }));
  const workloads = {
    exact: [
      [1, 16, 64, 512],
      [5, 20, 5, 20],
    ],
    short: [
      [8, 16, 64],
      [20, 5, 20],
    ],
    web: [
      [15, 64, 512],
      [5, 20, 5],
    ],
  };
  for (const [name, [sizes, times]] of Object.entries(workloads)) {
    data.profiles.test.algorithms.fambo[name] = points(
      sizes,
      sizes.map(() => 10),
    );
    data.profiles.test.algorithms.tembo_3_4[name] = points(sizes, times);
  }
  return data;
}

test("comparison byte bounds are independent, filter all workloads and omit unavailable coordinates", () => {
  const data = comparisonRangeFixture();
  const state = normalizeState(data, {
    selected: data.algorithms,
    baseline: "fambo",
    minimum: 64,
    maximum: 64,
  });
  const full = buildComparison(data, state);
  assert.equal(state.comparison_minimum, "min");
  assert.equal(state.comparison_maximum, "max");
  assert.deepEqual(full.range.sizes, [1, 8, 15, 16, 64, 512]);
  assert.equal(full.rows[0].workloads.exact.points, 4);
  const boundedState = {
    ...state,
    comparison_minimum: 16,
    comparison_maximum: 64,
  };
  const bounded = buildComparison(data, boundedState);
  const row = bounded.rows.find((row) => row.name === "tembo_3_4");
  assert.equal(row.workloads.exact.points, 2);
  assert.equal(row.workloads.exact.wins, 1);
  assert.equal(row.workloads.short.points, 2);
  assert.equal(row.workloads.short.wins, 1);
  assert.equal(row.workloads.web.points, 1);
  assert.equal(row.workloads.web.wins, 0);
  assert.equal(row.overall_win_percent, 100 / 3);
  const large = buildComparison(data, {
    ...state,
    comparison_minimum: 512,
    comparison_maximum: 512,
  });
  const largeRow = large.rows.find((row) => row.name === "tembo_3_4");
  assert.equal(largeRow.workloads.short.points, 0);
  assert.equal(largeRow.workloads.short.ratio, null);
  assert.equal(largeRow.overall, 1);
  assert.equal(largeRow.overall_win_percent, 50);
  assert.match(comparisonCsv(large), /minimum_comparison_bytes/);
  assert.match(comparisonCsv(large), /"512","512"/);
  assert.ok(!/NaN|Infinity|"null"/.test(comparisonCsv(large)));
  assert.equal(
    buildComparison(data, {
      ...state,
      comparison_minimum: 65,
      comparison_maximum: 100,
    }).rows.length,
    0,
  );
  const noShort = buildComparison(data, {
    ...state,
    comparison_minimum: 512,
    rank_top: "1",
    table_sort: "short",
  });
  assert.equal(noShort.rows.length, 0);
  assert.equal(noShort.empty_range, true);
  const rate = buildComparison(data, {
    ...boundedState,
    metric: "throughput",
  }).rows.find((row) => row.name === "tembo_3_4");
  assert.equal(rate.workloads.exact.wins, 1);
  assert.equal(rate.workloads.short.wins, 1);
  assert.equal(rate.workloads.web.wins, 0);
  const roundtrip = normalizeState(data, boundedState);
  assert.deepEqual(decodeState(data, "#" + encodeState(roundtrip)), roundtrip);
  assert.deepEqual(
    decodeSavedUi(data, encodeSavedUi(data, roundtrip)).state,
    roundtrip,
  );
  data.profiles.other = structuredClone(data.profiles.test);
  for (const workloads of Object.values(data.profiles.other.algorithms))
    for (const [workload, points] of Object.entries(workloads))
      workloads[workload] = points.filter((point) => point.bytes < 512);
  for (const profile of Object.values(data.profiles))
    profile.profile_family = "same";
  const partial = buildComparison(data, {
    ...state,
    view: "matrix",
    configs: ["test", "other"],
    comparison_minimum: 512,
  });
  assert.equal(partial.rows[0].workloads.exact.configurations, 1);
  assert.equal(partial.rows[0].overall_configurations, 1);
  assert.ok(!/NaN|Infinity|"null"/.test(comparisonCsv(partial)));
});

test("comparison sliders cover the full measured range, remain separate from chart bounds and persist", async () => {
  await fixturePage(
    comparisonRangeFixture(),
    "view=matrix&selected=fambo,tembo_3_4&baseline=fambo&minimum=64&maximum=64",
    async (page) => {
      assert.equal(await page.locator("#comparison-minimum").inputValue(), "1");
      assert.equal(
        await page.locator("#comparison-maximum").inputValue(),
        "512",
      );
      const row = page.locator(
        '#comparison-table tr[data-algorithm="tembo_3_4"]',
      );
      const slider = async (end, index) => {
        await page
          .locator("#comparison-" + end + "-slider")
          .evaluate((item, value) => {
            item.value = value;
            item.dispatchEvent(new Event("input", { bubbles: true }));
            item.dispatchEvent(new Event("change", { bubbles: true }));
          }, String(index));
        await page.waitForFunction(
          () => !document.querySelector("#export-comparison").disabled,
        );
      };
      await slider("minimum", 3);
      await slider("maximum", 4);
      assert.equal(
        await page.locator("#comparison-minimum").inputValue(),
        "16",
      );
      assert.equal(
        await page.locator("#comparison-maximum").inputValue(),
        "64",
      );
      assert.equal(
        await row
          .locator("td")
          .nth(1)
          .locator("small")
          .first()
          .getAttribute("title"),
        "1 of 2 measurement points won",
      );
      assert.equal(
        await row
          .locator("td")
          .nth(2)
          .locator("small")
          .first()
          .getAttribute("title"),
        "0 of 1 measurement points won",
      );
      assert.equal(
        await row
          .locator("td")
          .nth(3)
          .locator("small")
          .first()
          .getAttribute("title"),
        "1 of 2 measurement points won",
      );
      await page.locator("#comparison-minimum").fill("512");
      await page.locator("#comparison-minimum").press("Tab");
      assert.equal(
        await page.locator("#comparison-maximum").inputValue(),
        "512",
      );
      assert.match(
        await row.locator("td").nth(3).textContent(),
        /No measurements/,
      );
      assert.equal(await page.locator("#minimum").inputValue(), "64");
      assert.equal(await page.locator("#maximum").inputValue(), "64");
      await page.locator("#comparison-maximum-slider").focus();
      await page.keyboard.press("ArrowLeft");
      await page.waitForFunction(
        () => document.querySelector("#comparison-maximum").value === "64",
      );
      assert.equal(
        await page.locator("#comparison-minimum").inputValue(),
        "64",
      );
      await page.reload();
      await page.waitForFunction(
        () => !document.querySelector("#export-comparison").disabled,
      );
      assert.equal(
        await page.locator("#comparison-minimum").inputValue(),
        "64",
      );
      assert.equal(
        await page.locator("#comparison-maximum").inputValue(),
        "64",
      );
      assert.equal(
        await page
          .locator("#comparison-minimum-slider")
          .getAttribute("aria-valuetext"),
        "64 bytes",
      );
      await page.locator("#comparison-full-range").click();
      await page.waitForFunction(
        () => !document.querySelector("#export-comparison").disabled,
      );
      assert.equal(await page.locator("#comparison-minimum").inputValue(), "1");
      assert.equal(
        await page.locator("#comparison-maximum").inputValue(),
        "512",
      );
      assert.equal(
        await row
          .locator("td")
          .nth(1)
          .locator("small")
          .first()
          .getAttribute("title"),
        "2 of 4 measurement points won",
      );
      await page.locator("#comparison-minimum").fill("17");
      await page.locator("#comparison-minimum").press("Tab");
      await page.locator("#reset").click();
      await page.waitForFunction(
        () => document.querySelector("#comparison-minimum").value === "1",
      );
      assert.equal(
        await page.locator("#comparison-maximum").inputValue(),
        "512",
      );
    },
  );
});

test("comparison byte ranges drive ranked selection and expose empty ranking workloads", async () => {
  await fixturePage(
    comparisonRangeFixture(),
    "view=matrix&selected=fambo,tembo_3_4&baseline=fastest&rank_top=1&table_sort=overall&table_rank=points&comparison_minimum=1&comparison_maximum=1",
    async (page) => {
      assert.equal(
        await page
          .locator("#comparison-table tbody tr")
          .getAttribute("data-algorithm"),
        "tembo_3_4",
      );
      for (const end of ["maximum", "minimum"]) {
        await page.locator("#comparison-" + end).fill("64");
        await page.locator("#comparison-" + end).press("Tab");
      }
      await page.waitForFunction(
        () =>
          document.querySelector("#comparison-table tbody tr")?.dataset
            .algorithm === "fambo",
      );
      await page.locator("#comparison-minimum").fill("512");
      await page.locator("#comparison-minimum").press("Tab");
      await page.selectOption("#table-sort", "short");
      await page.waitForFunction(
        () => document.querySelector("#comparison-table tbody tr") === null,
      );
      assert.match(
        await page.locator("#comparison-status").textContent(),
        /No matched measurements/,
      );
      await page.selectOption("#table-sort", "exact");
      await page.waitForSelector("#comparison-table tbody tr");
      assert.equal(
        await page
          .locator("#comparison-table tbody tr")
          .getAttribute("data-algorithm"),
        "fambo",
      );
    },
  );
});

test("the View banner aligns controls and keeps explanations below them across responsive layouts", async () => {
  await fixturePage(
    confidenceFixture(),
    "selected=fambo,tembo_3_4&view=single",
    async (page) => {
      const aligned = async (withAlgorithm) => {
        const view = await page.locator("#analysis").boundingBox();
        const reset = await page.locator("#reset").boundingBox();
        assert.ok(Math.abs(view.y - reset.y) < 1);
        assert.ok(Math.abs(view.height - reset.height) < 1);
        const description = await page
          .locator("#view-description")
          .boundingBox();
        assert.ok(description.y >= view.y + view.height);
        if (withAlgorithm) {
          const algorithm = await page
            .locator("#chart_algorithm")
            .boundingBox();
          assert.ok(Math.abs(view.y - algorithm.y) < 1);
          assert.ok(Math.abs(view.height - algorithm.height) < 1);
          assert.ok(description.y >= algorithm.y + algorithm.height);
        }
      };
      await aligned(false);
      await page.selectOption("#analysis", "configurations");
      await page.waitForFunction(
        () => document.querySelectorAll("#chart [data-series]").length === 2,
      );
      for (const width of [1920, 1280, 900]) {
        await page.setViewportSize({ width, height: 1080 });
        await aligned(true);
      }
      const description = await page.locator("#view-description").textContent();
      await page.locator("#view-description").evaluate((item) => {
        item.textContent =
          "A deliberately long explanation that wraps beneath the control row. ".repeat(
            8,
          );
      });
      await aligned(true);
      const before = await page.locator(".view-toolbar").boundingBox();
      await page.locator('[data-chart-algorithm="tembo_3_4"]').hover();
      assert.equal(
        (await page.locator(".view-toolbar").boundingBox()).height,
        before.height,
      );
      await aligned(true);
      await page.locator("h1").hover();
      await page.locator("#view-description").evaluate((item, text) => {
        item.textContent = text;
      }, description);
      for (const width of [680, 390]) {
        await page.setViewportSize({ width, height: 1000 });
        await aligned(false);
        const view = await page.locator("#analysis").boundingBox();
        const algorithm = await page.locator("#chart_algorithm").boundingBox();
        const explanation = await page
          .locator("#view-description")
          .boundingBox();
        assert.ok(algorithm.y > view.y + view.height);
        assert.ok(explanation.y >= algorithm.y + algorithm.height);
        assert.ok(
          await page.evaluate(
            () => document.documentElement.scrollWidth <= innerWidth + 1,
          ),
        );
        await page.selectOption("#analysis", "single");
        await aligned(false);
        await page.selectOption("#analysis", "configurations");
      }
    },
  );
});

test("linear X axes use proportional byte spacing, clean ticks and the same measured results", () => {
  const input = {
    selected: fixture.algorithms,
    scale: "linear",
    mode: "absolute",
  };
  const logarithmic = buildView(fixture, input);
  const linear = buildView(fixture, { ...input, x_scale: "linear" });
  const geometry = chartGeometry(linear),
    logGeometry = chartGeometry(logarithmic);
  assert.equal(logarithmic.state.x_scale, "log");
  assert.equal(geometry.xLogarithmic, false);
  assert.equal(logGeometry.xLogarithmic, true);
  assert.equal(geometry.x((geometry.xMin + geometry.xMax) / 2), 440);
  assert.equal(logGeometry.x(Math.sqrt(geometry.xMin * geometry.xMax)), 440);
  assert.notEqual(geometry.x(64), logGeometry.x(64));
  assert.deepEqual(linear.rankings, logarithmic.rankings);
  assert.equal(csvText(linear), csvText(logarithmic));
  assert.equal(geometry.logarithmic, logGeometry.logarithmic);
  assert.equal(geometry.xTicks[0], geometry.xMin);
  assert.equal(geometry.xTicks.at(-1), geometry.xMax);
  assert.ok(geometry.xTicks.every(Number.isInteger));
  assert.match(renderSvg(linear), /Key length \(bytes\) \/ linear scale/);
  assert.match(
    renderSvg(logarithmic),
    /Key length \(bytes\) \/ logarithmic scale/,
  );
  const point = linear.series[0].points[1];
  assert.equal(
    hoveredAlgorithm(
      linear,
      { x: geometry.x(point.bytes), y: geometry.y(point.value) },
      1,
    ),
    "fambo",
  );
  const single = buildView(fixture, {
    ...input,
    x_scale: "linear",
    minimum: 64,
    maximum: 64,
  });
  assert.deepEqual(chartGeometry(single).xTicks, [64]);
  assert.ok(!/NaN|Infinity/.test(renderSvg(single)));
  assert.equal(normalizeState(fixture, { x_scale: "invalid" }).x_scale, "log");
  const saved = normalizeState(fixture, { ...input, x_scale: "linear" });
  assert.deepEqual(
    decodeSavedUi(fixture, encodeSavedUi(fixture, saved)).state,
    saved,
  );
});

test("X-axis selection survives view changes, reloads and SVG export independently of Y", async () => {
  await fixturePage(
    confidenceFixture(),
    "selected=fambo,tembo_3_4&mode=relative&bands=focus",
    async (page) => {
      const line = page.locator(
        '#chart [data-series] polyline[data-algorithm="fambo"]',
      );
      const before = await line.getAttribute("points");
      const rankings = await page.locator("#ranking").textContent();
      assert.equal(await page.locator("#x_scale").inputValue(), "log");
      await page.selectOption("#x_scale", "linear");
      assert.notEqual(await line.getAttribute("points"), before);
      assert.equal(await page.locator("#ranking").textContent(), rankings);
      assert.equal(await page.locator("#scale").inputValue(), "auto");
      assert.match(
        await page.locator('#chart text[x="440"][y="514"]').textContent(),
        /linear scale/,
      );
      const download = page.waitForEvent("download");
      await page.locator("#export-svg").click();
      assert.match(
        readFileSync(await (await download).path(), "utf8"),
        /Key length \(bytes\) \/ linear scale/,
      );
      await page.goto(page.url().split("#")[0]);
      await page.waitForSelector("#chart svg");
      assert.equal(await page.locator("#x_scale").inputValue(), "linear");
      await page.selectOption("#analysis", "configurations");
      await page.waitForFunction(
        () => document.querySelectorAll("#chart [data-series]").length === 2,
      );
      assert.equal(await page.locator("#x_scale").inputValue(), "linear");
      await page.selectOption("#scale", "log");
      assert.equal(await page.locator("#x_scale").inputValue(), "linear");
      await page.selectOption("#x_scale", "log");
      assert.equal(await page.locator("#scale").inputValue(), "log");
      await page.locator("#reset").click();
      await page.waitForSelector("#chart svg");
      assert.equal(await page.locator("#x_scale").inputValue(), "log");
      assert.equal(await page.locator("#scale").inputValue(), "auto");
    },
  );
});

test("bands-only falls back to lines and confidence policy stops when bands are off", async () => {
  const data = confidenceFixture();
  const preferences = {
    selected: data.algorithms,
    best: "7",
    smoothing: "5",
    band_statistic: "confidence",
    bands: "off",
    config_draw: "lines",
  };
  const view = buildView(data, preferences);
  assert.equal(view.state.best, "7");
  assert.equal(view.state.smoothing, "5");
  assert.equal(buildComparison(data, preferences).rows[0].name, "fambo");
  const missing = structuredClone(data);
  for (const profile of Object.values(missing.profiles)) {
    delete profile.confidence_interval;
    for (const workloads of Object.values(profile.algorithms))
      for (const points of Object.values(workloads))
        for (const point of points)
          for (const key of Object.keys(point))
            if (/_(?:min|max|standard_error|mean_rounding)_/.test(key))
              delete point[key];
  }
  for (const mode of ["single", "configurations"]) {
    const input = {
      ...preferences,
      view: mode,
      chart_algorithm: "fambo",
      bands: "focus",
      config_draw: "bands",
      band_statistic: "minmax",
    };
    const fallback =
      mode === "single"
        ? buildView(missing, input)
        : buildConfigurationView(missing, input);
    assert.match(fallback.bandFallback, /Showing lines/);
    assert.equal(fallback.state.config_draw, "lines");
    assert.match(renderSvg(fallback), /<polyline/);
  }
  await fixturePage(
    missing,
    "selected=fambo,tembo_3_4&view=single&config_draw=bands&bands=focus",
    async (page) => {
      assert.equal(
        await page.locator("#chart [data-series] polyline").count(),
        2,
      );
      assert.equal(await page.locator("#config_draw").inputValue(), "bands");
      assert.match(
        await page.locator("#config_draw option:checked").textContent(),
        /showing lines/,
      );
      assert.match(
        await page.locator("#message").textContent(),
        /Showing lines/,
      );
      assert.equal(
        new URLSearchParams(new URL(page.url()).hash.slice(1)).get(
          "config_draw",
        ),
        "bands",
      );
      await page.selectOption("#metric", "throughput");
      assert.match(
        await page.locator("#message").textContent(),
        /Showing lines/,
      );
      await page.selectOption("#config_draw", "lines");
      assert.equal(await page.locator("#bands").inputValue(), "off");
      assert.equal(await page.locator("#message").textContent(), "");
    },
  );
  await fixturePage(
    data,
    "selected=fambo,tembo_3_4&best=7&smoothing=5&band_statistic=confidence&bands=focus",
    async (page) => {
      assert.equal(await page.locator("#best").inputValue(), "7");
      await page.selectOption("#bands", "off");
      assert.equal(await page.locator("#best").inputValue(), "7");
      assert.equal(await page.locator("#smoothing").inputValue(), "5");
      assert.equal(await page.locator("#best").isDisabled(), false);
      assert.equal(await page.locator("#smoothing").isDisabled(), false);
      await page.reload();
      await page.waitForSelector("#chart svg");
      assert.equal(await page.locator("#best").inputValue(), "7");
      await page.selectOption("#config_draw", "both");
      assert.equal(await page.locator("#best").inputValue(), "7");
      assert.equal(await page.locator("#smoothing").inputValue(), "off");
    },
  );
});

test("ranking replaces an excluded pin and table selection follows the header preview", async () => {
  await fixturePage(
    confidenceFixture(),
    "view=configurations&chart_algorithm=tembo_3_4&selected=fambo,tembo_3_4&highlight=fambo",
    async (page) => {
      const selected = () =>
        page
          .locator("#comparison-table tr.selected")
          .getAttribute("data-algorithm");
      assert.equal(await selected(), "tembo_3_4");
      const toolbar = await page.locator(".view-toolbar").boundingBox();
      await page.locator('[data-chart-algorithm="fambo"]').hover();
      assert.equal(
        (await page.locator(".view-toolbar").boundingBox()).height,
        toolbar.height,
      );
      assert.equal(
        await page.locator("#chart_algorithm").inputValue(),
        "fambo",
      );
      assert.equal(await selected(), "fambo");
      assert.match(
        await page.locator("#algorithm-preview").textContent(),
        /saved algorithm: tembo_3_4/,
      );
      await page.locator("h1").hover();
      assert.equal(await selected(), "tembo_3_4");
      await page.selectOption("#rank-top", "1");
      await page.waitForFunction(
        () => document.querySelector("#chart_algorithm").value === "fambo",
      );
      assert.equal(await page.locator("#chart [data-series]").count(), 2);
      assert.equal(await selected(), "fambo");
      assert.match(
        await page.locator("#message").textContent(),
        /moved Algorithm from tembo_3_4 to fambo/,
      );
      await page.selectOption("#rank-top", "2");
      assert.equal(
        await page.locator("#chart_algorithm").inputValue(),
        "fambo",
      );
      await page.selectOption("#analysis", "single");
      await page.selectOption("#highlight", "tembo_3_4");
      assert.equal(await selected(), "fambo");
      await page.reload();
      await page.waitForSelector("#comparison-table tr.selected");
      assert.equal(await selected(), "fambo");
    },
  );
});

test("folding the workload panel keeps the displayed chart state explicit and restores table-only mode", async () => {
  await fixturePage(
    confidenceFixture(),
    "view=matrix&selected=fambo,tembo_3_4",
    async (page) => {
      assert.equal(await page.locator(".results").isVisible(), false);
      await page.locator("#toggle-right-panel").click();
      assert.equal(await page.locator(".results").isVisible(), true);
      assert.equal(await page.locator("#show-chart").isChecked(), true);
      assert.match(
        await page.locator("#analysis option:checked").textContent(),
        /focused chart/,
      );
      await page.reload();
      await page.waitForSelector("#chart svg");
      assert.equal(await page.locator("#show-chart").isChecked(), true);
      await page.locator("#toggle-right-panel").click();
      assert.equal(await page.locator("#show-chart").isChecked(), false);
      assert.equal(await page.locator(".results").isVisible(), false);
      await page.locator("#show-chart").check();
      await page.locator("#toggle-right-panel").click();
      await page.locator("#toggle-right-panel").click();
      assert.equal(await page.locator("#show-chart").isChecked(), true);
      assert.equal(await page.locator(".results").isVisible(), true);
    },
  );
});

test("legend keyboard selection and highlight previews preserve saved choices", async () => {
  await fixturePage(
    confidenceFixture(),
    "selected=fambo,tembo_3_4&highlight=fambo&bands=focus",
    async (page) => {
      const legend = page.locator('#chart [data-highlight="tembo_3_4"]');
      assert.equal(await legend.getAttribute("role"), "button");
      assert.equal(await legend.getAttribute("tabindex"), "0");
      const pinned = page.url();
      await page.locator("#chart").focus();
      await page.keyboard.press("Tab");
      assert.equal(
        await page
          .locator('#chart [data-highlight="fambo"]')
          .evaluate((item) => item === document.activeElement),
        true,
      );
      await page.keyboard.press("Tab");
      assert.equal(
        await legend.evaluate((item) => item === document.activeElement),
        true,
      );
      assert.equal(await page.locator("#highlight").inputValue(), "tembo_3_4");
      assert.match(
        await page.locator("#highlight-preview").textContent(),
        /saved highlight: fambo/,
      );
      assert.equal(page.url(), pinned);
      // Editing another control while previewing must not save the preview.
      await page.selectOption("#metric", "throughput");
      assert.equal(
        new URLSearchParams(new URL(page.url()).hash.slice(1)).get("highlight"),
        "fambo",
      );
      await legend.focus();
      await legend.press("Enter");
      assert.equal(
        new URLSearchParams(new URL(page.url()).hash.slice(1)).get("highlight"),
        "tembo_3_4",
      );
      assert.equal(await legend.getAttribute("aria-pressed"), "true");
      assert.equal(
        await legend.evaluate((item) => item === document.activeElement),
        true,
      );
      const other = page.locator('#chart [data-highlight="fambo"]');
      await other.focus();
      await other.press("Space");
      assert.equal(
        new URLSearchParams(new URL(page.url()).hash.slice(1)).get("highlight"),
        "fambo",
      );
      await page.selectOption("#analysis", "configurations");
      const configuration = page.locator('#chart [data-highlight="test-o3"]');
      await page.locator('[data-chart-algorithm="tembo_3_4"]').focus();
      assert.equal(
        await page.locator("#chart_algorithm").inputValue(),
        "tembo_3_4",
      );
      await configuration.focus();
      assert.equal(
        await page.locator("#chart_algorithm").inputValue(),
        "fambo",
      );
      assert.equal(
        await configuration.evaluate((item) => item === document.activeElement),
        true,
      );
      assert.equal(
        await page.locator("#config_highlight").inputValue(),
        "test-o3",
      );
      assert.match(
        await page.locator("#configuration-highlight-preview").textContent(),
        /saved highlight: none/,
      );
      await configuration.press("Enter");
      await page.reload();
      await page.waitForSelector('#chart [data-highlight="test-o3"]');
      assert.equal(
        await page.locator("#config_highlight").inputValue(),
        "test-o3",
      );
    },
  );
});

test("ranking workload can follow the chart and duplicate all-entry presets are hidden", async () => {
  const data = confidenceFixture();
  data.selection_groups = { references: data.algorithms };
  data.button_labels = { references: "All entries" };
  // Deliberately give Web the opposite winner from Exact.
  for (const profile of Object.values(data.profiles))
    for (const point of profile.algorithms.fambo.web) point.cpu_ns *= 10;
  await fixturePage(
    data,
    "selected=fambo,tembo_3_4&rank_top=1&table_sort=chart&workload=exact",
    async (page) => {
      assert.match(
        await page.locator("#workload").locator("..").textContent(),
        /Chart workload/,
      );
      assert.match(
        await page.locator("#table-sort").locator("..").textContent(),
        /Ranking workload/,
      );
      assert.match(
        await page.locator("#range-scope").textContent(),
        /own byte-range sliders/,
      );
      assert.equal(
        await page.locator('[data-group="references"]').isVisible(),
        false,
      );
      assert.equal(await page.locator('[data-group="all"]').isVisible(), true);
      assert.equal(
        await page
          .locator("#comparison-table tbody tr")
          .getAttribute("data-algorithm"),
        "fambo",
      );
      await page.selectOption("#workload", "web");
      await page.waitForFunction(
        () =>
          document.querySelector("#comparison-table tbody tr")?.dataset
            .algorithm === "tembo_3_4",
      );
      assert.equal(await page.locator("#table-sort").inputValue(), "chart");
      await page.reload();
      await page.waitForSelector("#comparison-table tbody tr");
      assert.equal(await page.locator("#table-sort").inputValue(), "chart");
      assert.equal(
        await page
          .locator("#comparison-table tbody tr")
          .getAttribute("data-algorithm"),
        "tembo_3_4",
      );
    },
  );
});

test("Reset view clears open details, scroll positions and saved UI", async () => {
  await fixturePage(
    confidenceFixture(),
    "selected=fambo,tembo_3_4&smoothing=5",
    async (page) => {
      await page.locator("#algorithm-details summary").click();
      await page.locator('[data-breakdown="fambo"]').click();
      await page.locator("h1").hover();
      await page.evaluate(() => {
        document.querySelector("#controls-panel").scrollTop = 300;
        document.querySelector("#comparison-panel").scrollTop = 300;
        window.scrollTo(0, 250);
      });
      await page.locator("#reset").click();
      await page.waitForFunction(
        () => window.scrollY === 0 && !document.querySelector("details[open]"),
      );
      assert.equal(await page.locator("#smoothing").inputValue(), "off");
      for (const id of ["controls-panel", "comparison-panel"])
        assert.equal(
          await page.locator("#" + id).evaluate((item) => item.scrollTop),
          0,
        );
      await page.reload();
      await page.waitForSelector("#chart svg");
      assert.equal(await page.locator("details[open]").count(), 0);
      assert.equal(await page.locator("#smoothing").inputValue(), "off");
    },
  );
});

test("confidence bands use all-sample means without smoothing and retain the original preferences", () => {
  const data = confidenceFixture();
  const preferences = normalizeState(data, {
    selected: data.algorithms,
    best: "7",
    smoothing: "5",
    bands: "focus",
    band_statistic: "confidence95",
  });
  const view = buildView(data, preferences);
  assert.equal(preferences.best, "7");
  assert.equal(preferences.smoothing, "5");
  assert.equal(view.state.best, "all");
  assert.equal(view.state.smoothing, "off");
  assert.equal(view.series[0].points[0].raw, 9);
  assert.equal(view.series[0].points[0].lower, 9 - CONFIDENCE_T["95"] * 0.45);
  assert.match(csvText(view), /band_statistic,interval_lower,interval_upper/);
  assert.match(csvText(view), /confidence95/);
  const width = (level) => {
    const bounds = intervalBounds(
      data.profiles.test,
      { ...preferences, confidence_level: level },
      data.profiles.test.algorithms.fambo.exact[0],
    );
    return bounds[1] - bounds[0];
  };
  assert.ok(width("90") < width("95"));
  assert.ok(width("95") < width("99"));
  assert.match(renderSvg(view), /95% confidence interval for mean/);
  assert.match(
    chartOptionsText(view),
    /reference uncertainty is not propagated/,
  );
  const relative = buildView(data, {
    ...preferences,
    mode: "relative",
    baseline: "fambo",
  });
  assert.equal(relative.series[0].points[0].value, 100);
  assert.equal(
    relative.series[0].points[0].lower,
    (100 * (9 - CONFIDENCE_T["95"] * 0.45)) / 9,
  );
  const configurations = buildConfigurationView(data, {
    ...preferences,
    view: "configurations",
    chart_algorithm: "fambo",
  });
  assert.equal(configurations.series.length, 2);
  assert.equal(configurations.series[1].points[0].raw, 4.5);
  assert.equal(configurations.state.best, "all");
  assert.equal(
    buildComparison(data, {
      ...preferences,
      rank_top: "1",
      rank_source: "all",
      table_sort: "exact",
    }).rows[0].name,
    "fambo",
  );
  const minmax = buildView(data, { ...preferences, band_statistic: "minmax" });
  assert.equal(minmax.state.best, "7");
  assert.equal(minmax.state.smoothing, "5");
  assert.equal(minmax.series[0].points[0].raw, 3);
  data.profiles.test.algorithms.fambo.exact[0].cpu_standard_error_ns = 9;
  const signed = buildView(data, preferences);
  assert.ok(chartGeometry(signed).yMin <= signed.series[0].points[0].lower);
  assert.equal(chartGeometry(signed).logarithmic, false);
  assert.ok(!/NaN|Infinity/.test(renderSvg(signed)));
  const logarithmic = buildView(data, { ...preferences, scale: "log" });
  assert.ok(chartGeometry(logarithmic).yMin > 0);
  assert.ok(!/NaN|Infinity/.test(renderSvg(logarithmic)));
  assert.ok(
    csvText(logarithmic).includes(
      "confidence95," + logarithmic.series[0].points[0].lower,
    ),
  );
  assert.deepEqual(
    decodeSavedUi(data, encodeSavedUi(data, preferences)).state,
    preferences,
  );
});

test("workload averaging stays independent of chart confidence bands and level", () => {
  const data = confidenceFixture();
  const input = {
    view: "matrix",
    selected: data.algorithms,
    baseline: "fambo",
    bands: "focus",
    band_statistic: "confidence",
    smoothing: "5",
  };
  for (const metric of ["cpu", "throughput"])
    for (const best of ["3", "5", "7", "9", "all"]) {
      const normal = buildComparison(data, {
        ...input,
        metric,
        best,
        bands: "off",
      });
      for (const confidence_level of ["90", "95", "99"]) {
        const state = { ...input, metric, best, confidence_level };
        const comparison = buildComparison(data, state);
        assert.equal(comparison.state.best, best);
        assert.deepEqual(comparison.rows, normal.rows);
        assert.equal(comparisonCsv(comparison), comparisonCsv(normal));
        assert.equal(buildView(data, state).state.best, "all");
      }
      if (metric === "cpu")
        assert.equal(
          normal.rows[0].name,
          best === "all" ? "tembo_3_4" : "fambo",
        );
    }
});

test("Average of selectors synchronize across panels while chart confidence stays explicit", async () => {
  await fixturePage(
    confidenceFixture(),
    "view=matrix&show_chart=yes&selected=fambo,tembo_3_4&best=7&baseline=fambo&smoothing=5&bands=focus&band_statistic=confidence&confidence_level=99",
    async (page) => {
      const ready = () =>
        page.waitForFunction(
          () => !document.querySelector("#export-comparison").disabled,
        );
      const paired = async (best) => {
        assert.equal(await page.locator("#best").inputValue(), best);
        assert.equal(await page.locator("#comparison-best").inputValue(), best);
        assert.equal(await page.locator("#best").isDisabled(), false);
        assert.equal(
          await page.locator("#comparison-best").isDisabled(),
          false,
        );
        assert.match(
          await page.locator("#comparison-basis").textContent(),
          best === "all"
            ? /average all samples/
            : new RegExp("average best " + best),
        );
        assert.doesNotMatch(
          await page.locator("#comparison-basis").textContent(),
          /\d+% CI|confidence/i,
        );
      };
      await paired("7");
      assert.match(
        await page.locator("#best-policy").textContent(),
        /all 11 repetitions/,
      );
      assert.match(
        await page.locator("#comparison-best-policy").textContent(),
        /this table uses the average selected here/,
      );
      assert.equal(await page.locator("#smoothing").inputValue(), "off");
      for (const [index, best] of ["3", "5", "7", "9", "all"].entries()) {
        await page.selectOption(index % 2 ? "#best" : "#comparison-best", best);
        await ready();
        await paired(best);
        assert.equal(
          await page
            .locator("#comparison-table tbody tr")
            .first()
            .getAttribute("data-algorithm"),
          best === "all" ? "tembo_3_4" : "fambo",
        );
        assert.match(
          await page.locator("#chart-options-note").textContent(),
          /Pointwise 99%.*all-repetition mean/,
        );
      }
      await page.selectOption("#comparison-best", "7");
      await ready();
      const rows = await page.locator("#comparison-table tbody").textContent();
      for (const level of ["90", "95", "99"]) {
        await page.selectOption("#confidence_level", level);
        await ready();
        await paired("7");
        assert.equal(
          await page.locator("#comparison-table tbody").textContent(),
          rows,
        );
      }
      const comparisonDownload = page.waitForEvent("download");
      await page.locator("#export-comparison").click();
      const file = await comparisonDownload;
      assert.match(file.suggestedFilename(), /best7.*comparison\.csv$/);
      assert.doesNotMatch(file.suggestedFilename(), /ci\d+/);
      const csv = readFileSync(await file.path(), "utf8")
        .trim()
        .split("\n");
      const column = csv[0]
        .split(",")
        .map((value) => value.replaceAll('"', ""))
        .indexOf("averaged_samples");
      assert(csv.slice(1).every((row) => row.split(",")[column] === '"7"'));
      const chartDownload = page.waitForEvent("download");
      await page.locator("#export-csv").click();
      assert.match((await chartDownload).suggestedFilename(), /all.*ci99/);
      await page.selectOption("#band_statistic", "minmax");
      await ready();
      await paired("7");
      assert.equal(await page.locator("#best-policy").isVisible(), false);
      assert.equal(await page.locator("#smoothing").inputValue(), "5");
      await page.locator("#toggle-left-panel").click();
      await page.selectOption("#comparison-best", "5");
      await ready();
      await page.locator("#toggle-left-panel").click();
      await paired("5");
      await page.selectOption("#analysis", "configurations");
      await ready();
      await paired("5");
      await page.reload();
      await ready();
      await paired("5");
    },
  );
  await fixturePage(
    fixture,
    "view=matrix&selected=fambo,tembo_3_4",
    async (page) => {
      assert.equal(await page.locator("#best-control").isVisible(), false);
      assert.equal(
        await page.locator("#comparison-best-control").isVisible(),
        false,
      );
      assert.match(
        await page.locator("#comparison-basis").textContent(),
        /recorded mean/,
      );
    },
  );
});

test("the Band statistic control restores best-N and smoothing settings after confidence mode", async () => {
  const data = confidenceFixture();
  const source = (name) =>
    readFileSync(
      new URL(name, new URL("visualizer/", measurementRoot)),
      "utf8",
    );
  const html = source("template.html")
    .replace("/*__STYLE__*/", source("style.css"))
    .replace("/*__SCRIPT__*/", source("viewer.mjs"))
    .replace('"__DATA__"', JSON.stringify(data));
  const server = createServer((_request, response) => {
    response.setHeader("Content-Type", "text/html");
    response.end(html);
  });
  await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
  const browser = await chromium.launch({ headless: true });
  try {
    const page = await browser.newPage({
      viewport: { width: 1920, height: 1080 },
      acceptDownloads: true,
    });
    const errors = [];
    page.on("pageerror", (error) => errors.push(error.message));
    await page.goto(
      `http://127.0.0.1:${server.address().port}/#selected=fambo,tembo_3_4&best=7&smoothing=5&bands=focus&highlight=fambo`,
    );
    await page.waitForSelector("#chart svg");
    await page.selectOption("#band_statistic", "confidence");
    assert.equal(await page.locator("#best").inputValue(), "7");
    assert.equal(await page.locator("#smoothing").inputValue(), "off");
    assert.equal(await page.locator("#best").isDisabled(), false);
    assert.equal(await page.locator("#smoothing").isDisabled(), true);
    assert.equal(
      await page.locator('#chart [data-band-statistic="confidence"]').count(),
      1,
    );
    const download = page.waitForEvent("download");
    await page.locator("#export-csv").click();
    const file = await download;
    assert.match(file.suggestedFilename(), /all.*ci95/);
    const csv = readFileSync(await file.path(), "utf8");
    assert.match(csv, /band_statistic,interval_lower,interval_upper/);
    assert.match(csv, /,11,11/);
    await page.selectOption("#analysis", "configurations");
    await page.waitForFunction(
      () =>
        document.querySelectorAll('#chart [data-band-statistic="confidence"]')
          .length === 2,
    );
    await page.selectOption("#mode", "relative");
    await page.waitForFunction(
      () =>
        document.querySelectorAll('#chart [data-band-statistic="confidence"]')
          .length === 3,
    );
    assert.equal(await page.locator("#confidence_level").inputValue(), "95");
    await page.selectOption("#confidence_level", "90");
    await page.waitForFunction(() =>
      document
        .querySelector("#chart-options-note")
        .textContent.startsWith("Pointwise 90%"),
    );
    await page.selectOption("#confidence_level", "99");
    await page.waitForFunction(() =>
      document
        .querySelector("#chart-options-note")
        .textContent.startsWith("Pointwise 99%"),
    );
    assert.match(
      await page.locator("#comparison-basis").textContent(),
      /average best 7/,
    );
    assert.doesNotMatch(
      await page.locator("#comparison-basis").textContent(),
      /99%|CI/,
    );
    await page.reload();
    await page.waitForSelector("#chart svg");
    assert.equal(
      await page.locator("#band_statistic").inputValue(),
      "confidence",
    );
    assert.equal(await page.locator("#best").inputValue(), "7");
    assert.equal(await page.locator("#confidence_level").inputValue(), "99");
    assert.equal(
      new URLSearchParams(new URL(page.url()).hash.slice(1)).get("best"),
      "7",
    );
    assert.equal(
      new URLSearchParams(new URL(page.url()).hash.slice(1)).get("smoothing"),
      "5",
    );
    await page.selectOption("#band_statistic", "minmax");
    await page.waitForSelector('#chart [data-band-statistic="minmax"]');
    assert.equal(await page.locator("#best").inputValue(), "7");
    assert.equal(await page.locator("#smoothing").inputValue(), "5");
    assert.equal(await page.locator("#best").isDisabled(), false);
    assert.equal(await page.locator("#smoothing").isDisabled(), false);
    assert.deepEqual(errors, []);
  } finally {
    await browser.close();
    await new Promise((resolve) => server.close(resolve));
  }
});

test("standard-error payloads decode independent metrics and reject invalid values", async () => {
  const data = structuredClone(fixture);
  data.profiles.test.statistics_encoding = "standard-error-v1";
  data.profiles.test.sample_statistics = Object.fromEntries(
    data.algorithms.map((name) => [name, "oMIeAAAAAAAAAADI0AcAAAAAAAAAAA=="]),
  );
  const decoded = await decodePayload(JSON.stringify(data));
  const first = decoded.profiles.test.algorithms.fambo.exact[0];
  assert.equal(first.cpu_standard_error_ns, 0.5);
  assert.equal(first.gib_standard_error_per_second, 0.25);
  assert.equal(decoded.profiles.test.sample_statistics, undefined);
  data.profiles.test.statistics_encoding = "invalid";
  await assert.rejects(decodePayload(JSON.stringify(data)), /Unknown/);
  data.profiles.test.statistics_encoding = "standard-error-v1";
  data.profiles.test.sample_statistics.fambo = "";
  await assert.rejects(decodePayload(JSON.stringify(data)), /Truncated/);
  data.profiles.test.sample_statistics.fambo = btoa(
    String.fromCharCode(1, ...Array(17).fill(0)),
  );
  await assert.rejects(
    decodePayload(JSON.stringify(data)),
    /Invalid standard error/,
  );
});

test("configuration charts retain each capture, reference pool, samples and display settings", () => {
  const data = sampleFixture();
  data.profiles.test.label = "Fixture / Clang / O2";
  data.profiles["test-o3"].label = "Fixture / Clang / O3";
  for (const profile of Object.values(data.profiles))
    for (const workloads of Object.values(profile.algorithms))
      for (const points of Object.values(workloads))
        for (const point of points) {
          point.cpu_min_ns = point.cpu_ns / 2;
          point.cpu_max_ns = point.cpu_ns * 2;
        }
  const input = {
    chart_algorithm: "tembo_3_4",
    selected: data.algorithms,
    profile: "test",
    optimization: "O2",
    best: "5",
    mode: "relative",
    baseline: "fastest",
    smoothing: "3",
    relative_positive: "20",
    relative_negative: "10",
  };
  const view = buildConfigurationView(data, input);
  assert.deepEqual(
    view.series.map((line) => line.name),
    ["test", "test-o3"],
  );
  for (const line of view.series) {
    const original = buildView(data, {
      ...input,
      profile: line.name,
      optimization: data.profiles[line.name].optimization,
    });
    assert.deepEqual(
      line.points,
      original.series.find((item) => item.name === "tembo_3_4").points,
    );
    assert.equal(line.points[0].value, 150);
  }
  assert.equal(view.series[1].points[0].raw, view.series[0].points[0].raw / 2);
  assert.equal(
    view.series[0].referenceBand.points[0].source_algorithm,
    "fambo",
  );
  assert.equal(
    view.series[0].color,
    buildConfigurationView(data, { ...input, configs: ["test"] }).series[0]
      .color,
  );
  assert.equal(chartGeometry(view).yMin, 90);
  assert.equal(chartGeometry(view).yMax, 120);
  assert.equal(rangeSeries(view).length, 3);
  assert.equal(rangeSeries(view)[0].envelope, true);
  assert.equal(rangeSeries(view, "test-o3")[1].configuration, "test-o3");
  assert.match(csvText(view), /configuration,configuration_label,algorithm/);
  assert.match(csvText(view), /test-o3,Fixture \/ Clang \/ O3,tembo_3_4/);
  assert.match(csvText(view), /O3,5,11/);
  assert.equal((renderSvg(view).match(/data-series=/g) || []).length, 2);
  assert.equal(
    (renderSvg(view).match(/data-reference-curve=/g) || []).length,
    2,
  );
  const bands = buildConfigurationView(data, {
    ...input,
    config_draw: "bands",
  });
  assert.equal((renderSvg(bands).match(/<polyline /g) || []).length, 0);
  assert.match(renderSvg(bands), /data-configuration="test-o3"/);
  assert.deepEqual(
    rangeSeries(
      buildConfigurationView(data, { ...input, config_draw: "lines" }),
    ),
    [],
  );
  assert.equal(
    buildConfigurationView(data, { ...input, configs: [] }).series.length,
    0,
  );
  assert.equal(
    buildConfigurationView(data, { ...input, selected: ["fambo"] }).unavailable,
    true,
  );
  data.profiles["test-o3"].sample_choices = ["7"];
  const missing = buildConfigurationView(data, input);
  assert.equal(missing.series.length, 1);
  assert.match(missing.excluded[0].reason, /mean is unavailable/);
  const state = normalizeState(data, {
    ...input,
    config_draw: "bands",
    config_highlight: "test-o3",
  });
  assert.deepEqual(
    decodeSavedUi(data, encodeSavedUi(data, state)).state,
    state,
  );
  assert.deepEqual(decodeState(data, "#" + encodeState(state)), state);
});

test("configuration reference curves retain captured means without adding ranking or CSV rows", () => {
  const data = confidenceFixture();
  const original = structuredClone(data);
  for (const metric of ["cpu", "throughput"])
    for (const mode of ["relative", "absolute"])
      for (const baseline of ["fambo", "fastest"])
        for (const best of ["5", "all"]) {
          const input = {
            view: "configurations",
            profile: "test",
            selected: data.algorithms,
            chart_algorithm: "tembo_3_4",
            metric,
            mode,
            baseline,
            best,
            smoothing: "3",
            bands: "off",
            config_draw: "lines",
            config_highlight: "test-o3",
          };
          const view = buildConfigurationView(data, input);
          assert.equal(view.referenceCurves.length, 2);
          assert.equal(view.rankings.length, 2);
          assert.equal(csvText(view).trim().split("\n").length, 7);
          for (const line of view.referenceCurves) {
            const profile = data.profiles[line.configuration];
            const key =
              metric === "cpu"
                ? best === "all"
                  ? "mean_cpu_ns"
                  : "cpu_best5_ns"
                : best === "all"
                  ? "mean_gib_per_second"
                  : "gib_best5_per_second";
            for (const [index, point] of line.points.entries()) {
              const values = data.algorithms.map(
                (name) => profile.algorithms[name].exact[index][key],
              );
              const expected =
                baseline === "fambo"
                  ? profile.algorithms.fambo.exact[index][key]
                  : metric === "cpu"
                    ? Math.min(...values)
                    : Math.max(...values);
              assert.equal(point.raw, expected);
              assert.equal(point.value, mode === "relative" ? 100 : expected);
            }
            if (mode === "absolute") {
              const geometry = chartGeometry(view);
              for (const point of line.chartPoints)
                assert(
                  geometry.yMin <= point.value && geometry.yMax >= point.value,
                );
            }
          }
          const svg = renderSvg(view);
          assert.equal((svg.match(/data-reference-curve=/g) || []).length, 2);
          assert.match(
            svg,
            /data-reference-foreground[^>]*><g data-reference-curve="test-o3"/,
          );
          assert.equal((svg.match(/data-series=/g) || []).length, 2);
          const bandsOnly = buildConfigurationView(data, {
            ...input,
            bands: "focus",
            config_draw: "bands",
          });
          assert.doesNotMatch(renderSvg(bandsOnly), /data-reference-curve=/);
        }
  assert.deepEqual(data, original);
});

test("gray configuration references emphasize matching hover or selection without choosing an overlapping capture", async () => {
  await fixturePage(
    confidenceFixture(),
    "view=configurations&chart_algorithm=tembo_3_4&selected=tembo_3_4&baseline=fambo&mode=relative&best=5&smoothing=3&bands=off&config_draw=lines&config_highlight=none",
    async (page) => {
      const background = () =>
        page.locator(
          "#chart [data-reference-background] [data-reference-curve]",
        );
      const foreground = () =>
        page.locator(
          "#chart [data-reference-foreground] [data-reference-curve]",
        );
      const referenceYs = await page
        .locator("#chart [data-reference-curve] polyline")
        .evaluateAll((nodes) =>
          nodes.map((node) =>
            node
              .getAttribute("points")
              .split(" ")
              .map((point) => point.split(",")[1]),
          ),
        );
      assert.equal(new Set(referenceYs.flat()).size, 1);
      assert.equal(await background().count(), 2);
      assert.equal(await foreground().count(), 0);
      const onCurve = async (selector) => {
        const position = await page.locator(selector).evaluate((node) => {
          const source = node.points.getItem(1);
          const point = node.ownerSVGElement.createSVGPoint();
          point.x = source.x;
          point.y = source.y;
          const screen = point.matrixTransform(node.getScreenCTM());
          return { x: screen.x, y: screen.y };
        });
        await page.mouse.move(position.x, position.y);
      };
      await onCurve("#chart [data-reference-curve] polyline >> nth=0");
      assert.equal(await foreground().count(), 0);
      const originalUrl = page.url();
      for (const id of ["test", "test-o3"]) {
        const legend = page.locator(`#chart [data-highlight="${id}"]`);
        await legend.hover();
        assert.equal(
          await foreground().getAttribute("data-reference-curve"),
          id,
        );
        assert.equal(await background().count(), 1);
        assert.equal(
          await foreground()
            .locator("polyline")
            .evaluate((node) => getComputedStyle(node).stroke),
          "rgb(71, 85, 105)",
        );
        await legend.focus();
        assert.equal(
          await foreground().getAttribute("data-reference-curve"),
          id,
        );
        await legend.evaluate((node) => node.blur());
        await page.locator("#chart").dispatchEvent("pointercancel");
        assert.equal(await foreground().count(), 0);
        assert.equal(page.url(), originalUrl);
      }
      await page.locator('#chart [data-highlight="test-o3"]').click();
      await page.locator('#chart [data-highlight="test"]').hover();
      assert.equal(
        await foreground().getAttribute("data-reference-curve"),
        "test",
      );
      await page.locator("h1").hover();
      assert.equal(
        await foreground().getAttribute("data-reference-curve"),
        "test-o3",
      );
      await page.selectOption("#mode", "absolute");
      const points = await page
        .locator("#chart [data-reference-curve] polyline")
        .evaluateAll((nodes) =>
          nodes.map((node) => node.getAttribute("points")),
        );
      assert.notEqual(points[0], points[1]);
      await onCurve('#chart [data-series="test"] polyline');
      assert.equal(
        await foreground().getAttribute("data-reference-curve"),
        "test",
      );
      assert.match(
        await page.locator("#tooltip").textContent(),
        /reference: fambo/,
      );
      await page.locator("h1").hover();
      await page.selectOption("#config_draw", "bands");
      assert.equal(
        await page.locator("#chart [data-reference-curve]").count(),
        0,
      );
      await page.selectOption("#config_draw", "both");
      await page.reload();
      await settle(page);
      assert.equal(
        await foreground().getAttribute("data-reference-curve"),
        "test-o3",
      );
      assert.equal(
        await page.locator("#chart [data-reference-curve]").count(),
        2,
      );
    },
  );
});

function configurationRangeFixture() {
  const data = confidenceFixture();
  for (const workloads of Object.values(data.profiles["test-o3"].algorithms))
    for (const points of Object.values(workloads))
      for (const point of points) {
        point.cpu_min_ns *= 1.5;
        point.cpu_max_ns *= 0.9;
        point.cpu_standard_error_ns *= 0.3;
        point.gib_min_per_second *= 1.5;
        point.gib_max_per_second *= 0.9;
        point.gib_standard_error_per_second *= 0.3;
      }
  return data;
}

test("configuration reference envelopes combine normalized bounds and overlay the matching capture", () => {
  const data = configurationRangeFixture();
  const original = structuredClone(data);
  for (const metric of ["cpu", "throughput"])
    for (const statistic of ["minmax", "confidence"])
      for (const baseline of ["fambo", "fastest"])
        for (const bands of ["reference", "focus"]) {
          const input = {
            view: "configurations",
            selected: data.algorithms,
            chart_algorithm: "tembo_3_4",
            config_highlight: "none",
            profile: "test",
            metric,
            baseline,
            bands,
            mode: "relative",
            band_statistic: statistic,
            confidence_level: "99",
            smoothing: "33",
            x_scale: "linear",
            relative_positive: "10",
            relative_negative: "20",
          };
          const view = buildConfigurationView(data, input);
          const envelope = view.referenceEnvelope;
          assert(envelope.envelope);
          for (const point of envelope.points) {
            const lower =
              statistic === "confidence"
                ? 100 - CONFIDENCE_T[99] * 5
                : metric === "cpu"
                  ? 50
                  : baseline === "fambo"
                    ? 250 / 7
                    : 350 / 13;
            const upper =
              statistic === "confidence"
                ? 100 + CONFIDENCE_T[99] * 5
                : metric === "cpu"
                  ? 600
                  : 200;
            assert(Math.abs(point.lower - lower) < 1e-10);
            assert(Math.abs(point.upper - upper) < 1e-10);
            assert.equal(point.value, 100);
            assert.equal(point.contributors, 2);
          }
          const reference = (focus) =>
            rangeSeries(view, focus).filter((line) => line.reference);
          assert.deepEqual(reference("none"), [envelope]);
          for (const hover of ["test", "test-o3"]) {
            assert.deepEqual(reference(hover), [
              envelope,
              view.series.find((line) => line.name === hover).referenceBand,
            ]);
            assert.equal(chartGeometry(view).yMin, 80);
            assert.equal(chartGeometry(view).yMax, 110);
          }
          assert.deepEqual(
            buildConfigurationView(data, input, "fambo").referenceEnvelope,
            envelope,
          );
          const saved = buildConfigurationView(data, {
            ...input,
            config_highlight: "test-o3",
          });
          assert.deepEqual(saved.referenceEnvelope, envelope);
          assert.equal(rangeSeries(saved)[1].configuration, "test-o3");
          assert.equal(rangeSeries(saved, "test")[1].configuration, "test");
          const subset = buildConfigurationView(data, {
            ...input,
            configs: ["test-o3"],
          });
          assert(
            subset.referenceEnvelope.points.every(
              (point) => point.contributors === 1,
            ),
          );
          assert.notDeepEqual(subset.referenceEnvelope.points, envelope.points);
          const noReference = buildConfigurationView(data, {
            ...input,
            bands: "highlight",
          });
          assert(
            !rangeSeries(noReference, "test").some((line) => line.reference),
          );
        }
  assert.deepEqual(data, original);
});

test("reference envelopes retain gaps, sparse grids and checked captures without target points", () => {
  const data = configurationRangeFixture();
  const input = {
    view: "configurations",
    selected: data.algorithms,
    chart_algorithm: "tembo_3_4",
    mode: "relative",
    baseline: "fambo",
    bands: "focus",
    smoothing: "off",
  };
  for (const profile of Object.values(data.profiles)) {
    profile.algorithms.fambo.exact[1].cpu_min_ns = undefined;
    profile.algorithms.fambo.exact[1].cpu_max_ns = undefined;
  }
  const gaps = buildConfigurationView(data, input);
  assert.deepEqual(
    gaps.referenceEnvelope.points.map((point) => point.contributors),
    [2, 0, 2],
  );
  assert.equal(
    (renderRangeBands(gaps).match(/data-reference-envelope=/g) || []).length,
    2,
  );
  data.profiles["test-o3"].algorithms.tembo_3_4.exact = [];
  const absent = buildConfigurationView(data, input);
  assert.equal(absent.series.length, 1);
  assert.equal(absent.referenceBands.length, 2);
  assert.deepEqual(absent.referenceEnvelope, gaps.referenceEnvelope);
  const sparse = configurationRangeFixture();
  for (const workloads of Object.values(sparse.profiles["test-o3"].algorithms))
    workloads.exact.splice(1, 1);
  sparse.profiles.test.algorithms.fambo.exact[1].cpu_max_ns = 6.6;
  const interpolated = buildConfigurationView(sparse, input).referenceEnvelope;
  assert(Math.abs(interpolated.points[1].upper - 110) < 1e-10);
  assert(Math.abs(interpolated.chartPoints[1].upper - 540) < 1e-10);
  assert.equal(interpolated.points[1].contributors, 1);
  assert.equal(interpolated.chartPoints[1].contributors, 2);
  const smoothed = buildConfigurationView(sparse, { ...input, smoothing: "3" });
  for (const band of smoothed.referenceBands)
    for (const point of band.chartPoints) {
      const envelope = smoothed.referenceEnvelope.chartPoints.find(
        (item) => item.bytes === point.bytes,
      );
      assert(envelope.lower <= point.lower);
      assert(envelope.upper >= point.upper);
    }
  const extremes = sparse.profiles["test-o3"].algorithms.fambo.exact;
  extremes[0].cpu_max_ns = extremes[0].cpu_ns * 2;
  extremes[1].cpu_max_ns = extremes[1].cpu_ns * 8;
  for (const x_scale of ["linear", "log"])
    for (const scale of ["linear", "log"]) {
      const view = buildConfigurationView(sparse, { ...input, x_scale, scale });
      const weight = x_scale === "linear" ? 3 / 7 : 2 / 3;
      const expected =
        scale === "linear" ? 200 + weight * 600 : 200 * 4 ** weight;
      assert(
        Math.abs(view.referenceEnvelope.chartPoints[1].upper - expected) < 1e-9,
      );
    }
  sparse.profiles.test.algorithms.tembo_3_4.exact.splice(2, 1);
  sparse.profiles.test.algorithms.tembo_3_4.exact.splice(0, 1);
  sparse.profiles["test-o3"].algorithms.tembo_3_4.exact = [];
  const isolated = buildConfigurationView(sparse, input);
  assert.equal(isolated.series[0].points.length, 1);
  assert(
    chartGeometry(isolated).yMax >=
      isolated.referenceEnvelope.chartPoints[1].upper,
  );
});

test("configuration reference hover overlays a matching band while the envelope stays fixed", async () => {
  await fixturePage(
    configurationRangeFixture(),
    "profile=test&view=configurations&selected=fambo,tembo_3_4&chart_algorithm=tembo_3_4&baseline=fambo&mode=relative&bands=focus&config_draw=both&config_highlight=none&smoothing=33&x_scale=linear&relative_positive=10&relative_negative=20",
    async (page) => {
      const envelope = () =>
        page
          .locator("#chart [data-reference-envelope]")
          .evaluateAll((nodes) => nodes.map((node) => node.outerHTML));
      const overlay = () =>
        page.locator(
          "#chart [data-reference-band]:not([data-reference-envelope])",
        );
      for (const statistic of ["minmax", "confidence"]) {
        await page.selectOption("#band_statistic", statistic);
        await page.selectOption("#config_highlight", "none");
        await page.locator("h1").hover();
        const saved = page.url();
        const fixed = await envelope();
        assert.equal(fixed.length, 1);
        assert.equal(await overlay().count(), 0);
        assert.equal(
          await page
            .locator("#chart [data-reference-envelope]")
            .getAttribute("opacity"),
          "0.06",
        );
        for (const id of ["test", "test-o3"]) {
          const legend = page.locator(`#chart [data-highlight="${id}"]`);
          await legend.hover();
          assert.equal(
            await page
              .locator("#chart svg")
              .getAttribute("data-hovered-algorithm"),
            id,
          );
          assert.equal(
            await page
              .locator(`#chart [data-band="${id}"]`)
              .getAttribute("opacity"),
            "0.22",
          );
          assert.deepEqual(await envelope(), fixed);
          assert.equal(await overlay().getAttribute("data-configuration"), id);
          assert.equal(await overlay().getAttribute("opacity"), "0.18");
          await legend.focus();
          assert.equal(await overlay().getAttribute("data-configuration"), id);
          await legend.evaluate((node) => node.blur());
          await page.locator("#chart").dispatchEvent("pointercancel");
          assert.deepEqual(await envelope(), fixed);
          assert.equal(await overlay().count(), 0);
          assert.equal(page.url(), saved);
        }
        await page.selectOption("#config_highlight", "test-o3");
        const pinned = page.url();
        await page.locator('#chart [data-highlight="test"]').hover();
        assert.equal(
          await overlay().getAttribute("data-configuration"),
          "test",
        );
        await page.locator("h1").hover();
        assert.equal(
          await overlay().getAttribute("data-configuration"),
          "test-o3",
        );
        await page
          .locator('tr[data-algorithm="fambo"] [data-chart-algorithm]')
          .hover();
        assert.equal(
          await page.locator("#chart_algorithm").inputValue(),
          "fambo",
        );
        assert.deepEqual(await envelope(), fixed);
        assert.equal(
          await overlay().getAttribute("data-configuration"),
          "test-o3",
        );
        await page.locator("h1").hover();
        assert.equal(
          await page.locator("#chart_algorithm").inputValue(),
          "tembo_3_4",
        );
        assert.equal(page.url(), pinned);
        const box = await page.locator("#chart svg").boundingBox();
        await page.mouse.move(
          box.x + box.width * 0.45,
          box.y + box.height * 0.5,
        );
        const envelopeRow = page
          .locator("#tooltip tr")
          .filter({ hasText: "Reference envelope" });
        assert.match(
          await envelopeRow.textContent(),
          /Envelope:.*2 configurations/,
        );
        assert.doesNotMatch(await envelopeRow.textContent(), /99% CI/);
        assert.match(
          await page.locator("#tooltip").textContent(),
          /reference: fambo/,
        );
        await page.selectOption("#bands", "reference");
        await page.locator('#chart [data-highlight="test"]').hover();
        assert.deepEqual(await envelope(), fixed);
        assert.equal(
          await overlay().getAttribute("data-configuration"),
          "test",
        );
        await page.selectOption("#bands", "highlight");
        assert.equal(
          await page.locator("#chart [data-reference-band]").count(),
          0,
        );
        await page.selectOption("#bands", "off");
        assert.equal(await page.locator("#chart [data-band]").count(), 0);
        await page.selectOption("#bands", "focus");
      }
      await page.locator('#chart [data-highlight="test"]').click();
      await page.reload();
      await settle(page);
      assert.equal(await overlay().getAttribute("data-configuration"), "test");
      assert.equal(
        await page.locator("#chart [data-reference-envelope]").count(),
        1,
      );
    },
  );
});

test("configuration chart pins, previews, bands, subsets and Back preserve the prior UI", async () => {
  const data = sampleFixture();
  data.default_selected = data.algorithms;
  data.groups = [
    { id: "all", label: "Algorithms", algorithms: data.algorithms },
  ];
  for (const [id, profile] of Object.entries(data.profiles)) {
    profile.label = "Fixture / Clang / " + profile.optimization;
    for (const workloads of Object.values(profile.algorithms))
      for (const points of Object.values(workloads))
        for (const point of points) {
          point.cpu_min_ns = point.cpu_ns / 2;
          point.cpu_max_ns = point.cpu_ns * 2;
        }
  }
  const source = (name) =>
    readFileSync(
      new URL(name, new URL("visualizer/", measurementRoot)),
      "utf8",
    );
  const html = source("template.html")
    .replace("/*__STYLE__*/", source("style.css"))
    .replace("/*__SCRIPT__*/", source("viewer.mjs"))
    .replace('"__DATA__"', JSON.stringify(data));
  const server = createServer((_request, response) => {
    response.setHeader("Content-Type", "text/html");
    response.end(html);
  });
  await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
  const browser = await chromium.launch({ headless: true });
  try {
    const page = await browser.newPage({
      viewport: { width: 1920, height: 1000 },
    });
    const errors = [];
    page.on("pageerror", (error) => errors.push(error.message));
    await page.goto(
      `http://127.0.0.1:${server.address().port}/#profile=test&analysis=matrix&selected=fambo,tembo_3_4&highlight=fambo&smoothing=3&bands=reference&baseline=fambo&mode=relative&relative_positive=20&relative_negative=10`,
    );
    await page.waitForSelector('[data-chart-algorithm="tembo_3_4"]');
    const before = new URL(page.url()).hash;
    assert.equal(await page.locator(".results").isVisible(), false);
    await page.locator('[data-chart-algorithm="tembo_3_4"]').click();
    await page.waitForFunction(
      () => document.querySelectorAll("#chart [data-series]").length === 2,
    );
    assert.equal(
      await page.locator("#configuration-chart-controls").isVisible(),
      true,
    );
    assert.equal(await page.locator("#profile-control").isVisible(), false);
    assert.equal(
      await page.locator("#configuration-controls").isVisible(),
      true,
    );
    const pinned = page.url();
    await page.locator('tr[data-algorithm="fambo"] [data-breakdown]').hover();
    assert.match(
      await page.locator("#configuration-chart-title").textContent(),
      /fambo.*preview/,
    );
    assert.equal(page.url(), pinned);
    await page.locator("h1").hover();
    assert.match(
      await page.locator("#configuration-chart-title").textContent(),
      /^tembo_3_4/,
    );
    await page.locator('tr[data-algorithm="fambo"] [data-breakdown]').focus();
    assert.match(
      await page.locator("#configuration-chart-title").textContent(),
      /fambo.*preview/,
    );
    await page.locator("#config_draw").selectOption("bands");
    await page.waitForFunction(
      () => !document.querySelector("#chart [data-series] polyline"),
    );
    assert.ok((await page.locator("#chart [data-band]").count()) > 0);
    await page.locator('#chart [data-highlight="test-o3"]').hover();
    assert.equal(
      await page.locator("#chart svg").getAttribute("data-hovered-algorithm"),
      "test-o3",
    );
    await page.locator('#chart [data-highlight="test-o3"]').click();
    await page.waitForFunction(
      () => document.querySelector("#config_highlight").value === "test-o3",
    );
    await page.reload();
    await page.waitForSelector('#chart [data-highlight="test-o3"]');
    assert.equal(await page.locator("#config_draw").inputValue(), "bands");
    assert.equal(
      await page.locator("#config_highlight").inputValue(),
      "test-o3",
    );
    await page
      .locator('input[name="configuration"][value="test-o3"]')
      .uncheck();
    await page.waitForFunction(
      () => document.querySelectorAll("#chart [data-series]").length === 1,
    );
    await page.locator("#configs-all").click();
    await page.waitForFunction(
      () => document.querySelectorAll("#chart [data-series]").length === 2,
    );
    await page.locator("#back-to-algorithms").click();
    assert.equal(await page.locator(".results").isVisible(), false);
    const restored = new URLSearchParams(new URL(page.url()).hash.slice(1));
    const original = new URLSearchParams(before.slice(1));
    for (const key of [
      "analysis",
      "profile",
      "highlight",
      "show_chart",
      "bands",
      "smoothing",
      "relative_positive",
      "relative_negative",
    ])
      assert.equal(restored.get(key), original.get(key), key);
    await page.locator("#analysis").selectOption("single");
    await page.waitForSelector('[data-chart-algorithm="fambo"]');
    await page.locator('[data-chart-algorithm="fambo"]').click();
    await page.waitForFunction(
      () => document.querySelectorAll("#chart [data-series]").length === 2,
    );
    await page.locator("#back-to-algorithms").click();
    assert.equal(await page.locator("#analysis").inputValue(), "single");
    assert.equal(await page.locator("#profile-control").isVisible(), true);
    assert.deepEqual(errors, []);
  } finally {
    await browser.close();
    await new Promise((resolve) => server.close(resolve));
  }
});

test("algorithm names and legends persist clicks while hover only previews", async () => {
  const data = confidenceFixture();
  const source = (name) =>
    readFileSync(
      new URL(name, new URL("visualizer/", measurementRoot)),
      "utf8",
    );
  const html = source("template.html")
    .replace("/*__STYLE__*/", source("style.css"))
    .replace("/*__SCRIPT__*/", source("viewer.mjs"))
    .replace('"__DATA__"', JSON.stringify(data));
  const server = createServer((_request, response) => {
    response.setHeader("Content-Type", "text/html");
    response.end(html);
  });
  await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
  const browser = await chromium.launch({ headless: true });
  try {
    const page = await browser.newPage({
      viewport: { width: 1920, height: 1000 },
    });
    const errors = [];
    page.on("pageerror", (error) => errors.push(error.message));
    await page.goto(
      `http://127.0.0.1:${server.address().port}/#view=configurations&chart_algorithm=fambo&selected=fambo,tembo_3_4&highlight=fambo&bands=focus`,
    );
    const name = page.locator('[data-chart-algorithm="tembo_3_4"]');
    await name.waitFor();
    assert.equal(await name.textContent(), "tembo_3_4");
    const pinned = page.url();
    await name.hover();
    assert.equal(
      await page.locator("#chart_algorithm").inputValue(),
      "tembo_3_4",
    );
    assert.match(
      await page.locator("#configuration-chart-title").textContent(),
      /tembo_3_4.*preview; pinned: fambo/,
    );
    assert.equal(page.url(), pinned);
    await page.locator("h1").hover();
    assert.equal(await page.locator("#chart_algorithm").inputValue(), "fambo");
    await name.click();
    await page.waitForFunction(
      () => document.querySelector("#chart_algorithm").value === "tembo_3_4",
    );
    assert.equal(
      new URLSearchParams(new URL(page.url()).hash.slice(1)).get(
        "chart_algorithm",
      ),
      "tembo_3_4",
    );
    await page.locator("h1").hover();
    assert.equal(
      await page.locator("#chart_algorithm").inputValue(),
      "tembo_3_4",
    );
    await page.reload();
    await name.waitFor();
    assert.equal(
      await page.locator("#chart_algorithm").inputValue(),
      "tembo_3_4",
    );
    assert.equal(await name.getAttribute("aria-pressed"), "true");
    await page.locator('[data-breakdown="fambo"]').click();
    await page.locator("h1").hover();
    assert.equal(
      await page.locator("#configuration-breakdown").getAttribute("open"),
      "",
    );
    assert.equal(
      await page.locator("#chart_algorithm").inputValue(),
      "tembo_3_4",
    );
    assert.equal(
      new URLSearchParams(new URL(page.url()).hash.slice(1)).get(
        "chart_algorithm",
      ),
      "tembo_3_4",
    );
    await page.selectOption("#analysis", "single");
    const legend = page.locator('#chart [data-highlight="tembo_3_4"]');
    await legend.waitFor();
    const beforeHover = page.url();
    await legend.hover();
    assert.equal(
      await page.locator("#chart svg").getAttribute("data-hovered-algorithm"),
      "tembo_3_4",
    );
    assert.equal(await page.locator("#highlight").inputValue(), "tembo_3_4");
    assert.match(
      await page.locator("#highlight-preview").textContent(),
      /saved highlight: fambo/,
    );
    assert.equal(page.url(), beforeHover);
    await legend.click();
    await page.waitForFunction(
      () => document.querySelector("#highlight").value === "tembo_3_4",
    );
    await page.locator("h1").hover();
    assert.equal(await page.locator("#highlight").inputValue(), "tembo_3_4");
    assert.equal(
      new URLSearchParams(new URL(page.url()).hash.slice(1)).get("highlight"),
      "tembo_3_4",
    );
    await page.locator('#chart [data-highlight="fambo"]').hover();
    await page.locator("h1").hover();
    assert.equal(await page.locator("#highlight").inputValue(), "tembo_3_4");
    assert.equal(
      await legend.locator("text").getAttribute("font-weight"),
      "700",
    );
    await page.reload();
    await legend.waitFor();
    assert.equal(await page.locator("#highlight").inputValue(), "tembo_3_4");
    const keyboardName = page.locator('[data-chart-algorithm="fambo"]');
    await keyboardName.focus();
    await keyboardName.press("Enter");
    await page.waitForFunction(
      () => document.querySelector("#analysis").value === "configurations",
    );
    assert.equal(await page.locator("#chart_algorithm").inputValue(), "fambo");
    assert.deepEqual(errors, []);
  } finally {
    await browser.close();
    await new Promise((resolve) => server.close(resolve));
  }
});

function rankedFixture() {
  const data = structuredClone(fixture);
  data.algorithms = [
    ...Array.from(
      { length: 25 },
      (_, i) => "algorithm_" + String(i + 1).padStart(2, "0"),
    ),
    "reference",
  ];
  data.default_selected = [data.algorithms[0], data.algorithms[10]];
  data.default_baseline = "reference";
  data.groups = [
    { id: "all", label: "Algorithms", algorithms: data.algorithms },
  ];
  data.profiles.test.algorithms = Object.fromEntries(
    data.algorithms.map((name, index) => [
      name,
      Object.fromEntries(
        ["exact", "web", "short"].map((workload) => {
          const cost =
            name === "reference"
              ? 100
              : workload === "web"
                ? 25 - index
                : workload === "short"
                  ? Math.abs(index - 12) + 1
                  : index + 1;
          return [workload, cases(cost, 100 / cost)];
        }),
      ),
    ]),
  );
  return data;
}

test("ranked selection grows and shrinks from a stable candidate pool and follows every ranking criterion", () => {
  const data = rankedFixture();
  const selected = data.default_selected;
  const base = {
    selected,
    baseline: "reference",
    rank_top: "1",
    rank_source: "all",
    table_sort: "exact",
  };
  assert.deepEqual(
    buildComparison(data, base).rows.map((row) => row.name),
    ["algorithm_01"],
  );
  const twenty = buildComparison(data, { ...base, rank_top: "20" });
  assert.deepEqual(
    twenty.rows.map((row) => row.name),
    data.algorithms.slice(0, 20),
  );
  assert.equal(twenty.candidate_count, 26);
  assert.equal(
    buildComparison(data, { ...base, table_sort: "overall" }).rows[0].name,
    "algorithm_13",
  );
  assert.equal(
    buildComparison(data, { ...base, rank_top: "all" }).rows.length,
    26,
  );
  for (const table_rank of ["metric", "points", "configs"])
    for (const metric of ["cpu", "throughput"])
      assert.equal(
        buildComparison(data, {
          ...base,
          table_sort: "web",
          table_rank,
          metric,
        }).rows[0].name,
        "algorithm_25",
      );
  assert.equal(
    buildComparison(data, { ...base, table_sort: "short" }).rows[0].name,
    "algorithm_13",
  );
  const checked = normalizeState(data, {
    ...base,
    rank_top: "2",
    rank_source: "selected",
    rank_pool: ["algorithm_20", "algorithm_22", "algorithm_24"],
    selected: ["algorithm_20"],
  });
  assert.deepEqual(
    buildComparison(data, checked).rows.map((row) => row.name),
    ["algorithm_20", "algorithm_22"],
  );
  assert.equal(
    buildComparison(data, { ...checked, rank_top: "20" }).rows.length,
    3,
  );
  assert.deepEqual(
    decodeSavedUi(data, encodeSavedUi(data, checked)).state,
    checked,
  );
  assert.deepEqual(decodeState(data, "#" + encodeState(checked)), checked);
  const fastest = buildView(data, {
    ...base,
    selected: ["algorithm_20"],
    baseline: "fastest",
    mode: "relative",
  });
  assert.equal(fastest.series.length, 1);
  assert.equal(fastest.series[0].points[0].value, 2000);
  assert.equal(
    fastest.referenceBand.points[0].source_algorithm,
    "algorithm_01",
  );
});

test("Top 1 through Top 20 changes checked algorithms and charts, restores candidates and persists custom pools", async () => {
  const data = rankedFixture();
  const source = (name) =>
    readFileSync(
      new URL(name, new URL("visualizer/", measurementRoot)),
      "utf8",
    );
  const html = source("template.html")
    .replace("/*__STYLE__*/", source("style.css"))
    .replace("/*__SCRIPT__*/", source("viewer.mjs"))
    .replace('"__DATA__"', JSON.stringify(data));
  const server = createServer((_request, response) => {
    response.setHeader("Content-Type", "text/html");
    response.end(html);
  });
  await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
  const browser = await chromium.launch({ headless: true });
  try {
    const page = await browser.newPage({
      viewport: { width: 1920, height: 1080 },
    });
    const errors = [];
    page.on("pageerror", (error) => errors.push(error.message));
    await page.goto(`http://127.0.0.1:${server.address().port}/#smoothing=3`);
    await page.waitForFunction(
      () => !document.querySelector("#export-comparison").disabled,
    );
    await page.selectOption("#rank-top", "20");
    await page.waitForFunction(
      () =>
        document.querySelectorAll('#algorithms input[name="algorithm"]:checked')
          .length === 20,
    );
    assert.equal(await page.locator("#comparison-table tbody tr").count(), 20);
    assert.equal(
      await page.locator("#chart [data-series] polyline").count(),
      20,
    );
    assert.match(
      await page.locator("#rank-selection-note").textContent(),
      /20 of 26/,
    );
    await page.selectOption("#rank-top", "1");
    await page.waitForFunction(
      () =>
        document.querySelectorAll('#algorithms input[name="algorithm"]:checked')
          .length === 1,
    );
    assert.equal(
      await page.locator("#chart [data-series] polyline").count(),
      1,
    );
    await page.selectOption("#rank-top", "20");
    await page.waitForFunction(
      () =>
        document.querySelectorAll('#algorithms input[name="algorithm"]:checked')
          .length === 20,
    );
    await page.selectOption("#table-sort", "web");
    await page.waitForFunction(
      () =>
        document.querySelector("#comparison-table tbody tr").dataset
          .algorithm === "algorithm_25",
    );
    assert.equal(
      await page
        .locator('input[name="algorithm"][value="algorithm_25"]')
        .isChecked(),
      true,
    );
    await page.selectOption("#rank-source", "selected");
    await page.waitForFunction(() =>
      document
        .querySelector("#rank-selection-note")
        .textContent.includes("20 of 20"),
    );
    await page.selectOption("#rank-top", "1");
    await page.waitForFunction(
      () =>
        document.querySelectorAll('#algorithms input[name="algorithm"]:checked')
          .length === 1,
    );
    await page.reload();
    await page.waitForFunction(
      () => !document.querySelector("#export-comparison").disabled,
    );
    assert.equal(await page.locator("#rank-source").inputValue(), "selected");
    assert.equal(await page.locator("#rank-top").inputValue(), "1");
    assert.equal(await page.locator("#smoothing").inputValue(), "3");
    await page.selectOption("#rank-top", "20");
    await page.waitForFunction(
      () =>
        document.querySelectorAll('#algorithms input[name="algorithm"]:checked')
          .length === 20,
    );
    await page
      .locator('input[name="algorithm"][value="algorithm_25"]')
      .uncheck();
    await page.waitForFunction(
      () => document.querySelector("#rank-top").value === "custom",
    );
    assert.equal(
      await page.locator('input[name="algorithm"]:checked').count(),
      19,
    );
    assert.deepEqual(errors, []);
  } finally {
    await browser.close();
    await new Promise((resolve) => server.close(resolve));
  }
});

test("explicit view modes preserve drawing choices, pins and legacy bookmarks", () => {
  const data = sampleFixture();
  let state = normalizeState(data, {
    selected: data.algorithms,
    bands: "focus",
    smoothing: "9",
    highlight: "tembo_3_4",
  });
  for (const mode of [
    "configurations",
    "single",
    "matrix",
    "configurations",
    "single",
  ]) {
    state = changeView(data, state, mode);
    assert.equal(state.view, mode);
    assert.equal(state.bands, "focus");
    assert.equal(state.config_draw, "both");
    assert.equal(state.smoothing, "9");
    assert.equal(state.chart_algorithm, "tembo_3_4");
    assert.deepEqual(state.selected, data.algorithms);
    assert.deepEqual(decodeState(data, "#" + encodeState(state)), state);
    assert.deepEqual(
      decodeSavedUi(data, encodeSavedUi(data, state)).state,
      state,
    );
  }
  const legacy = normalizeState(data, {
    chart_algorithm: "fambo",
    bands: "off",
    config_draw: "bands",
  });
  assert.equal(legacy.view, "configurations");
  assert.equal(legacy.bands, "focus");
  assert.equal(legacy.config_draw, "bands");
  const oldSingle = normalizeState(data, {
    analysis: "single",
    bands: "off",
    config_draw: "both",
  });
  assert.equal(oldSingle.view, "single");
  assert.equal(oldSingle.config_draw, "lines");
});

test("the always-visible View selector preserves smoothing and bands across all chart and table modes", async () => {
  const data = sampleFixture();
  data.default_selected = data.algorithms;
  data.groups = [
    { id: "all", label: "Algorithms", algorithms: data.algorithms },
  ];
  for (const profile of Object.values(data.profiles))
    for (const [name, workloads] of Object.entries(profile.algorithms))
      for (const points of Object.values(workloads))
        for (const [index, point] of points.entries()) {
          if (name === "fambo" && index === 1) point.cpu_ns *= 10;
          point.cpu_min_ns = point.cpu_ns / 2;
          point.cpu_max_ns = point.cpu_ns * 2;
        }
  const source = (name) =>
    readFileSync(
      new URL(name, new URL("visualizer/", measurementRoot)),
      "utf8",
    );
  const html = source("template.html")
    .replace("/*__STYLE__*/", source("style.css"))
    .replace("/*__SCRIPT__*/", source("viewer.mjs"))
    .replace('"__DATA__"', JSON.stringify(data));
  const server = createServer((_request, response) => {
    response.setHeader("Content-Type", "text/html");
    response.end(html);
  });
  await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
  const browser = await chromium.launch({ headless: true });
  try {
    const page = await browser.newPage({
      viewport: { width: 1920, height: 1080 },
    });
    const errors = [];
    page.on("pageerror", (error) => errors.push(error.message));
    await page.goto(
      `http://127.0.0.1:${server.address().port}/#view=single&selected=fambo,tembo_3_4&highlight=fambo&bands=focus&best=7`,
    );
    await page.waitForSelector("#chart svg");
    const curve = await page
      .locator('#chart [data-series] polyline[data-algorithm="fambo"]')
      .getAttribute("points");
    const band = await page
      .locator('#chart [data-band="fambo"]')
      .getAttribute("points");
    await page.selectOption("#smoothing", "5");
    assert.notEqual(
      await page
        .locator('#chart [data-series] polyline[data-algorithm="fambo"]')
        .getAttribute("points"),
      curve,
    );
    assert.notEqual(
      await page.locator('#chart [data-band="fambo"]').getAttribute("points"),
      band,
    );
    await page.selectOption("#analysis", "configurations");
    await page.waitForFunction(
      () => document.querySelectorAll("#chart [data-series]").length === 2,
    );
    assert.equal(await page.locator("#bands-control").isVisible(), true);
    assert.equal(await page.locator("#smoothing").inputValue(), "5");
    assert.equal(await page.locator("#bands").inputValue(), "focus");
    assert.equal(await page.locator("#chart [data-band]").count(), 2);
    await page.selectOption("#chart_algorithm", "tembo_3_4");
    await page.waitForFunction(() =>
      document
        .querySelector("#configuration-chart-title")
        .textContent.startsWith("tembo_3_4"),
    );
    const smoothed = await page
      .locator("#chart [data-series] polyline")
      .first()
      .getAttribute("points");
    await page.selectOption("#smoothing", "off");
    await page.waitForFunction(
      () =>
        document
          .querySelector("#chart-options-note")
          .textContent.includes("Recorded timings") ||
        !document
          .querySelector("#chart-options-note")
          .textContent.includes("chart smoothing"),
    );
    assert.notEqual(
      await page
        .locator("#chart [data-series] polyline")
        .first()
        .getAttribute("points"),
      smoothed,
    );
    await page.selectOption("#smoothing", "3");
    await page.selectOption("#config_draw", "bands");
    await page.waitForFunction(
      () => !document.querySelector("#chart [data-series] polyline"),
    );
    await page.selectOption("#analysis", "single");
    assert.equal(
      await page.locator("#chart [data-series] polyline").count(),
      0,
    );
    assert.equal(await page.locator("#chart [data-band]").count(), 1);
    assert.equal(await page.locator("#config_draw").inputValue(), "bands");
    await page.selectOption("#config_draw", "both");
    assert.equal(
      await page.locator("#chart [data-series] polyline").count(),
      2,
    );
    await page.selectOption("#analysis", "matrix");
    assert.equal(await page.locator(".results").isVisible(), false);
    assert.equal(await page.locator("#analysis-control").isVisible(), true);
    await page.locator("#show-chart").check();
    assert.equal(await page.locator(".results").isVisible(), true);
    assert.equal(await page.locator("#smoothing").inputValue(), "3");
    await page.locator("#toggle-left-panel").click();
    await page.locator("#toggle-right-panel").click();
    assert.equal(await page.locator("#analysis-control").isVisible(), true);
    await page.selectOption("#analysis", "configurations");
    await page.waitForSelector("#chart svg");
    assert.equal(
      await page.locator("#chart_algorithm").inputValue(),
      "tembo_3_4",
    );
    await page.reload();
    await page.waitForSelector("#chart svg");
    assert.equal(
      await page.locator("#analysis").inputValue(),
      "configurations",
    );
    assert.equal(
      await page.locator("#chart_algorithm").inputValue(),
      "tembo_3_4",
    );
    await page.locator("#toggle-left-panel").click();
    await page.selectOption("#bands", "off");
    await page.waitForFunction(
      () => !document.querySelector("#chart [data-band]"),
    );
    assert.equal(await page.locator("#config_draw").inputValue(), "lines");
    await page.selectOption("#analysis", "single");
    assert.equal(await page.locator("#bands").inputValue(), "off");
    assert.equal(await page.locator("#chart [data-band]").count(), 0);
    await page.selectOption("#config_draw", "both");
    assert.equal(await page.locator("#bands").inputValue(), "focus");
    assert.equal(await page.locator("#chart [data-band]").count(), 1);
    assert.deepEqual(errors, []);
  } finally {
    await browser.close();
    await new Promise((resolve) => server.close(resolve));
  }
});

test("smoothing and observed range bands change only chart geometry and preserve measured comparisons", () => {
  const data = structuredClone(fixture);
  for (const [name, workloads] of Object.entries(
    data.profiles.test.algorithms,
  )) {
    const factor = name === "fambo" ? 1 : 2;
    for (const points of Object.values(workloads))
      points.forEach((point, index) => {
        point.cpu_ns = [2, 20, 2][index] * factor;
        point.cpu_min_ns = point.cpu_ns / 2;
        point.cpu_max_ns = point.cpu_ns * 1.5;
        point.gib_min_per_second = point.gib_per_second / 2;
        point.gib_max_per_second = point.gib_per_second * 1.5;
      });
  }
  const state = {
    selected: data.algorithms,
    baseline: "fambo",
    highlight: "tembo_3_4",
    mode: "absolute",
    scale: "linear",
  };
  const raw = buildView(data, state);
  const view = buildView(data, { ...state, smoothing: "3", bands: "focus" });
  assert.deepEqual(
    view.series[0].chartPoints.map((point) => point.value),
    [8, 11, 8],
  );
  assert.deepEqual(
    view.series.map((line) => line.points),
    raw.series.map((line) => line.points),
  );
  assert.deepEqual(view.rankings, raw.rankings);
  assert.equal(csvText(view), csvText(raw));
  assert.deepEqual(
    buildComparison(data, view.state).rows,
    buildComparison(data, raw.state).rows,
  );
  assert.equal((renderSvg(view).match(/data-band=/g) || []).length, 2);
  assert.equal((renderSvg(raw).match(/data-band=/g) || []).length, 0);
  assert(renderSvg(view).includes("3-point weighted smoothing"));
  assert(renderSvg(view).includes('opacity="0.18"'));
  const geometry = chartGeometry(view);
  assert.equal(
    hoveredAlgorithm(view, { x: geometry.x(64), y: geometry.y(11) }),
    "fambo",
  );
  const relative = buildView(data, {
    ...state,
    mode: "relative",
    smoothing: "5",
    bands: "focus",
  });
  assert(relative.series[0].chartPoints.every((point) => point.value === 100));
  assert(
    relative.series[0].chartPoints.every(
      (point) => point.lower === 50 && point.upper === 150,
    ),
  );
  assert.equal(
    rangeSeries(
      buildView(data, {
        ...state,
        baseline: "fambo",
        highlight: "fambo",
        bands: "focus",
      }),
    ).length,
    1,
  );
  const rate = buildView(data, {
    ...state,
    metric: "throughput",
    bands: "focus",
  });
  assert.equal(rate.series[0].points[0].lower, 2);
  assert.equal(rate.series[0].points[0].upper, 6);
  assert.equal(smoothPoints([], "33").length, 0);
  assert.deepEqual(smoothPoints([{ bytes: 1, value: 7 }], "33")[0].value, 7);
  assert.equal(
    normalizeState(data, { smoothing: "999", bands: "invalid" }).smoothing,
    "off",
  );
  const missing = buildView(fixture, { bands: "focus", smoothing: "33" });
  assert.equal((renderSvg(missing).match(/data-band=/g) || []).length, 0);
  assert(!renderSvg(missing).includes("Shading:"));
});

test("range hover keeps geometry stable and large displays avoid argument-count limits", () => {
  const data = structuredClone(fixture);
  for (const [name, workloads] of Object.entries(data.profiles.test.algorithms))
    for (const points of Object.values(workloads))
      for (const point of points) {
        point.cpu_min_ns = point.cpu_ns / 2;
        point.cpu_max_ns = point.cpu_ns * (name === "tembo_3_4" ? 10 : 2);
      }
  const state = {
    selected: data.algorithms,
    baseline: "fambo",
    highlight: "fambo",
    bands: "focus",
    scale: "linear",
  };
  const view = buildView(data, state);
  const other = buildView(data, { ...state, highlight: "tembo_3_4" });
  const geometry = chartGeometry(view);
  assert.equal(geometry.yMax, chartGeometry(other).yMax);
  assert.equal(geometry.yMin, chartGeometry(other).yMin);
  assert(geometry.yMax >= 120);
  assert.equal((renderRangeBands(view).match(/data-band=/g) || []).length, 1);
  assert.equal(
    (renderRangeBands(view, "tembo_3_4").match(/data-band=/g) || []).length,
    2,
  );
  assert(chartOptionsText(view, "tembo_3_4").includes("fambo, tembo_3_4"));
  assert.equal(view.state.highlight, "fambo");
  for (const [mode, names] of [
    ["off", []],
    ["highlight", ["tembo_3_4"]],
    ["reference", ["fambo"]],
    ["focus", ["fambo", "tembo_3_4"]],
  ]) {
    const configured = buildView(data, {
      ...state,
      bands: mode,
      highlight: "tembo_3_4",
    });
    assert.deepEqual(
      rangeSeries(configured).map((line) => line.name),
      names,
    );
    assert.equal(decodeState(data, encodeState(configured.state)).bands, mode);
  }
  const reference = buildView(data, {
    ...state,
    bands: "reference",
    highlight: "tembo_3_4",
  });
  assert(chartGeometry(reference).yMax < geometry.yMax);
  assert.equal(
    (renderRangeBands(reference, "tembo_3_4").match(/data-band=/g) || [])
      .length,
    1,
  );
  view.series = [
    {
      chartPoints: Array.from({ length: 56000 }, (_, index) => ({
        bytes: index + 1,
        value: 2,
        lower: 1,
        upper: 3,
      })),
    },
  ];
  const large = chartGeometry(view);
  assert.equal(large.xMax, 56000);
  assert(large.yMin <= 1 && large.yMax >= 3);
});

function relativeFixture() {
  const data = structuredClone(fixture);
  for (const [name, workloads] of Object.entries(data.profiles.test.algorithms))
    for (const points of Object.values(workloads))
      points.forEach((point, index) => {
        if (name === "tembo_3_4") {
          point.cpu_ns = [4, 2, 8][index];
          point.gib_per_second = [10, 4, 16][index];
        }
        point.cpu_min_ns = point.cpu_ns * 0.75;
        point.cpu_max_ns = point.cpu_ns * 1.25;
        point.gib_min_per_second = point.gib_per_second * 0.75;
        point.gib_max_per_second = point.gib_per_second * 1.25;
      });
  return data;
}

test("relative reference shading remains gray when its curve is hidden and supports pointwise fastest", () => {
  const data = relativeFixture();
  const original = structuredClone(data);
  const view = buildView(data, {
    selected: ["tembo_3_4"],
    baseline: "fambo",
    highlight: "tembo_3_4",
    mode: "relative",
    smoothing: "3",
    bands: "focus",
  });
  assert.deepEqual(
    view.series.map((line) => line.name),
    ["tembo_3_4"],
  );
  assert(
    view.referenceBand.chartPoints.every(
      (point) =>
        point.value === 100 && point.lower === 75 && point.upper === 125,
    ),
  );
  assert.equal(view.referenceBand.color, "#64748b");
  assert.equal(
    (renderSvg(view).match(/data-reference-band=/g) || []).length,
    1,
  );
  assert(!renderSvg(view).includes('data-series="fambo"'));
  assert(
    !csvText(view)
      .split("\n")
      .slice(1)
      .some((row) => row.startsWith("fambo,")),
  );
  assert.deepEqual(
    view.rankings.map((row) => row.name),
    ["tembo_3_4"],
  );
  for (const [metric, names] of [
    ["cpu", ["fambo", "tembo_3_4", "fambo"]],
    ["throughput", ["tembo_3_4", "fambo", "tembo_3_4"]],
  ]) {
    const fastest = buildView(data, {
      selected: data.algorithms,
      baseline: "fastest",
      mode: "relative",
      bands: "reference",
      metric,
    });
    assert.deepEqual(
      fastest.referenceBand.points.map((point) => point.source_algorithm),
      names,
    );
    assert(
      fastest.referenceBand.points.every(
        (point) =>
          point.value === 100 && point.lower === 75 && point.upper === 125,
      ),
    );
    assert.equal(rangeSeries(fastest)[0].name, "fastest");
    assert(renderSvg(fastest).includes('data-reference-band=""'));
  }
  assert.deepEqual(data, original);
  assert(
    !renderSvg(
      buildView(fixture, { mode: "relative", bands: "reference" }),
    ).includes('data-reference-band=""'),
  );
});

test("independent relative display caps preserve values and stay inside exact limits with clean ticks", () => {
  const data = structuredClone(fixture);
  data.algorithms.push("low");
  data.profiles.test.algorithms.low = {
    exact: cases(0.2, 1),
    short: cases(0.2, 1),
    web: cases(0.2, 1),
  };
  for (const scale of ["linear", "log"])
    for (const metric of ["cpu", "throughput"]) {
      const initial = {
        selected: data.algorithms,
        baseline: "fambo",
        mode: "relative",
        scale,
        metric,
      };
      const raw = buildView(data, initial);
      for (const above of ["auto", "5", "10", "20", "50", "100"])
        for (const below of ["auto", "5", "10", "20", "50", "100"]) {
          const view = buildView(data, {
            ...initial,
            relative_positive: above,
            relative_negative: below,
          });
          const geometry = chartGeometry(view);
          if (above !== "auto")
            assert.equal(geometry.yMax, 100 + Number(above));
          if (below !== "auto" && !(scale === "log" && below === "100"))
            assert.equal(geometry.yMin, 100 - Number(below));
          if (scale === "log") assert(geometry.yMin > 0);
          assert(geometry.ticks.includes(100));
          assert(
            geometry.ticks.every(
              (tick) => tick >= geometry.yMin && tick <= geometry.yMax,
            ),
          );
          assert.equal(csvText(view), csvText(raw));
          assert.deepEqual(view.rankings, raw.rankings);
          assert.equal(
            decodeState(data, encodeState(view.state)).relative_positive,
            above,
          );
          assert.equal(
            decodeState(data, encodeState(view.state)).relative_negative,
            below,
          );
        }
    }
  const limited = buildView(data, {
    selected: data.algorithms,
    baseline: "fambo",
    mode: "relative",
    relative_positive: "20",
    relative_negative: "10",
  });
  assert.equal(chartGeometry(limited).yMin, 90);
  assert.equal(chartGeometry(limited).yMax, 120);
  assert(renderSvg(limited).includes('clip-path="url(#plot-clip)"'));
  assert(renderSvg(limited).includes(">90%</text>"));
  assert(renderSvg(limited).includes(">120%</text>"));
  const absolute = buildView(data, {
    mode: "absolute",
    relative_positive: "5",
    relative_negative: "10",
  });
  const unrestricted = buildView(data, { mode: "absolute" });
  assert.equal(chartGeometry(absolute).yMin, chartGeometry(unrestricted).yMin);
  assert.equal(chartGeometry(absolute).yMax, chartGeometry(unrestricted).yMax);
  assert.equal(
    normalizeState(data, { relative_positive: "7", relative_negative: "bad" })
      .relative_positive,
    "auto",
  );
});

test("observed range payloads decode independently of sample means and reject corrupt encodings", async () => {
  const data = structuredClone(fixture);
  data.profiles.test.range_encoding = "min-max-v1";
  data.profiles.test.sample_ranges = {
    fambo: "kE4AAAAAAAAAALDqAQAAAAAAAAAAkE4AAAAAAAAAALDqAQAAAAAAAAAA",
  };
  const decoded = await decodePayload(JSON.stringify(data));
  const point = decoded.profiles.test.algorithms.fambo.exact[0];
  assert.equal(point.cpu_ns, 2);
  assert.equal(point.cpu_min_ns, 1);
  assert.equal(point.cpu_max_ns, 3);
  assert.equal(point.gib_min_per_second, 2);
  assert.equal(point.gib_max_per_second, 6);
  assert.equal(
    decoded.profiles.test.algorithms.tembo_3_4.exact[0].cpu_min_ns,
    undefined,
  );
  const altered = structuredClone(data);
  altered.profiles.test.range_encoding = "unknown";
  await assert.rejects(
    decodePayload(JSON.stringify(altered)),
    /Unknown observed range/,
  );
  altered.profiles.test.range_encoding = "min-max-v1";
  altered.profiles.test.sample_ranges.fambo = "";
  await assert.rejects(
    decodePayload(JSON.stringify(altered)),
    /Truncated observed/,
  );
  altered.profiles.test.sample_ranges = { missing: "AA==" };
  await assert.rejects(
    decodePayload(JSON.stringify(altered)),
    /unknown algorithm/,
  );
});

test("saved UI round-trips all controls and selections within a cookie-sized payload", () => {
  const data = bundleData().catalog;
  const state = normalizeState(data, {
    profile: "dense--dense-macos-apple-m5-o3",
    analysis: "matrix",
    selected: data.algorithms,
    chart_algorithm: "fambo_next6",
    config_draw: "bands",
    config_highlight: "dense--dense-macos-apple-m5-o3",
    metric: "throughput",
    mode: "relative",
    baseline: "fambo_next6",
    highlight: "fambo_next7",
    best: "all",
    workload: "web",
    minimum: 17,
    maximum: 1048576,
    table_sort: "short",
    table_rank: "points",
    left_panel: "closed",
    right_panel: "open",
    smoothing: "17",
    x_scale: "linear",
    bands: "focus",
    relative_positive: "20",
    relative_negative: "10",
  });
  const ui = {
    details: ["algorithm-details", "configuration-breakdown"],
    breakdown: "fambo_next7",
    scroll: { window: [0, 720], elements: [[220, 0]] },
  };
  const encoded = encodeSavedUi(data, state, ui);
  assert(encoded.length < 3600);
  assert.deepEqual(decodeSavedUi(data, encoded), { state, ui });
  const ranked = normalizeState(data, {
    ...state,
    rank_top: "20",
    rank_source: "selected",
    rank_pool: data.algorithms,
    selected: data.algorithms.slice(0, 20),
  });
  const rankedCookie = encodeSavedUi(data, ranked, ui);
  assert(rankedCookie.length < 3600);
  assert.deepEqual(decodeSavedUi(data, rankedCookie), { state: ranked, ui });
  assert.equal(decodeSavedUi(data, "broken"), null);
  assert.equal(
    decodeSavedUi(
      { ...data, algorithms: [...data.algorithms, "new-entry"] },
      encoded,
    ),
    null,
  );
});

test("viewer cookies restore controls, panels, disclosures and scroll while explicit bookmarks win", async () => {
  const data = sampleFixture();
  data.default_selected = data.algorithms;
  data.measurement_sets = {
    fixture: { label: "Fixture", description: "Matched fixture captures" },
  };
  data.groups = [
    { id: "all", label: "Algorithms", algorithms: data.algorithms },
  ];
  for (const profile of Object.values(data.profiles))
    profile.measurement_set = "fixture";
  const source = (name) =>
    readFileSync(
      new URL(name, new URL("visualizer/", measurementRoot)),
      "utf8",
    );
  const html = source("template.html")
    .replace("/*__STYLE__*/", source("style.css"))
    .replace("/*__SCRIPT__*/", source("viewer.mjs"))
    .replace('"__DATA__"', JSON.stringify(data));
  const server = createServer((_request, response) => {
    response.setHeader("Content-Type", "text/html");
    response.end(html);
  });
  await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
  const browser = await chromium.launch({ headless: true });
  const directory = mkdtempSync(join(tmpdir(), "mbo-saved-ui-"));
  try {
    const page = await browser.newPage({
      viewport: { width: 1920, height: 800 },
    });
    const errors = [];
    page.on("pageerror", (error) => errors.push(error.message));
    const base = `http://127.0.0.1:${server.address().port}/viewer.html`;
    await page.goto(
      base +
        "#analysis=matrix&show_chart=yes&selected=fambo,tembo_3_4&baseline=fambo&best=9&workload=short&table_sort=web&table_rank=configs",
    );
    await page.waitForFunction(
      () => !document.querySelector("#export-comparison").disabled,
    );
    const originalCurve = await page
      .locator('#chart [data-series] polyline[data-algorithm="fambo"]')
      .getAttribute("points");
    await page.selectOption("#smoothing", "5");
    await page.selectOption("#bands", "focus");
    assert.notEqual(
      await page
        .locator('#chart [data-series] polyline[data-algorithm="fambo"]')
        .getAttribute("points"),
      originalCurve,
    );
    assert.match(
      await page.locator("#chart-options-note").textContent(),
      /No recorded sample ranges/,
    );
    await page.locator("#algorithm-details summary").click();
    await page.locator('[data-breakdown="tembo_3_4"]').click();
    await page.locator("#toggle-left-panel").click();
    await page.evaluate(() => window.scrollTo(0, 300));
    const bookmark = new URL(page.url()).hash;
    await page.reload();
    await page.waitForFunction(
      () =>
        !document.querySelector("#export-comparison").disabled &&
        document.querySelector("#algorithm-details").open &&
        document.querySelector("#configuration-breakdown").open,
    );
    assert.equal(new URL(page.url()).hash, bookmark);
    assert.equal(await page.locator("#controls-content").isVisible(), false);
    assert.match(
      await page.locator("#breakdown-title").textContent(),
      /tembo_3_4/,
    );
    await page.waitForFunction(() => scrollY >= 299);
    const cookies = (await page.context().cookies()).filter((cookie) =>
      cookie.name.startsWith("mbo_hash_viewer_"),
    );
    assert.equal(cookies.length, 1);
    assert.equal(cookies[0].sameSite, "Lax");
    assert(cookies[0].expires > Date.now() / 1000);
    assert(cookies[0].value.length < 4096);
    await page.goto("about:blank");
    await page.goto(base);
    await page.waitForFunction(
      () => document.querySelector("#algorithm-details")?.open,
    );
    assert.equal(new URL(page.url()).hash, bookmark);
    assert.equal(await page.locator("#smoothing").inputValue(), "5");
    assert.equal(await page.locator("#bands").inputValue(), "focus");
    await page.goto("about:blank");
    await page.goto(base + "#profile=test&selected=fambo&workload=exact");
    await page.waitForSelector("#chart svg");
    assert.equal(await page.locator("#workload").inputValue(), "exact");
    assert.equal(await page.locator("#controls-content").isVisible(), true);
    assert.equal(
      await page.locator("#algorithm-details").evaluate((node) => node.open),
      false,
    );
    assert.equal(
      await page.locator("#chart [data-series] polyline").count(),
      1,
    );
    const file = join(directory, "viewer.html");
    writeFileSync(file, html);
    const offline = new URL("file://" + file);
    offline.hash = "selected=fambo&workload=web&best=all&left_panel=closed";
    await page.goto(offline.href);
    await page.waitForFunction(
      () => document.querySelector("#chart svg") && localStorage.length > 0,
    );
    const offlineBookmark = new URL(page.url()).hash;
    await page.goto("about:blank");
    offline.hash = "";
    await page.goto(offline.href);
    await page.waitForSelector("#chart svg");
    assert.equal(new URL(page.url()).hash, offlineBookmark);
    assert.equal(await page.locator("#workload").inputValue(), "web");
    assert.equal(await page.locator("#controls-content").isVisible(), false);
    assert.deepEqual(errors, []);
  } finally {
    await browser.close();
    await new Promise((resolve) => server.close(resolve));
    rmSync(directory, { recursive: true, force: true });
  }
});

test("configuration tables count point wins, equal-weight configuration means, ranges and sample choices", () => {
  const data = sampleFixture();
  for (const profile of Object.values(data.profiles))
    profile.measurement_set = "same-experiment";
  data.profiles["test-o3"].profile_family = "other-machine";
  for (const workloads of Object.values({
    tembo: data.profiles["test-o3"].algorithms.tembo_3_4,
  }))
    for (const points of Object.values(workloads))
      for (const point of points)
        for (const key of Object.keys(point))
          if (key.startsWith("cpu_") || key === "mean_cpu_ns")
            point[key] *= 0.5;
  const state = normalizeState(data, {
    analysis: "matrix",
    selected: data.algorithms,
    baseline: "fambo",
    best: "7",
    minimum: 64,
    maximum: 64,
    comparison_minimum: 64,
    comparison_maximum: 64,
  });
  assert.deepEqual(state.configs, ["test", "test-o3"]);
  assert.deepEqual(decodeState(data, encodeState(state)), state);
  const result = buildComparison(data, state),
    row = result.rows.find((row) => row.name === "tembo_3_4");
  assert(Math.abs(row.overall - Math.sqrt(8 / 9)) < 1e-12);
  assert.equal(row.workloads.exact.wins, 1);
  assert.equal(row.workloads.exact.points, 2);
  assert.equal(row.workloads.exact.win_percent, 50);
  assert.equal(row.workloads.exact.config_wins, 1);
  assert.equal(row.workloads.web.points, 2);
  assert.equal(row.workloads.short.points, 2);
  assert.equal(
    result.rows.find((row) => row.name === "fambo").workloads.exact.wins,
    0,
  );
  assert(
    comparisonCsv(result).includes(
      '"point_win_percent","configuration_wins","configurations"',
    ),
  );
  assert.equal(comparisonCsv(result).trim().split("\n").length, 1 + 2 * 3 * 3);
  const all = buildComparison(data, { ...state, best: "all" }).rows.find(
    (row) => row.name === "tembo_3_4",
  );
  assert(Math.abs(all.overall - Math.sqrt(2 / 9)) < 1e-12);
  const rate = buildComparison(data, {
    ...state,
    metric: "throughput",
  }).rows.find((row) => row.name === "tembo_3_4");
  assert.equal(rate.workloads.exact.config_wins, 2);
  assert(Math.abs(rate.change - 100 * (13 / 7 - 1)) < 1e-12);
  const one = buildComparison(data, { ...state, configs: ["test"] });
  assert.equal(
    one.rows.find((row) => row.name === "tembo_3_4").workloads.exact
      .win_percent,
    0,
  );
  const empty = normalizeState(data, { ...state, configs: [] });
  assert.deepEqual(decodeState(data, encodeState(empty)).configs, []);
  assert.equal(buildComparison(data, empty).rows.length, 0);
  assert.equal(
    buildComparison(data, { ...state, selected: [] }).rows.length,
    0,
  );
  data.profiles["test-o3"].algorithm_metadata = {
    tembo_3_4: { quality: "fail" },
  };
  data.algorithm_metadata = {
    fambo: { quality: "pass" },
    tembo_3_4: { quality: "pass" },
  };
  const filtered = normalizeState(data, { ...state, quality: "pass" });
  assert.deepEqual(availableNames(data, filtered), ["fambo"]);
  assert.deepEqual(filtered.selected, state.selected);
  assert.deepEqual(
    availableNames(data, { ...filtered, configs: ["test"] }),
    data.algorithms,
  );
  data.profiles["test-o3"].algorithms.tembo_3_4.web.splice(1, 1);
  assert.deepEqual(buildComparison(data, state).excluded, ["tembo_3_4"]);
  const different = structuredClone(data.profiles.test);
  different.measurement_set = "another-experiment";
  data.profiles.other = different;
  assert.deepEqual(comparisonConfigs(data, "test"), ["test", "test-o3"]);
  assert.deepEqual(
    normalizeState(data, { ...state, measurement_set: "another-experiment" })
      .configs,
    ["other"],
  );
});

test("workload ranking independently selects CPU, point wins or configuration wins", () => {
  const names = ["baseline", "fast_mean", "more_points", "more_configs"];
  const captures = [
    [
      [10, 10, 10],
      [1, 11, 11],
      [9, 9, 30],
      [9, 9, 9],
    ],
    [
      [10, 10, 10],
      [11, 11, 11],
      [9, 9, 30],
      [9, 9, 9],
    ],
  ];
  const data = {
    algorithms: names,
    profiles: Object.fromEntries(
      captures.map((rows, index) => [
        `capture-${index}`,
        {
          label: `Capture ${index}`,
          measurement_set: "same-experiment",
          algorithms: Object.fromEntries(
            names.map((name, algorithm) => [
              name,
              Object.fromEntries(
                ["exact", "web", "short"].map((workload) => [
                  workload,
                  rows[algorithm].map((cpu_ns, point) => ({
                    bytes: [16, 64, 128][point],
                    cpu_ns,
                    gib_per_second: 1 / cpu_ns,
                  })),
                ]),
              ),
            ]),
          ),
        },
      ]),
    ),
  };
  const state = normalizeState(data, {
    analysis: "matrix",
    baseline: "baseline",
    selected: names.slice(1),
  });
  const expected = {
    metric: ["fast_mean", "more_configs", "more_points"],
    points: ["more_configs", "more_points", "fast_mean"],
    configs: ["more_configs", "fast_mean", "more_points"],
  };
  for (const table_sort of ["overall", "exact", "web", "short"])
    for (const table_rank of Object.keys(expected)) {
      const selection = normalizeState(data, {
        ...state,
        table_sort,
        table_rank,
      });
      assert.deepEqual(decodeState(data, encodeState(selection)), selection);
      const result = buildComparison(data, selection);
      assert.deepEqual(
        result.rows.map((row) => row.name),
        expected[table_rank],
      );
      const points = result.rows.find((row) => row.name === "more_points");
      assert.equal(points.overall_win_percent, (100 * 2) / 3);
      assert.equal(points.overall_config_wins, 0);
    }
  assert.deepEqual(
    buildComparison(data, {
      ...state,
      table_sort: "name",
      table_rank: "points",
    }).rows.map((row) => row.name),
    ["fast_mean", "more_configs", "more_points"],
  );
  const rate = buildComparison(data, {
    ...state,
    metric: "throughput",
    table_rank: "configs",
  });
  assert.deepEqual(
    rate.rows.map((row) => row.name),
    expected.configs,
  );
});

test("win-based rankings require a named reference for CPU and throughput", async () => {
  const data = comparisonRangeFixture();
  for (const metric of ["cpu", "throughput"]) {
    for (const table_rank of ["points", "configs"]) {
      const input = {
        metric,
        table_rank,
        baseline: "fastest",
        selected: ["fambo", "tembo_3_4"],
        rank_top: "1",
      };
      const result = buildComparison(data, input);
      assert.equal(result.state.table_rank, "metric");
      assert.deepEqual(
        result.rows,
        buildComparison(data, { ...input, table_rank: "metric" }).rows,
      );
      assert.equal(
        buildComparison(data, { ...input, baseline: "fambo" }).state.table_rank,
        table_rank,
      );
    }
  }

  await fixturePage(
    data,
    "view=matrix&baseline=fastest&table_rank=configs",
    async (page) => {
      const rank = page.locator("#table-rank");
      const criteria = rank.locator(
        'option[value="points"], option[value="configs"]',
      );
      const disabled = () =>
        criteria.evaluateAll((items) => items.map((item) => item.disabled));
      assert.equal(await rank.inputValue(), "metric");
      assert.deepEqual(await disabled(), [true, true]);
      assert.match(
        await page.locator("#comparison-basis").textContent(),
        /Choose a named reference/,
      );
      await page.selectOption("#baseline", "fambo");
      assert.deepEqual(await disabled(), [false, false]);
      await rank.selectOption("points");
      assert.equal(await rank.inputValue(), "points");
      await page.selectOption("#baseline", "fastest");
      assert.equal(await rank.inputValue(), "metric");
      assert.deepEqual(await disabled(), [true, true]);
    },
  );
});

test("optimization and averaging choices change curves, matched baselines, rankings and exports", () => {
  const data = sampleFixture();
  for (const [best, cpu, speed] of [
    ["3", 1, 9],
    ["5", 2, 8],
    ["7", 3, 7],
    ["9", 4, 6],
    ["all", 9, 5],
  ]) {
    const view = buildView(data, {
      profile: "test",
      optimization: "O3",
      best,
      mode: "absolute",
      selected: data.algorithms,
    });
    assert.equal(view.state.profile, "test-o3");
    assert.equal(view.series[0].points[0].cpu_ns, cpu * 0.5);
    assert.equal(view.series[0].points[0].gib_per_second, speed * 2);
    assert.deepEqual(
      decodeState(data, "#" + encodeState(view.state)),
      view.state,
    );
    const rate = buildView(data, { ...view.state, metric: "throughput" });
    assert.equal(rate.series[0].points[0].raw, speed * 2);
    assert(
      csvText(view).includes("optimization,averaged_samples,total_samples"),
    );
    assert(csvText(view).includes(`O3,${best === "all" ? 11 : best},11`));
  }
  const fastest = buildView(data, {
    best: "3",
    mode: "relative",
    baseline: "fambo",
    selected: data.algorithms,
  });
  const all = buildView(data, {
    best: "all",
    mode: "relative",
    baseline: "fambo",
    selected: data.algorithms,
  });
  assert.equal(fastest.series[1].points[0].value, 200);
  assert(Math.abs(all.series[1].points[0].value - (100 * 6) / 9) < 1e-9);
  assert.equal(fastest.rankings[0].name, "fambo");
  assert.equal(all.rankings[0].name, "tembo_3_4");
  assert(renderSvg(all).includes("mean of all 11 samples"));
  assert(renderSvg(fastest).includes("mean fastest 3/11"));
  assert.equal(normalizeState(data, { profile: "test-o3" }).optimization, "O3");
  assert.equal(normalizeState(data, { best: "median" }).best, "7");
});

test("measurement sets preserve explicit profiles and choose only measured CPU and optimization combinations", () => {
  const data = sampleFixture();
  data.default_mode = "relative";
  data.measurement_sets = {
    control: { label: "Controls" },
    split: { label: "Deferred folds" },
  };
  for (const profile of Object.values(data.profiles)) {
    profile.architecture = "apple-m1";
    profile.measurement_set = "control";
  }
  for (const [id, profile] of Object.entries(structuredClone(data.profiles))) {
    data.profiles[id + "-m5"] = { ...profile, architecture: "apple-m5" };
    data.profiles[id + "-split"] = {
      ...profile,
      architecture: "apple-m5",
      measurement_set: "split",
    };
  }
  const state = normalizeState(data, {
    profile: "test",
    architecture: "apple-m1",
    optimization: "O3",
    measurement_set: "split",
    best: "9",
  });
  assert.equal(state.profile, "test-o3-split");
  assert.equal(state.architecture, "apple-m5");
  assert.equal(state.optimization, "O3");
  assert.equal(state.measurement_set, "split");
  assert.equal(state.best, "9");
  assert.equal(state.mode, "relative");
  assert.equal(
    normalizeState(data, { profile: "test-o3-split" }).measurement_set,
    "split",
  );
  assert.equal(
    normalizeState(data, { ...state, measurement_set: "missing" })
      .measurement_set,
    "split",
  );
  assert.equal(
    normalizeState(data, { ...state, measurement_set: "control" }).profile,
    "test-o3-m5",
  );
  assert.deepEqual(decodeState(data, encodeState(state)), state);
  const csv = csvText(buildView(data, state));
  assert(csv.includes("total_samples,architecture,measurement_set"));
  assert(csv.includes("O3,9,11,apple-m5,split"));
  assert.equal(normalizeState(fixture).measurement_set, undefined);
});

test("external measurement files load completely once and reject mismatched or missing data", async () => {
  const data = sampleFixture();
  const expected = structuredClone(data.profiles.test);
  expected.architecture = "apple-m5";
  expected.measurement_set = "dense";
  const key = "1".repeat(64),
    filename = `measurements-${key}.data.js`;
  data.profiles.test = {
    ...expected,
    algorithms: Object.fromEntries(data.algorithms.map((name) => [name, true])),
    external_data: [{ file: filename, key }],
  };
  const payload = gzipSync(
    JSON.stringify({ profiles: { test: expected } }),
  ).toString("base64");
  let loads = 0;
  const transport = async (file) => {
    assert.equal(file, filename);
    loads += 1;
    (globalThis.MBO_HASH_CHUNKS ||= {})[key] = payload;
  };
  await Promise.all([
    loadProfileMeasurements(data, "test", "file:///tmp/viewer.html", transport),
    loadProfileMeasurements(data, "test", "file:///tmp/viewer.html", transport),
  ]);
  assert.equal(loads, 1);
  assert.deepEqual(data.profiles.test.algorithms, expected.algorithms);
  assert.equal(data.profiles.test.external_data, undefined);
  assert.equal(data.profiles.test.loading, undefined);
  assert.equal(globalThis.MBO_HASH_CHUNKS[key], undefined);
  await loadProfileMeasurements(
    data,
    "test",
    "file:///tmp/viewer.html",
    transport,
  );
  assert.equal(loads, 1);
  for (const [change, pattern] of [
    [{ architecture: "apple-m1" }, /does not match/],
    [{ algorithms: {} }, /omit algorithms/],
  ]) {
    const invalid = structuredClone(data);
    invalid.profiles.test.external_data = [{ file: filename, key }];
    await assert.rejects(
      loadProfileMeasurements(
        invalid,
        "test",
        "file:///tmp/viewer.html",
        async () => {
          globalThis.MBO_HASH_CHUNKS[key] = gzipSync(
            JSON.stringify({ profiles: { test: { ...expected, ...change } } }),
          ).toString("base64");
        },
      ),
      pattern,
    );
    assert.equal(invalid.profiles.test.loading, undefined);
    assert(invalid.profiles.test.external_data);
  }
  const missing = structuredClone(data);
  missing.profiles.test.external_data = [{ file: filename, key }];
  delete globalThis.MBO_HASH_CHUNKS[key];
  await assert.rejects(
    loadProfileMeasurements(
      missing,
      "test",
      "file:///tmp/viewer.html",
      async () => {},
    ),
    /no payload/,
  );
  missing.profiles.test.external_data[0].file = "../outside.data.js";
  await assert.rejects(
    loadProfileMeasurements(
      missing,
      "test",
      "file:///tmp/viewer.html",
      async () => {},
    ),
    /Invalid measurement file/,
  );
});

test("a catalog retains each capture's metadata and exposes only its recorded averaging choices", () => {
  const data = sampleFixture();
  data.algorithm_metadata = {
    fambo: { quality: "pass", bits: 64, license: "global-license" },
  };
  assert(
    availableNames(
      data,
      normalizeState(data, { profile: "test", quality: "pass" }),
    ).includes("fambo"),
  );
  data.profiles.test.algorithm_metadata = {
    fambo: { quality: "fail", bits: 64, license: "test-license" },
  };
  assert(
    !availableNames(
      data,
      normalizeState(data, { profile: "test", quality: "pass" }),
    ).includes("fambo"),
  );
  assert.equal(
    buildView(data, { profile: "test" }).metadata.fambo.license,
    "test-license",
  );
  data.profiles.test.sample_choices = ["3"];
  data.profiles.test.aggregation = { repetitions: 9, kept: 3 };
  for (const points of Object.values(data.profiles.test.algorithms.fambo))
    for (const point of points) point.cpu_ns = point.cpu_best3_ns;
  const view = buildView(data, {
    profile: "test",
    best: "all",
    selected: ["fambo"],
  });
  assert.equal(view.state.best, "3");
  assert.equal(view.series[0].points[0].cpu_ns, 1);
  assert(csvText(view).includes("O2,3,9"));
});

test("external gzip measurements switch offline, retain controls and recover from a missing file", async () => {
  const directory = mkdtempSync(join(tmpdir(), "mbo-external-viewer-"));
  const data = sampleFixture();
  data.groups = [
    { id: "fixtures", label: "Algorithms", algorithms: data.algorithms },
  ];
  data.measurement_sets = {
    registry: { label: "Registry", description: "Matched measurements." },
  };
  data.profile_groups = [{ label: "Machine", profiles: ["test"] }];
  const files = [];
  for (const [index, [name, profile]] of Object.entries(
    data.profiles,
  ).entries()) {
    profile.architecture = "apple-m5";
    profile.measurement_set = "registry";
    const key = String(index + 1).repeat(64);
    const file = `measurements-${key}.data.js`;
    const payload = gzipSync(
      JSON.stringify({ profiles: { [name]: profile } }),
    ).toString("base64");
    writeFileSync(
      join(directory, file),
      `globalThis.MBO_HASH_CHUNKS ??= {}; globalThis.MBO_HASH_CHUNKS["${key}"] = "${payload}";`,
    );
    files.push(file);
    data.profiles[name] = {
      ...profile,
      algorithms: Object.fromEntries(
        Object.keys(profile.algorithms).map((algorithm) => [algorithm, true]),
      ),
      external_data: [{ file, key }],
    };
  }
  const source = (name) =>
    readFileSync(
      new URL(
        "../../mbo/hash/measurements/visualizer/" + name,
        import.meta.url,
      ),
      "utf8",
    );
  const html = source("template.html")
    .replace("/*__STYLE__*/", source("style.css"))
    .replace("/*__SCRIPT__*/", source("viewer.mjs"))
    .replace('"__DATA__"', JSON.stringify(data));
  writeFileSync(join(directory, "visualizer.html"), html);
  const options = { headless: true };
  if (process.env.CHROME_PATH) options.executablePath = process.env.CHROME_PATH;
  const browser = await chromium.launch(options);
  try {
    const page = await browser.newPage({ acceptDownloads: true });
    const errors = [],
      external = [];
    page.on("pageerror", (error) => errors.push(error.message));
    page.on("request", (request) => {
      if (/^https?:/.test(request.url())) external.push(request.url());
    });
    const url = new URL("file://" + join(directory, "visualizer.html"));
    await page.goto(url.href);
    await page.waitForSelector("#chart svg");
    assert.equal(await page.locator("#architecture").inputValue(), "apple-m5");
    await page.locator("#optimization").selectOption("O3");
    await settle(page);
    await page.waitForFunction(
      () => !document.getElementById("controls").inert,
    );
    assert.deepEqual(errors, []);
    assert.equal(await page.locator("#message").textContent(), "");
    await page.waitForSelector("#chart svg");
    await page.locator("#best").selectOption("5");
    const pending = page.waitForEvent("download");
    await page.locator("#export-csv").click();
    const csv = readFileSync(await (await pending).path(), "utf8");
    assert(csv.includes("O3,5,11,apple-m5,registry"));
    assert(csv.includes("fambo,64,exact,16,1,"));
    const bookmark = page.url();
    await page.reload();
    await page.waitForSelector("#chart svg");
    assert.equal(page.url(), bookmark);
    await page.locator("#optimization").selectOption("O2");
    await settle(page);
    await page.waitForSelector("#chart svg");
    // Reload clears the loaded O3 profile, so the missing-data path is exercised.
    rmSync(join(directory, files[1]));
    await page.reload();
    await page.waitForSelector("#chart svg");
    await page.locator("#optimization").selectOption("O3");
    await page.waitForFunction(() =>
      document
        .getElementById("message")
        .textContent.includes("Missing measurement file"),
    );
    assert.equal(await page.locator("#export-csv").isDisabled(), true);
    await page.locator("#optimization").selectOption("O2");
    await settle(page);
    await page.waitForSelector("#chart svg");
    assert.equal(await page.locator("#export-csv").isDisabled(), false);
    assert.deepEqual(errors, []);
    assert.deepEqual(external, []);
  } finally {
    await browser.close();
    rmSync(directory, { recursive: true, force: true });
  }
});

test("architecture, optimization and offline page routing preserve the complete comparison", () => {
  const data = sampleFixture();
  for (const profile of Object.values(data.profiles))
    profile.architecture = "apple-m1";
  for (const [id, profile] of Object.entries(structuredClone(data.profiles))) {
    const name = id + "-m5";
    data.profiles[name] = {
      ...profile,
      architecture: "apple-m5",
      deferred: true,
      algorithms: Object.fromEntries(
        data.algorithms.map((algorithm) => [algorithm, true]),
      ),
    };
    (data.profile_routes ||= {})[name] = "advanced.html";
  }
  const selected = {
    profile: "test",
    architecture: "apple-m5",
    optimization: "O3",
    best: "9",
    selected: ["tembo_3_4"],
    baseline: "fambo",
    highlight: "tembo_3_4",
    mode: "relative",
    minimum: 17,
    maximum: 128,
  };
  const state = normalizeState(data, selected);
  assert.equal(state.profile, "test-o3-m5");
  assert.equal(state.architecture, "apple-m5");
  assert.equal(state.optimization, "O3");
  assert.equal(state.best, "9");
  const href = profileViewerHref(
    data,
    state,
    "file:///tmp/viewer/visualizer.html",
  );
  assert(href.startsWith("file:///tmp/viewer/advanced.html#"));
  assert.deepEqual(decodeState(data, new URL(href).hash), state);
  assert.throws(() => buildView(data, state), /before rendering/);
  delete data.profiles[state.profile].deferred;
  data.profiles[state.profile].algorithms = structuredClone(
    data.profiles["test-o3"].algorithms,
  );
  const view = buildView(data, state);
  assert.equal(profileViewerHref(data, state, href), null);
  assert(csvText(view).includes("total_samples,architecture"));
  assert(csvText(view).includes("O3,9,11,apple-m5"));
  assert.equal(
    normalizeState(data, { ...state, architecture: "unsupported" })
      .architecture,
    "apple-m5",
  );
  assert.equal(
    normalizeState(data, { profile: "test", architecture: "unsupported" })
      .architecture,
    "apple-m1",
  );
  assert.equal(normalizeState(fixture).architecture, undefined);
  data.profiles[state.profile].deferred = true;
  delete data.profile_routes[state.profile];
  assert.throws(
    () => profileViewerHref(data, state, href),
    /No viewer contains/,
  );
});

test("packed sample decoding rejects unknown versions and incomplete data", async () => {
  await assert.rejects(
    decodePayload(
      JSON.stringify({ profiles: { bad: { sample_encoding: "unknown" } } }),
    ),
    /Unknown sample encoding/,
  );
  const profile = {
    sample_encoding: "mean-best-3-5-7-9-all-v3",
    point_sizes: { exact: [1], short: [], web: [] },
    rate_predictors: [931323],
    algorithms: { fambo: "" },
  };
  await assert.rejects(
    decodePayload(JSON.stringify({ profiles: { bad: profile } })),
    /Truncated sample data/,
  );
});

test("linear axes use clean intervals at small and large scales", () => {
  assert.deepEqual(linearAxis(0, 49.84).ticks, [0, 10, 20, 30, 40, 50]);
  assert.deepEqual(
    linearAxis(0, 0.04984).ticks,
    [0, 0.01, 0.02, 0.03, 0.04, 0.05],
  );
  assert.deepEqual(
    linearAxis(0, 49840).ticks,
    [0, 10000, 20000, 30000, 40000, 50000],
  );
  const narrow = linearAxis(99.85, 100.23, 100);
  assert(narrow.ticks.includes(100));
  assert(narrow.minimum <= 99.85 && narrow.maximum >= 100.23);
  assert(narrow.ticks.length <= 8);
  assert(!narrow.ticks.some((tick) => Object.is(tick, -0)));
});

test("relative linear and logarithmic axes always label the 100 percent reference", () => {
  for (const scale of ["linear", "log"]) {
    const view = buildView(fixture, { mode: "relative", scale });
    assert(chartGeometry(view).ticks.includes(100));
    assert(renderSvg(view).includes(">100%</text>"));
    assert(!renderSvg(view).includes("19.936"));
  }
  const close = structuredClone(fixture);
  close.profiles.test.algorithms.tembo_3_4 = {
    exact: cases(2.001, 4),
    short: cases(2.001, 4),
    web: cases(2.001, 4),
  };
  const narrow = chartGeometry(
    buildView(close, { mode: "relative", baseline: "fambo", scale: "linear" }),
  );
  assert(narrow.yMax - narrow.yMin < 1);
  const tiny = structuredClone(fixture);
  tiny.profiles.test.algorithms.tembo_3_4 = {
    exact: cases(0.0001, 4),
    short: cases(0.0001, 4),
    web: cases(0.0001, 4),
  };
  const logarithmic = chartGeometry(
    buildView(tiny, { mode: "relative", baseline: "fambo", scale: "log" }),
  );
  assert(Number.isFinite(logarithmic.yMin) && logarithmic.yMin > 0);
  assert(logarithmic.ticks.includes(100));
});

test("exports label the profile's sample policy while historical captures retain theirs", () => {
  const fresh = structuredClone(fixture);
  fresh.profiles.test.aggregation = { repetitions: 11, kept: 7 };
  const svg = renderSvg(buildView(fresh, {}));
  assert(svg.includes("11 randomized samples"));
  assert(svg.includes("mean fastest 7/11"));
  assert(svg.includes("mean highest 7/11"));
  const historical = renderSvg(buildView(fixture, {}));
  assert(historical.includes("nine rounds"));
  assert(historical.includes("mean fastest 3"));
  assert(!historical.includes("7/11"));
});

test("fresh viewers retain eleven samples, full size matrices and identity filters", async () => {
  for (const [file, algorithms, lengths] of [
    ["visualizer.html", 59, 72],
    ["constants.html", 13, 323],
    ["views.html", 13, 323],
  ]) {
    const data = await localData(
      new URL(`hash_remeasure_20261231/${file}`, measurementRoot),
    );
    assert.equal(Object.keys(data.profiles).length, 6);
    assert.deepEqual(data.sample_choices, ["3", "5", "7", "9", "all"]);
    assert.equal(data.algorithms.length, algorithms);
    for (const [profileName, profile] of Object.entries(data.profiles)) {
      assert.equal(profile.aggregation.repetitions, 11);
      assert.equal(profile.aggregation.kept, 7);
      for (const workloads of Object.values(profile.algorithms)) {
        assert.equal(workloads.exact.length, lengths);
        assert.equal(workloads.short.length, 9);
        assert.equal(workloads.web.length, 9);
      }
      assert.deepEqual(
        profile.algorithms,
        (await canonicalProfile(`hash_remeasure_20261231/${file}`, profileName))
          .algorithms,
      );
    }
    const view = buildView(data, { mode: "relative", scale: "linear" });
    assert(renderSvg(view).includes(">100%</text>"));
    if (file === "visualizer.html") {
      assert.equal(data.algorithm_metadata.xxh3_128.bits, 128);
      assert.equal(
        data.algorithm_metadata.siphash24.quality_label,
        "PASS 186/186",
      );
      assert.equal(data.algorithm_metadata.siphash24.license, "CC0-1.0");
      assert.equal(data.algorithm_metadata.siphash24.streaming, true);
      assert.equal(data.algorithm_metadata.rapid_inline.notice_required, true);
      const passing = availableNames(
        data,
        normalizeState(data, { quality: "pass" }),
      );
      assert(!passing.includes("tembo_5_4_X"));
      assert(passing.includes("fambo_next6"));
    }
  }
});

test("every target, lane and bulk-loop page retains every measured point and every selectable mean", async () => {
  for (const [packageName, pages, expectedProfiles] of [
    [
      "hash_targets_20261231",
      ["visualizer.html", "advanced.html", "v3.html", "v4.html"],
      20,
    ],
    [
      "lane_hybrids_20261231",
      [
        "visualizer.html",
        "advanced.html",
        "v3.html",
        "v4.html",
        "screens-visualizer.html",
        "screens-advanced.html",
        "screens-v4.html",
      ],
      32,
    ],
    ["fambo_bulk_loop_20261231", ["visualizer.html"], 14],
  ]) {
    const directory = new URL(
      `../../mbo/hash/measurements/${packageName}/`,
      import.meta.url,
    );
    const seen = new Set();
    for (const file of pages) {
      const html = readFileSync(new URL(file, directory), "utf8");
      assert(Buffer.byteLength(html) < 500 * 1024);
      const data = await localData(new URL(file, directory));
      assert.deepEqual(data.sample_choices, ["3", "5", "7", "9", "all"]);
      for (const [name, profile] of Object.entries(data.profiles)) {
        if (profile.deferred) continue;
        assert(!seen.has(name));
        seen.add(name);
        assert(profile.architecture);
        assert(["O2", "O3"].includes(profile.optimization));
        assert.deepEqual(
          profile.algorithms,
          (await canonicalProfile(`${packageName}/${file}`, name)).algorithms,
        );
        if (
          packageName === "lane_hybrids_20261231" &&
          name.startsWith("screen-")
        ) {
          const passing = availableNames(
            data,
            normalizeState(data, { profile: name, quality: "pass" }),
          );
          assert(!passing.some((algorithm) => algorithm.includes("_arx_")));
          assert(passing.includes("f6_load_last1"));
        }
      }
      assert(!data.profiles[data.default_profile].deferred);
    }
    assert.equal(seen.size, expectedProfiles);
  }
});

test("fresh viewer switches optimization and average, preserves bookmarks and exports the selected mean", async () => {
  const options = { headless: true };
  if (process.env.CHROME_PATH) options.executablePath = process.env.CHROME_PATH;
  const browser = await chromium.launch(options);
  try {
    const page = await browser.newPage({ acceptDownloads: true });
    const errors = [];
    page.on("pageerror", (error) => errors.push(error.message));
    await page.goto(
      new URL(
        "../../mbo/hash/measurements/hash_remeasure_20261231/visualizer.html",
        import.meta.url,
      ).href,
    );
    await page.waitForSelector("#chart svg");
    assert(await page.locator("#optimization").isVisible());
    assert(await page.locator("#best").isVisible());
    assert.deepEqual(
      await page
        .locator("#best option")
        .evaluateAll((nodes) => nodes.map((node) => node.value)),
      ["3", "5", "7", "9", "all"],
    );
    await page.locator("#best").selectOption("all");
    await page.locator("#optimization").selectOption("O3");
    await settle(page);
    const hash = await page.evaluate(() => location.hash);
    assert(hash.includes("optimization=O3"));
    assert(hash.includes("best=all"));
    assert(hash.includes("profile=registry-macos-o3"));
    assert.match(
      await page.locator("#measurement-protocol").textContent(),
      /mean of all 11/,
    );
    const ranking = await page.locator("#ranking").textContent();
    await page.reload();
    await page.waitForSelector("#chart svg");
    assert.equal(await page.locator("#optimization").inputValue(), "O3");
    assert.equal(await page.locator("#best").inputValue(), "all");
    assert.equal(await page.locator("#ranking").textContent(), ranking);
    const downloadPromise = page.waitForEvent("download");
    await page.locator("#export-csv").click();
    const download = await downloadPromise;
    assert(download.suggestedFilename().includes("-all-"));
    const csv = readFileSync(await download.path(), "utf8");
    assert(csv.includes("optimization,averaged_samples,total_samples"));
    assert(csv.includes("O3,11,11"));
    await page.locator("#profile").selectOption("registry-linux-clang");
    await settle(page);
    assert.equal(await page.locator("#optimization").inputValue(), "O3");
    assert(
      (await page.evaluate(() => location.hash)).includes(
        "profile=registry-linux-clang-o3",
      ),
    );
    await page.locator("#best").selectOption("3");
    assert.match(
      await page.locator("#measurement-protocol").textContent(),
      /mean fastest 3/,
    );
    assert.deepEqual(errors, []);
  } finally {
    await browser.close();
  }
});

test("CPU targets navigate offline pages while retaining optimization, means, selections and exports", async () => {
  const data = sampleFixture();
  data.groups = [
    { id: "all", label: "Algorithms", algorithms: data.algorithms },
  ];
  data.profile_groups = [{ label: "Machine", profiles: ["test"] }];
  data.default_profile = "test";
  for (const profile of Object.values(data.profiles))
    profile.architecture = "apple-m1";
  for (const [id, profile] of Object.entries(structuredClone(data.profiles)))
    data.profiles[id + "-m5"] = { ...profile, architecture: "apple-m5" };
  const root = mkdtempSync(join(tmpdir(), "mbo-target-pages-"));
  const source = (name) =>
    readFileSync(
      new URL(
        "../../mbo/hash/measurements/visualizer/" + name,
        import.meta.url,
      ),
      "utf8",
    );
  const template = source("template.html")
    .replace("/*__STYLE__*/", source("style.css"))
    .replace("/*__SCRIPT__*/", source("viewer.mjs"));
  for (const page of ["visualizer.html", "advanced.html"]) {
    const shard = structuredClone(data);
    shard.profile_routes = {};
    for (const [id, profile] of Object.entries(shard.profiles)) {
      const route =
        profile.architecture === "apple-m1"
          ? "visualizer.html"
          : "advanced.html";
      shard.profile_routes[id] = route;
      if (route !== page) {
        profile.deferred = true;
        profile.algorithms = Object.fromEntries(
          data.algorithms.map((name) => [name, true]),
        );
      }
    }
    writeFileSync(
      join(root, page),
      template.replace('"__DATA__"', JSON.stringify(shard)),
    );
  }
  const options = { headless: true };
  if (process.env.CHROME_PATH) options.executablePath = process.env.CHROME_PATH;
  const browser = await chromium.launch(options);
  try {
    const page = await browser.newPage({ acceptDownloads: true });
    const errors = [],
      external = [];
    page.on("pageerror", (error) => errors.push(error.message));
    page.on("request", (request) => {
      if (!request.url().startsWith("file:")) external.push(request.url());
    });
    await page.goto(new URL("file://" + join(root, "visualizer.html")).href);
    await page.waitForSelector("#chart svg");
    assert(await page.locator("#architecture").isVisible());
    await page.locator("#optimization").selectOption("O3");
    await settle(page);
    await page.locator("#best").selectOption("9");
    await page.locator("#mode").selectOption("relative");
    await page.locator("#highlight").selectOption("tembo_3_4");
    await page.locator("#architecture").selectOption("apple-m5");
    await settle(page);
    await page.waitForURL(/advanced\.html#/);
    await page.waitForSelector("#chart svg");
    assert.equal(await page.locator("#architecture").inputValue(), "apple-m5");
    assert.equal(await page.locator("#optimization").inputValue(), "O3");
    assert.equal(await page.locator("#best").inputValue(), "9");
    assert.equal(await page.locator("#highlight").inputValue(), "tembo_3_4");
    assert.equal(
      await page.locator('input[name="algorithm"]:checked').count(),
      2,
    );
    const hash = new URL(page.url()).hash;
    assert(hash.includes("profile=test-o3-m5"));
    assert(hash.includes("architecture=apple-m5"));
    await page.reload();
    await page.waitForSelector("#chart svg");
    assert.equal(new URL(page.url()).hash, hash);
    const downloadPromise = page.waitForEvent("download");
    await page.locator("#export-csv").click();
    const download = await downloadPromise;
    const csv = readFileSync(await download.path(), "utf8");
    assert(csv.includes("total_samples,architecture"));
    assert(csv.includes("O3,9,11,apple-m5"));
    await page.locator("#architecture").selectOption("apple-m1");
    await settle(page);
    await page.waitForURL(/visualizer\.html#/);
    await page.waitForSelector("#chart svg");
    assert.equal(await page.locator("#optimization").inputValue(), "O3");
    assert.equal(await page.locator("#best").inputValue(), "9");
    assert.deepEqual(errors, []);
    assert.deepEqual(external, []);
  } finally {
    await browser.close();
    rmSync(root, { recursive: true, force: true });
  }
});

test("the complete viewer changes every ISA target and both Apple targets without losing the comparison", async () => {
  const options = { headless: true };
  if (process.env.CHROME_PATH) options.executablePath = process.env.CHROME_PATH;
  const browser = await chromium.launch(options);
  try {
    const page = await browser.newPage({ acceptDownloads: true });
    const errors = [];
    page.on("pageerror", (error) => errors.push(error.message));
    const url = new URL(
      "../../mbo/hash/measurements/hash_targets_20261231/visualizer.html",
      import.meta.url,
    );
    url.hash = new URLSearchParams({
      profile: "linux-clang-all",
      selected: "fambo_next6,tembo5_inline,rapid_inline",
      quality: "pass",
      mode: "relative",
      baseline: "rapid_inline",
    });
    await page.goto(url.href);
    await page.waitForSelector("#chart svg");
    assert.equal(
      await page.locator("#profile").inputValue(),
      "registry-linux-clang-x86-64-v1-o2",
    );
    assert.deepEqual(
      await page
        .locator("#architecture option")
        .evaluateAll((nodes) => nodes.map((node) => node.value)),
      ["x86-64-v1", "x86-64-v2", "x86-64-v3", "x86-64-v4"],
    );
    await page.locator("#optimization").selectOption("O3");
    await settle(page);
    await page.locator("#best").selectOption("all");
    for (const target of ["x86-64-v2", "x86-64-v3", "x86-64-v4", "x86-64-v1"]) {
      await page.locator("#architecture").selectOption(target);
      await settle(page);
      const filename = {
        "x86-64-v1": "visualizer.html",
        "x86-64-v2": "advanced.html",
        "x86-64-v3": "v3.html",
        "x86-64-v4": "v4.html",
      }[target];
      await page.waitForURL(
        (url) =>
          url.pathname.endsWith(filename) &&
          url.hash.includes(`architecture=${target}`),
      );
      await page.waitForSelector("#chart svg");
      assert.equal(await page.locator("#optimization").inputValue(), "O3");
      assert.equal(await page.locator("#best").inputValue(), "all");
      assert.equal(await page.locator("#quality").inputValue(), "pass");
      assert.equal(
        await page.locator("#baseline").inputValue(),
        "rapid_inline",
      );
      assert.equal(
        await page.locator('input[name="algorithm"]:checked').count(),
        3,
      );
      assert(new URL(page.url()).hash.includes(`architecture=${target}`));
    }
    await page.locator("#profile").selectOption("registry-macos-apple-m1-o2");
    await settle(page);
    await page.waitForFunction(
      () =>
        document.querySelector("#architecture").value === "apple-m1" &&
        document.querySelector("#chart svg"),
    );
    assert.deepEqual(
      await page
        .locator("#architecture option")
        .evaluateAll((nodes) => nodes.map((node) => node.value)),
      ["apple-m1", "apple-m5"],
    );
    await page.locator("#architecture").selectOption("apple-m5");
    await settle(page);
    await page.waitForURL(/advanced\.html#/);
    await page.waitForSelector("#chart svg");
    assert.equal(await page.locator("#optimization").inputValue(), "O3");
    assert.equal(await page.locator("#best").inputValue(), "all");
    const bookmark = page.url();
    await page.reload();
    await page.waitForSelector("#chart svg");
    assert.equal(page.url(), bookmark);
    const downloadPromise = page.waitForEvent("download");
    await page.locator("#export-csv").click();
    const download = await downloadPromise;
    const csv = readFileSync(await download.path(), "utf8");
    assert(csv.includes("total_samples,architecture"));
    assert(csv.includes("O3,11,11,apple-m5"));
    await page.setViewportSize({ width: 390, height: 844 });
    assert(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth + 1,
      ),
    );
    assert.deepEqual(errors, []);
  } finally {
    await browser.close();
  }
});

test("bulk-loop measurement sets are separate from machine, target and optimization and export the captured values offline", async () => {
  const options = { headless: true };
  if (process.env.CHROME_PATH) options.executablePath = process.env.CHROME_PATH;
  const browser = await chromium.launch(options);
  try {
    const page = await browser.newPage({ acceptDownloads: true });
    const errors = [],
      external = [];
    page.on("pageerror", (error) => errors.push(error.message));
    page.on("request", (request) => {
      if (/^https?:/.test(request.url())) external.push(request.url());
    });
    const url = new URL(
      "../../mbo/hash/measurements/fambo_bulk_loop_20261231/visualizer.html",
      import.meta.url,
    );
    url.hash = new URLSearchParams({
      selected: "fambo_next6,f6_split_e6,rapid_inline",
      quality: "pass",
      minimum: "512",
      maximum: "4096",
      workload: "exact",
      mode: "relative",
      baseline: "rapid_inline",
    });
    await page.goto(url.href);
    await page.waitForSelector("#chart svg");
    assert.equal(await page.locator("#profile option").count(), 1);
    assert.equal(
      await page.locator("#profile option").textContent(),
      "M5 Pro / Clang 23.1.5",
    );
    assert.equal(
      await page.locator("#measurement_set").inputValue(),
      "confirmation",
    );
    assert.equal(await page.locator("#measurement_set option").count(), 5);
    assert.equal(await page.locator("#architecture").inputValue(), "apple-m5");
    assert.equal(await page.locator("#architecture option").count(), 2);
    await page.locator("#architecture").selectOption("apple-m1");
    await settle(page);
    assert(
      new URL(page.url()).hash.includes(
        "profile=confirmation-macos-apple-m1-o2",
      ),
    );
    await page.locator("#measurement_set").selectOption("split");
    await settle(page);
    assert.equal(await page.locator("#architecture").inputValue(), "apple-m5");
    assert.equal(await page.locator("#architecture option").count(), 1);
    assert(
      new URL(page.url()).hash.includes("profile=split-macos-apple-m5-o2"),
    );
    await page.locator("#optimization").selectOption("O3");
    await settle(page);
    await page.locator("#best").selectOption("all");
    for (const measurement of [
      "split",
      "prepared",
      "screen",
      "confirmation",
      "reverse",
    ]) {
      await page.locator("#measurement_set").selectOption(measurement);
      await settle(page);
      await page.waitForSelector("#chart svg");
      assert.equal(
        await page.locator("#profile option").textContent(),
        "M5 Pro / Clang 23.1.5",
      );
      assert.equal(
        await page.locator("#architecture").inputValue(),
        "apple-m5",
      );
      assert.equal(await page.locator("#optimization").inputValue(), "O3");
      assert.equal(await page.locator("#best").inputValue(), "all");
      assert.equal(await page.locator("#quality").inputValue(), "pass");
      assert.equal(await page.locator("#minimum").inputValue(), "512");
      assert(
        new URL(page.url()).hash.includes(
          `profile=${measurement}-macos-apple-m5-o3`,
        ),
      );
      assert(await page.locator("#measurement-note").isVisible());
    }
    const bookmark = page.url();
    await page.reload();
    await page.waitForSelector("#chart svg");
    assert.equal(page.url(), bookmark);
    const downloadPromise = page.waitForEvent("download");
    await page.locator("#export-csv").click();
    const download = await downloadPromise;
    const csv = readFileSync(await download.path(), "utf8");
    assert(csv.includes("total_samples,architecture,measurement_set"));
    assert(csv.includes("O3,11,11,apple-m5,reverse"));
    assert(csv.includes("f6_split_e6"));
    const source = await canonicalProfile(
      "fambo_bulk_loop_20261231/visualizer.html",
      "reverse-macos-apple-m5-o3",
    );
    for (const best of ["3", "5", "7", "9", "all"]) {
      await page.locator("#best").selectOption(best);
      const pending = page.waitForEvent("download");
      await page.locator("#export-csv").click();
      const exported = readFileSync(await (await pending).path(), "utf8")
        .trim()
        .split("\n")
        .map((line) => line.split(","));
      const cpu =
        best === "all"
          ? "mean_cpu_ns"
          : best === "7"
            ? "cpu_ns"
            : `cpu_best${best}_ns`;
      for (const algorithm of ["fambo_next6", "f6_split_e6", "rapid_inline"]) {
        const expected = source.algorithms[algorithm].exact.find(
          (point) => point.bytes === 4096,
        );
        const actual = exported.find(
          (row) => row[0] === algorithm && row[3] === "4096",
        );
        assert(Math.abs(Number(actual[4]) - expected[cpu]) < 1e-8);
      }
    }
    await page.setViewportSize({ width: 390, height: 844 });
    assert(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth + 1,
      ),
    );
    const full = new URL(
      await page.locator("#all-algorithms").getAttribute("href"),
    );
    assert.equal(full.protocol, "file:");
    assert(full.pathname.endsWith("/hash_all_20261231/visualizer.html"));
    assert.equal(
      new URLSearchParams(full.hash.slice(1)).get("profile"),
      "dense-macos-apple-m5-o3",
    );
    await page.locator("#all-algorithms").click();
    await page.waitForURL(/hash_all_20261231\/visualizer\.html#/);
    await page.waitForSelector("#chart svg");
    assert.equal(await page.locator("#profile option").count(), 3);
    assert.equal(await page.locator("#architecture").inputValue(), "apple-m5");
    assert.equal(await page.locator("#optimization").inputValue(), "O3");
    assert.equal(await page.locator("#best").inputValue(), "all");
    assert.equal(
      await page.locator("#measurement-set-control").isVisible(),
      true,
    );
    assert.equal(
      await page.locator("#measurement_set").inputValue(),
      "dense--dense",
    );
    assert.deepEqual(errors, []);
    assert.deepEqual(external, []);
  } finally {
    await browser.close();
  }
});

test("complete catalog loads all dense coordinates offline and keeps machine, target, study and means independent", async () => {
  const url = new URL(
    "../../mbo/hash/measurements/hash_all_20261231/visualizer.html",
    import.meta.url,
  );
  const html = readFileSync(url, "utf8");
  const payload = html.match(
    /<script[^>]+id="measurement-data"[^>]*>([\s\S]*?)<\/script>/,
  )[1];
  const data = await decodePayload(payload, "gzip-base64");
  const options = { headless: true };
  if (process.env.CHROME_PATH) options.executablePath = process.env.CHROME_PATH;
  const browser = await chromium.launch(options);
  try {
    const page = await browser.newPage({ acceptDownloads: true });
    const errors = [],
      external = [];
    page.on("pageerror", (error) => errors.push(error.message));
    page.on("request", (request) => {
      if (/^https?:/.test(request.url())) external.push(request.url());
    });
    url.hash = new URLSearchParams({
      profile: "dense--dense-macos-apple-m5-o2",
      bits: "all",
      selected: "fambo_next6,fambo_next7,rapid_inline,xxh3_128",
      minimum: "1",
      maximum: "1048576",
      workload: "exact",
      mode: "absolute",
    });
    await page.goto(url.href);
    await page.waitForSelector("#chart svg");
    assert.equal(await page.locator("#profile option").count(), 3);
    assert.equal(await page.locator("#architecture option").count(), 2);
    assert.equal(
      await page.locator("#chart [data-series] polyline").count(),
      4,
    );
    assert.equal(
      (
        await page
          .locator(
            '#chart [data-series] polyline[data-algorithm="fambo_next6"]',
          )
          .getAttribute("points")
      ).split(" ").length,
      459,
    );
    await page.selectOption("#baseline", "rapid_inline");
    await page.selectOption("#highlight", "fambo_next6");
    await page.selectOption("#bands", "focus");
    assert.deepEqual(
      (
        await page
          .locator("#chart [data-band]")
          .evaluateAll((nodes) => nodes.map((node) => node.dataset.band))
      ).sort(),
      ["fambo_next6", "rapid_inline"],
    );
    const measuredCurve = await page
      .locator('#chart [data-series] polyline[data-algorithm="fambo_next6"]')
      .getAttribute("points");
    await page.selectOption("#smoothing", "5");
    assert.notEqual(
      await page
        .locator('#chart [data-series] polyline[data-algorithm="fambo_next6"]')
        .getAttribute("points"),
      measuredCurve,
    );
    assert.match(
      await page.locator("#chart-options-note").textContent(),
      /Observed min–max/,
    );
    assert.match(new URL(page.url()).hash, /smoothing=5/);
    await page.reload();
    await page.waitForSelector("#chart svg");
    assert.equal(await page.locator("#smoothing").inputValue(), "5");
    assert.equal(await page.locator("#chart [data-band]").count(), 2);
    await page.selectOption("#smoothing", "off");
    await page.selectOption("#bands", "off");
    await page.locator("#bits").selectOption("128");
    assert.equal(
      await page.locator("#chart [data-series] polyline").count(),
      1,
    );
    await page.locator("#bits").selectOption("all");
    await page.locator("#optimization").selectOption("O3");
    await settle(page);
    await page.waitForSelector("#chart svg");
    const profile = "dense--dense-macos-apple-m5-o3";
    assert(
      new URLSearchParams(new URL(page.url()).hash.slice(1)).get("profile") ===
        profile,
    );
    await loadProfileMeasurements(data, profile, url.href, async (file) => {
      const text = readFileSync(new URL(file, url), "utf8");
      const match = text.match(/MBO_HASH_CHUNKS\["([a-f0-9]+)"\] = "(.*?)";/);
      (globalThis.MBO_HASH_CHUNKS ||= {})[match[1]] = match[2];
    });
    for (const best of ["3", "5", "7", "9", "all"]) {
      await page.locator("#best").selectOption(best);
      const pending = page.waitForEvent("download");
      await page.locator("#export-csv").click();
      const actual = readFileSync(await (await pending).path(), "utf8");
      const state = decodeState(data, new URL(page.url()).hash);
      assert.equal(actual, csvText(buildView(data, state)));
      assert.equal(actual.trim().split("\n").length, 4 * 459 + 1);
    }
    const bookmark = page.url();
    await page.reload();
    await page.waitForSelector("#chart svg");
    assert.equal(page.url(), bookmark);
    await page.locator("#measurement_set").selectOption("dense--confirmation");
    await settle(page);
    await page.waitForSelector("#chart svg");
    assert.equal(await page.locator("#profile option").count(), 3);
    assert.equal(await page.locator("#architecture").inputValue(), "apple-m5");
    assert.equal(await page.locator("#architecture option").count(), 1);
    assert.equal(await page.locator("#optimization").inputValue(), "O3");
    assert.equal(await page.locator("#best").inputValue(), "all");
    assert.equal(
      await page.locator("#chart [data-series] polyline").count(),
      3,
    );
    await page.setViewportSize({ width: 390, height: 844 });
    assert(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth + 1,
      ),
    );
    assert.deepEqual(errors, []);
    assert.deepEqual(external, []);
  } finally {
    await browser.close();
  }
});

test("both side panels scroll independently with visible sticky headers and restore their positions", async () => {
  const data = rankedFixture();
  const source = (name) =>
    readFileSync(
      new URL(name, new URL("visualizer/", measurementRoot)),
      "utf8",
    );
  const html = source("template.html")
    .replace("/*__STYLE__*/", source("style.css"))
    .replace("/*__SCRIPT__*/", source("viewer.mjs"))
    .replace('"__DATA__"', JSON.stringify(data));
  const server = createServer((_request, response) => {
    response.setHeader("Content-Type", "text/html");
    response.end(html);
  });
  await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
  const browser = await chromium.launch({ headless: true });
  try {
    const page = await browser.newPage({
      viewport: { width: 1920, height: 800 },
    });
    const errors = [];
    page.on("pageerror", (error) => errors.push(error.message));
    await page.goto(
      `http://127.0.0.1:${server.address().port}/#selected=${data.algorithms.join(",")}`,
    );
    await page.waitForFunction(
      () => !document.querySelector("#export-comparison").disabled,
    );
    await page.evaluate(() =>
      window.scrollTo(
        0,
        document.querySelector(".workspace").getBoundingClientRect().top +
          scrollY,
      ),
    );
    for (const side of ["controls", "comparison"]) {
      const dimensions = await page
        .locator(`#${side}-panel`)
        .evaluate((node) => ({
          scroll: node.scrollHeight,
          height: node.clientHeight,
          bottom: node.getBoundingClientRect().bottom,
        }));
      assert.equal(
        await page.locator(`#${side}-panel`).evaluate((node) => node.tagName),
        "ASIDE",
      );
      assert.equal(
        await page
          .locator(`#${side}-panel > .panel-header`)
          .evaluate((node) => getComputedStyle(node).backgroundColor),
        "rgb(246, 248, 252)",
      );
      assert.equal(
        await page
          .locator(`#${side}-content`)
          .evaluate((node) =>
            node.contains(node.parentElement.querySelector(".panel-header")),
          ),
        false,
      );
      assert.ok(dimensions.scroll > dimensions.height + 400);
      assert.ok(dimensions.bottom <= 785);
    }
    const scrollY = await page.evaluate(() => window.scrollY);
    const right = await page.locator("#comparison-panel").boundingBox();
    await page.mouse.move(
      right.x + right.width / 2,
      right.y + right.height / 2,
    );
    await page.mouse.wheel(0, 250);
    await page.waitForFunction(
      () => document.querySelector("#comparison-panel").scrollTop >= 100,
    );
    assert.equal(
      await page.locator("#controls-panel").evaluate((node) => node.scrollTop),
      0,
    );
    assert.equal(await page.evaluate(() => window.scrollY), scrollY);
    for (const side of ["controls", "comparison"]) {
      await page.locator(`#${side}-panel`).evaluate((node) => {
        node.scrollTop = 200;
      });
      await page.evaluate(() => new Promise(requestAnimationFrame));
      const header = await page
        .locator(`#${side}-panel > .panel-header`)
        .boundingBox();
      await page.locator(`#${side}-panel`).evaluate((node) => {
        node.scrollTop = 400;
      });
      await page.evaluate(() => new Promise(requestAnimationFrame));
      const scrolled = await page
        .locator(`#${side}-panel > .panel-header`)
        .boundingBox();
      const toolbar = await page.locator(".view-toolbar").boundingBox();
      assert.ok(Math.abs(header.y - scrolled.y) < 1);
      assert.ok(scrolled.y >= toolbar.y + toolbar.height);
      assert.equal(
        await page
          .locator(`#${side}-panel > .panel-header`)
          .evaluate((node) => {
            const box = node.getBoundingClientRect();
            return [box.x + 5, box.right - 5].every((x) =>
              node.contains(
                document.elementFromPoint(x, box.y + box.height / 2),
              ),
            );
          }),
        true,
      );
      const button = page.locator(
        `#toggle-${side === "controls" ? "left" : "right"}-panel`,
      );
      assert.equal(
        await button.evaluate((node) => {
          const box = node.getBoundingClientRect();
          return node.contains(
            document.elementFromPoint(
              box.x + box.width / 2,
              box.y + box.height / 2,
            ),
          );
        }),
        true,
      );
    }
    await page.waitForFunction(() => {
      const key = Object.keys(localStorage).find((key) =>
        key.startsWith("mbo_hash_viewer_"),
      );
      const saved = key && JSON.parse(atob(localStorage.getItem(key)));
      return saved?.ui.scroll.elements
        .slice(-2)
        .every((position) => position[1] === 400);
    });
    await page.reload();
    await page.waitForFunction(() =>
      ["controls-panel", "comparison-panel"].every(
        (id) => document.getElementById(id).scrollTop === 400,
      ),
    );
    await page.locator("#toggle-right-panel").click();
    assert.equal(await page.locator("#comparison-content").isVisible(), false);
    await page.locator("#toggle-right-panel").click();
    assert.equal(await page.locator("#comparison-content").isVisible(), true);
    await page.setViewportSize({ width: 390, height: 844 });
    for (const side of ["controls", "comparison"])
      assert.deepEqual(
        await page.locator(`#${side}-panel`).evaluate((node) => ({
          position: getComputedStyle(node).position,
          maximum: getComputedStyle(node).maxHeight,
        })),
        { position: "static", maximum: "none" },
      );
    assert.ok(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth + 1,
      ),
    );
    assert.deepEqual(errors, []);
  } finally {
    await browser.close();
    await new Promise((resolve) => server.close(resolve));
  }
});

test("side panels collapse independently, maximize the chart and retain selections and bookmarks", async () => {
  const profile = "dense--dense-macos-apple-m5-o2";
  const url = new URL(
    "../../mbo/hash/measurements/hash_all_20261231/visualizer.html",
    import.meta.url,
  );
  url.hash = new URLSearchParams({
    profile,
    configs: profile,
    selected: "fambo_next6,rapid_inline",
    maximum: "4096",
  });
  const browser = await chromium.launch({ headless: true });
  try {
    const page = await browser.newPage({
      viewport: { width: 1920, height: 1080 },
    });
    const errors = [];
    page.on("pageerror", (error) => errors.push(error.message));
    await page.goto(url.href);
    await page.waitForFunction(
      () => !document.querySelector("#export-comparison").disabled,
    );
    const chart = page.locator("#chart");
    const initial = await chart.boundingBox();
    const curve = await chart
      .locator('polyline[data-algorithm="fambo_next6"]')
      .getAttribute("points");
    const table = await page.locator("#comparison-table").textContent();
    await page
      .getByRole("button", { name: "Collapse controls panel", exact: true })
      .click();
    assert.equal(await page.locator("#controls-content").isVisible(), false);
    assert.equal(
      await page.locator("#toggle-left-panel").getAttribute("aria-expanded"),
      "false",
    );
    assert((await page.locator("#controls-panel").boundingBox()).width <= 45);
    const leftClosed = await chart.boundingBox();
    assert(leftClosed.width > initial.width + 200);
    await page
      .getByRole("button", { name: "Collapse comparison panel", exact: true })
      .click();
    assert.equal(await page.locator("#comparison-content").isVisible(), false);
    assert((await page.locator("#comparison-panel").boundingBox()).width <= 45);
    const bothClosed = await chart.boundingBox();
    assert(bothClosed.width > leftClosed.width + 200);
    const rightRail = await page.locator("#comparison-panel").boundingBox();
    assert(rightRail.x > bothClosed.x + bothClosed.width);
    const bookmark = page.url();
    await page.reload();
    await page.waitForSelector("#chart svg");
    assert.equal(page.url(), bookmark);
    assert.equal(await page.locator("#controls-content").isVisible(), false);
    assert.equal(await page.locator("#comparison-content").isVisible(), false);
    // Keyboard activation restores the panel without changing the chart data.
    await page
      .getByRole("button", { name: "Expand comparison panel", exact: true })
      .focus();
    await page.keyboard.press("Enter");
    await page
      .getByRole("button", { name: "Expand controls panel", exact: true })
      .focus();
    await page.keyboard.press("Space");
    assert.equal(
      await page.locator("#toggle-left-panel").getAttribute("aria-expanded"),
      "true",
    );
    assert.equal(
      await page.locator("#toggle-right-panel").getAttribute("aria-expanded"),
      "true",
    );
    assert(Math.abs((await chart.boundingBox()).width - initial.width) < 1);
    assert.equal(
      await chart
        .locator('polyline[data-algorithm="fambo_next6"]')
        .getAttribute("points"),
      curve,
    );
    await page.waitForFunction(
      () => !document.querySelector("#export-comparison").disabled,
    );
    assert.equal(await page.locator("#comparison-table").textContent(), table);
    await page.locator("#analysis").selectOption("matrix");
    assert.equal(await page.locator(".results").isVisible(), false);
    await page
      .getByRole("button", { name: "Collapse comparison panel", exact: true })
      .click();
    assert.equal(await page.locator(".results").isVisible(), true);
    assert.equal(
      new URLSearchParams(new URL(page.url()).hash.slice(1)).get("show_chart"),
      "yes",
    );
    assert.equal(await page.locator("#show-chart").isChecked(), true);
    await page
      .getByRole("button", { name: "Expand comparison panel", exact: true })
      .click();
    assert.equal(await page.locator(".results").isVisible(), false);
    assert.equal(await page.locator("#show-chart").isChecked(), false);
    await page.setViewportSize({ width: 390, height: 844 });
    await page
      .getByRole("button", { name: "Collapse controls panel", exact: true })
      .click();
    await page
      .getByRole("button", { name: "Collapse comparison panel", exact: true })
      .click();
    assert.equal(await page.locator(".results").isVisible(), true);
    assert(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth + 1,
      ),
    );
    await page
      .getByRole("button", { name: "Expand controls panel", exact: true })
      .click();
    await page
      .getByRole("button", { name: "Expand comparison panel", exact: true })
      .click();
    assert.equal(await page.locator("#analysis").inputValue(), "matrix");
    assert.equal(
      await page.locator('input[name="configuration"]:checked').count(),
      1,
    );
    assert.deepEqual(errors, []);
  } finally {
    await browser.close();
  }
});

test("configuration comparison reproduces measured win counts, filters, subsets, CSV and bookmarks offline", async () => {
  const url = new URL(
    "../../mbo/hash/measurements/hash_all_20261231/visualizer.html",
    import.meta.url,
  );
  url.hash = new URLSearchParams({
    profile: "dense--dense-macos-apple-m5-o2",
    analysis: "matrix",
    quality: "pass",
    selected: "fambo_next6,fambo_next7,rapid_inline,tembo_5_4_X",
    baseline: "rapid_inline",
    best: "7",
    minimum: "1",
    maximum: "4096",
    comparison_minimum: "1",
    comparison_maximum: "4096",
  });
  const browser = await chromium.launch({ headless: true });
  try {
    const page = await browser.newPage({
      acceptDownloads: true,
      viewport: { width: 1920, height: 1080 },
    });
    const errors = [],
      network = [];
    page.on("pageerror", (error) => errors.push(error.message));
    page.on("request", (request) => {
      if (/^https?:/.test(request.url())) network.push(request.url());
    });
    await page.goto(url.href);
    await page.waitForFunction(
      () => document.querySelector("#export-comparison").disabled === false,
    );
    assert.equal(await page.locator('input[name="configuration"]').count(), 20);
    assert.equal(
      await page.locator('input[name="configuration"]:checked').count(),
      20,
    );
    assert.equal(await page.locator(".results").isVisible(), false);
    assert.equal(
      await page.locator("#algorithm-details summary").isVisible(),
      true,
    );
    await page.locator("#algorithm-details summary").click();
    assert.equal(await page.locator("#algorithm-details tbody tr").count(), 3);
    assert(
      (await page.locator("#metadata-scope").textContent()).includes(
        "Metadata shown for",
      ),
    );
    assert.equal(await page.locator("#comparison-table tbody tr").count(), 3);
    const row = page.locator(
      '#comparison-table tr[data-algorithm="fambo_next6"]',
    );
    assert(
      (await row.locator("td").nth(1).textContent()).includes("60.7% points"),
    );
    assert(
      (await row.locator("td").nth(1).textContent()).includes("17/20 configs"),
    );
    assert.equal(
      await row
        .locator("td")
        .nth(1)
        .locator("small")
        .first()
        .getAttribute("title"),
      "3239 of 5340 measurement points won",
    );
    assert.equal(
      await row
        .locator("td")
        .nth(2)
        .locator("small")
        .first()
        .getAttribute("title"),
      "155 of 180 measurement points won",
    );
    assert.equal(
      await row
        .locator("td")
        .nth(3)
        .locator("small")
        .first()
        .getAttribute("title"),
      "168 of 180 measurement points won",
    );
    assert(
      (await page.locator("#comparison-status").textContent()).includes(
        "1 selected entries are hidden",
      ),
    );
    await row.locator("[data-breakdown]").click();
    assert.equal(await page.locator("#breakdown-table tbody tr").count(), 20);
    const download = page.waitForEvent("download");
    await page.locator("#export-comparison").click();
    const csv = readFileSync(await (await download).path(), "utf8");
    assert(csv.includes('"3239","5340"'));
    assert.equal(csv.trim().split("\n").length, 1 + 3 * 3 * 21);
    await row.locator("[data-chart-algorithm]").click();
    await page.waitForFunction(
      () => document.querySelectorAll("#chart [data-series]").length === 20,
    );
    const configurations = await page
      .locator("#chart [data-series]")
      .evaluateAll((items) => items.map((item) => item.dataset.series));
    assert.equal(new Set(configurations).size, 20);
    assert.ok(configurations.some((id) => id.includes("apple-m1-o3")));
    assert.ok(configurations.some((id) => id.includes("v4-o2")));
    const chartDownload = page.waitForEvent("download");
    await page.locator("#export-csv").click();
    const chartCsv = readFileSync(await (await chartDownload).path(), "utf8");
    assert.equal(chartCsv.trim().split("\n").length, 1 + 5340);
    for (const id of configurations) assert.ok(chartCsv.includes(id + ","));
    await page.locator("#back-to-algorithms").click();
    assert.equal(await page.locator(".results").isVisible(), false);
    await page.locator("#show-chart").check();
    assert.equal(await page.locator(".results").isVisible(), true);
    assert(
      (await page.locator("#chart-focus").textContent()).includes(
        "Focused chart only:",
      ),
    );
    const chart = page.locator("#chart svg");
    const beforeHover = page.url();
    const seriesOrder = await chart
      .locator("[data-series]")
      .evaluateAll((elements) =>
        elements.map((element) => element.dataset.series),
      );
    const hoveredRow = page.locator(
      '#comparison-table tr[data-algorithm="fambo_next7"]',
    );
    await hoveredRow.hover();
    assert.equal(
      await chart.getAttribute("data-hovered-algorithm"),
      "fambo_next7",
    );
    assert.equal(
      await hoveredRow.evaluate((element) =>
        element.classList.contains("hovered"),
      ),
      true,
    );
    assert.equal(
      await chart
        .locator('[data-highlight="fambo_next7"] text')
        .evaluate((element) => getComputedStyle(element).fontWeight),
      "700",
    );
    assert.equal(
      await chart.locator("[data-series]").last().getAttribute("data-series"),
      "fambo_next7",
    );
    assert.equal(page.url(), beforeHover);
    await page.locator("#comparison-status").hover();
    assert.equal(await chart.getAttribute("data-hovered-algorithm"), "");
    assert.deepEqual(
      await chart
        .locator("[data-series]")
        .evaluateAll((elements) =>
          elements.map((element) => element.dataset.series),
        ),
      seriesOrder,
    );
    await hoveredRow.locator("[data-breakdown]").focus();
    assert.equal(
      await chart.getAttribute("data-hovered-algorithm"),
      "fambo_next7",
    );
    await page.locator("#table-rank").focus();
    assert.equal(await chart.getAttribute("data-hovered-algorithm"), "");
    for (const rank of ["points", "configs", "metric"]) {
      await page.locator("#table-rank").selectOption(rank);
      await page.waitForFunction(
        () => !document.querySelector("#export-comparison").disabled,
      );
      assert.equal(
        new URLSearchParams(new URL(page.url()).hash.slice(1)).get(
          "table_rank",
        ),
        rank,
      );
    }
    await page.locator("#show-chart").uncheck();
    // Keep only the physical M5's four compiler-target/optimization configurations.
    const groups = page.locator('input[name="configuration-group"]');
    for (const group of await groups.all())
      if (!(await group.getAttribute("aria-label")).includes("M5"))
        await group.uncheck();
    await page.waitForFunction(
      () => !document.querySelector("#export-comparison").disabled,
    );
    assert.equal(
      await page.locator('input[name="configuration"]:checked').count(),
      4,
    );
    assert(
      (
        await row
          .locator("td")
          .nth(1)
          .locator("small")
          .first()
          .getAttribute("title")
      ).includes("of 1068 measurement points"),
    );
    const unchecked = await page
      .locator('input[name="configuration"]:checked')
      .first()
      .inputValue();
    await page
      .locator(`input[name="configuration"][value="${unchecked}"]`)
      .uncheck();
    assert(
      await page
        .locator('input[name="configuration-group"][aria-label*="M5"]')
        .evaluate((input) => input.indeterminate),
    );
    await page.locator("#best").selectOption("all");
    await page.locator("#table-sort").selectOption("web");
    await page.locator("#table-rank").selectOption("points");
    await page.waitForFunction(
      () => !document.querySelector("#export-comparison").disabled,
    );
    const bookmark = page.url();
    await page.reload();
    await page.waitForFunction(
      () => !document.querySelector("#export-comparison").disabled,
    );
    assert.equal(page.url(), bookmark);
    assert.equal(
      await page.locator('input[name="configuration"]:checked').count(),
      3,
    );
    assert.equal(await page.locator("#best").inputValue(), "all");
    assert.equal(await page.locator("#table-sort").inputValue(), "web");
    assert.equal(await page.locator("#table-rank").inputValue(), "points");
    await page.locator("#configs-none").click();
    await page.waitForFunction(() =>
      document
        .querySelector("#comparison-status")
        .textContent.includes("Choose at least one configuration"),
    );
    assert.equal(await page.locator("#comparison-table tbody tr").count(), 0);
    assert.equal(
      new URLSearchParams(new URL(page.url()).hash.slice(1)).get("configs"),
      "",
    );
    await page.setViewportSize({ width: 390, height: 844 });
    assert(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth + 1,
      ),
    );
    assert.deepEqual(errors, []);
    assert.deepEqual(network, []);
  } finally {
    await browser.close();
  }
});

test("hover finds rendered segments and isolated points without changing selection", () => {
  const view = buildView(fixture, { mode: "absolute", highlight: "fambo" });
  const geometry = chartGeometry(view);
  const before = structuredClone(view.state);
  const midpoint = {
    x: (geometry.x(16) + geometry.x(64)) / 2,
    y: (geometry.y(4) + geometry.y(8)) / 2,
  };
  assert.equal(hoveredAlgorithm(view, midpoint), "tembo_3_4");
  assert.equal(
    hoveredAlgorithm(view, { x: midpoint.x, y: midpoint.y + 6 }),
    "tembo_3_4",
  );
  assert.equal(
    hoveredAlgorithm(view, { x: geometry.left - 1, y: midpoint.y }),
    null,
  );
  assert.equal(
    hoveredAlgorithm(view, { x: midpoint.x, y: geometry.top - 1 }),
    null,
  );
  assert.deepEqual(view.state, before);
  const point = buildView(fixture, {
    selected: ["tembo_3_4"],
    minimum: 64,
    maximum: 64,
  });
  const single = chartGeometry(point);
  assert.equal(
    hoveredAlgorithm(point, {
      x: single.x(64),
      y: single.y(point.series[0].points[0].value),
    }),
    "tembo_3_4",
  );
  assert.equal(
    hoveredAlgorithm(buildView(fixture, { selected: [] }), midpoint),
    null,
  );
});

test("relative reference bands and asymmetric zoom controls work offline without selecting the reference curve", async () => {
  const data = relativeFixture();
  data.groups = [
    { id: "all", label: "Algorithms", algorithms: data.algorithms },
  ];
  const source = (name) =>
    readFileSync(new URL("visualizer/" + name, measurementRoot), "utf8");
  const html = source("template.html")
    .replace("/*__STYLE__*/", source("style.css"))
    .replace("/*__SCRIPT__*/", source("viewer.mjs"))
    .replace('"__DATA__"', JSON.stringify(data));
  const directory = mkdtempSync(join(tmpdir(), "mbo-relative-zoom-"));
  const file = join(directory, "viewer.html");
  writeFileSync(file, html);
  const browser = await chromium.launch({ headless: true });
  try {
    const page = await browser.newPage({
      acceptDownloads: true,
      viewport: { width: 1920, height: 1100 },
    });
    const errors = [];
    page.on("pageerror", (error) => errors.push(error.message));
    const url = new URL("file://" + file);
    url.hash =
      "selected=tembo_3_4&baseline=fambo&highlight=tembo_3_4&mode=relative&bands=focus&smoothing=3&relative_positive=20&relative_negative=10";
    await page.goto(url.href);
    await page.waitForSelector("#chart svg");
    assert.equal(await page.locator('#chart [data-series="fambo"]').count(), 0);
    assert.equal(
      await page.locator("#chart [data-reference-band]").getAttribute("fill"),
      "#64748b",
    );
    assert.equal(
      await page.locator("#relative-positive-control").isVisible(),
      true,
    );
    assert.equal(
      await page.locator("#relative-negative-control").isVisible(),
      true,
    );
    assert.match(await page.locator("#chart").textContent(), /90%/);
    assert.match(await page.locator("#chart").textContent(), /120%/);
    assert.equal(
      await page.locator("[data-series-layer]").getAttribute("clip-path"),
      "url(#plot-clip)",
    );
    const svg = page.locator("#chart svg");
    const box = await svg.boundingBox();
    const height = Number(await svg.getAttribute("height"));
    await page.mouse.move(
      box.x + box.width * 0.4,
      box.y + (box.height * 260) / height,
    );
    await page.waitForSelector("#tooltip:not([hidden])");
    assert.match(
      await page.locator("#tooltip").textContent(),
      /fambo \(reference\)/,
    );
    assert.match(await page.locator("#tooltip").textContent(), /Range:/);
    await page.mouse.move(1, 1);
    await page.selectOption("#relative_positive", "5");
    await page.selectOption("#relative_negative", "100");
    assert.match(await page.locator("#chart").textContent(), /105%/);
    assert.match(await page.locator("#chart").textContent(), /(?:^|[^0-9])0%/);
    await page.selectOption("#scale", "log");
    assert(!(await page.locator("#chart").textContent()).includes("NaN"));
    await page.selectOption("#mode", "absolute");
    assert.equal(
      await page.locator("#relative-positive-control").isVisible(),
      false,
    );
    assert.equal(
      await page.locator("#relative-negative-control").isVisible(),
      false,
    );
    await page.selectOption("#mode", "relative");
    assert.equal(await page.locator("#relative_positive").inputValue(), "5");
    assert.equal(await page.locator("#relative_negative").inputValue(), "100");
    await page.selectOption("#relative_positive", "20");
    await page.selectOption("#relative_negative", "10");
    const bookmark = page.url();
    await page.reload();
    await page.waitForSelector("#chart svg");
    assert.equal(page.url(), bookmark);
    assert.equal(await page.locator("#relative_positive").inputValue(), "20");
    assert.equal(await page.locator("#relative_negative").inputValue(), "10");
    const download = page.waitForEvent("download");
    await page.locator("#export-csv").click();
    const csv = readFileSync(await (await download).path(), "utf8");
    assert(csv.includes("200,%"));
    assert(!csv.split("\n").some((line) => line.startsWith("fambo,")));
    assert.deepEqual(errors, []);
  } finally {
    await browser.close();
    rmSync(directory, { recursive: true, force: true });
  }
});

test("hover and table focus move range bands with the highlight and restore the saved selection", async () => {
  const data = structuredClone(fixture);
  data.algorithms = ["fambo", "tembo_3_4", "hovered", "unrecorded"];
  data.default_selected = data.algorithms;
  data.groups = [
    { id: "all", label: "Algorithms", algorithms: data.algorithms },
  ];
  data.profiles.test.algorithms = {};
  for (const [name, factor] of [
    ["fambo", 1],
    ["tembo_3_4", 4],
    ["hovered", 2],
    ["unrecorded", 3],
  ]) {
    data.profiles.test.algorithms[name] = {};
    for (const workload of ["exact", "web", "short"])
      data.profiles.test.algorithms[name][workload] = cases(
        2 * factor,
        4 * factor,
      ).map((point) => ({
        ...point,
        ...(name === "unrecorded"
          ? {}
          : {
              cpu_min_ns: point.cpu_ns * 0.75,
              cpu_max_ns: point.cpu_ns * 1.25,
            }),
      }));
  }
  const source = (name) =>
    readFileSync(new URL("visualizer/" + name, measurementRoot), "utf8");
  const html = source("template.html")
    .replace("/*__STYLE__*/", source("style.css"))
    .replace("/*__SCRIPT__*/", source("viewer.mjs"))
    .replace('"__DATA__"', JSON.stringify(data));
  const directory = mkdtempSync(join(tmpdir(), "mbo-hover-bands-"));
  const file = join(directory, "viewer.html");
  writeFileSync(file, html);
  const browser = await chromium.launch({ headless: true });
  try {
    const page = await browser.newPage({
      viewport: { width: 1920, height: 1100 },
    });
    const errors = [];
    page.on("pageerror", (error) => errors.push(error.message));
    const url = new URL("file://" + file);
    url.hash =
      "analysis=matrix&show_chart=yes&selected=fambo,tembo_3_4,hovered,unrecorded&baseline=fambo&highlight=tembo_3_4&mode=absolute&scale=linear&smoothing=3&bands=focus";
    await page.goto(url.href);
    await page.waitForFunction(
      () => !document.querySelector("#export-comparison").disabled,
    );
    const chart = page.locator("#chart svg");
    const names = async () =>
      (
        await chart
          .locator("[data-band]")
          .evaluateAll((nodes) => nodes.map((node) => node.dataset.band))
      ).sort();
    const original = ["fambo", "tembo_3_4"];
    const temporary = ["fambo", "hovered"];
    assert.deepEqual(await names(), original);
    const bookmark = page.url();
    const points = await chart
      .locator('[data-algorithm="hovered"]')
      .getAttribute("points");
    await chart.locator('[data-highlight="hovered"]').hover();
    assert.equal(await chart.getAttribute("data-hovered-algorithm"), "hovered");
    assert.deepEqual(await names(), temporary);
    assert.match(
      await page.locator("#chart-options-note").textContent(),
      /fambo, hovered/,
    );
    assert.equal(
      await chart.locator('[data-algorithm="hovered"]').getAttribute("points"),
      points,
    );
    assert.equal(await page.locator("#highlight").inputValue(), "hovered");
    assert.match(
      await page.locator("#highlight-preview").textContent(),
      /saved highlight: tembo_3_4/,
    );
    assert.equal(page.url(), bookmark);
    await page.mouse.move(1, 1);
    assert.deepEqual(await names(), original);
    const screen = await chart
      .locator('[data-algorithm="hovered"]')
      .evaluate((node) => {
        const point = node
          .getPointAtLength(node.getTotalLength() / 2)
          .matrixTransform(node.getScreenCTM());
        return { x: point.x, y: point.y };
      });
    await page.mouse.move(screen.x, screen.y);
    assert.deepEqual(await names(), temporary);
    assert.match(
      await page
        .locator("#tooltip tr")
        .filter({ hasText: "hovered" })
        .textContent(),
      /Range:/,
    );
    assert(
      !(
        await page
          .locator("#tooltip tr")
          .filter({ hasText: "tembo_3_4" })
          .textContent()
      ).includes("Range:"),
    );
    await page.mouse.move(1, 1);
    const row = page.locator('#comparison-table tr[data-algorithm="hovered"]');
    await row.hover();
    assert.deepEqual(await names(), temporary);
    await page.locator("#comparison-title").hover();
    assert.deepEqual(await names(), original);
    await row.locator("[data-breakdown]").focus();
    assert.deepEqual(await names(), temporary);
    await page.locator("#table-sort").focus();
    assert.deepEqual(await names(), original);
    await chart.locator('[data-highlight="fambo"]').hover();
    assert.deepEqual(await names(), ["fambo"]);
    await chart.locator('[data-highlight="unrecorded"]').hover();
    assert.equal(
      await chart.getAttribute("data-hovered-algorithm"),
      "unrecorded",
    );
    assert.deepEqual(await names(), ["fambo"]);
    await chart.dispatchEvent("pointercancel");
    assert.deepEqual(await names(), original);
    assert.equal(page.url(), bookmark);
    await page.selectOption("#bands", "off");
    await chart.locator('[data-highlight="hovered"]').hover();
    assert.deepEqual(await names(), []);
    await page.mouse.move(1, 1);
    await page.selectOption("#bands", "focus");
    await page.selectOption("#highlight", "none");
    await chart.locator('[data-highlight="hovered"]').hover();
    assert.deepEqual(await names(), temporary);
    await page.mouse.move(1, 1);
    assert.deepEqual(await names(), ["fambo"]);
    assert.equal(await page.locator("#highlight").inputValue(), "none");
    await page.selectOption("#highlight", "tembo_3_4");
    await page.selectOption("#bands", "highlight");
    assert.deepEqual(await names(), ["tembo_3_4"]);
    await page.selectOption("#smoothing", "off");
    assert.equal(await page.locator("#bands").inputValue(), "highlight");
    assert.deepEqual(await names(), ["tembo_3_4"]);
    await page.reload();
    await page.waitForFunction(
      () => !document.querySelector("#export-comparison").disabled,
    );
    assert.equal(await page.locator("#bands").inputValue(), "highlight");
    assert.equal(await page.locator("#smoothing").inputValue(), "off");
    await chart.locator('[data-highlight="hovered"]').hover();
    assert.deepEqual(await names(), ["hovered"]);
    await page.mouse.move(1, 1);
    assert.deepEqual(await names(), ["tembo_3_4"]);
    await page.selectOption("#highlight", "none");
    assert.deepEqual(await names(), []);
    await chart.locator('[data-highlight="hovered"]').hover();
    assert.deepEqual(await names(), ["hovered"]);
    await page.mouse.move(1, 1);
    assert.deepEqual(await names(), []);
    await page.selectOption("#bands", "reference");
    assert.deepEqual(await names(), ["fambo"]);
    await chart.locator('[data-highlight="hovered"]').hover();
    assert.equal(await chart.getAttribute("data-hovered-algorithm"), "hovered");
    assert.deepEqual(await names(), ["fambo"]);
    await page.mouse.move(1, 1);
    assert.deepEqual(await names(), ["fambo"]);
    assert.deepEqual(errors, []);
  } finally {
    await browser.close();
    rmSync(directory, { recursive: true, force: true });
  }
});

test("hover temporarily overrides persistent focus for both curve and legend", async () => {
  const browser = await chromium.launch({ headless: true });
  try {
    const page = await browser.newPage({
      viewport: { width: 1280, height: 1000 },
    });
    const errors = [];
    page.on("pageerror", (error) => errors.push(error.message));
    const url = new URL(
      "../../mbo/hash/measurements/tembo5_optimization_20261231/visualizer.html",
      import.meta.url,
    );
    url.hash =
      "profile=screen-macos&selected=tembo5_inline%2Crapid_inline&highlight=tembo5_inline&minimum=17&maximum=64&metric=cpu&mode=relative&baseline=tembo5_inline";
    await page.goto(url.href);
    await page.locator("#chart svg").waitFor();
    const bookmark = await page.evaluate(() => location.hash);
    const curve = page.locator('[data-series="rapid_inline"] polyline');
    const legend = page.locator('[data-highlight="rapid_inline"]');
    const color = await legend
      .locator("line")
      .evaluate((node) => getComputedStyle(node).stroke);
    const muted = await curve.evaluate((node) => getComputedStyle(node).stroke);
    assert.notEqual(color, muted);
    await legend.hover();
    assert.equal(
      await curve.evaluate((node) => getComputedStyle(node).stroke),
      color,
    );
    assert.equal(
      await curve.evaluate((node) =>
        Number.parseFloat(getComputedStyle(node).strokeWidth),
      ),
      4,
    );
    assert.equal(
      await legend
        .locator("text")
        .evaluate((node) => getComputedStyle(node).fontWeight),
      "700",
    );
    assert.equal(
      await legend
        .locator("text")
        .evaluate((node) => getComputedStyle(node).fill),
      color,
    );
    assert.equal(
      await page
        .locator("[data-series-layer] > g")
        .last()
        .getAttribute("data-series"),
      "rapid_inline",
    );
    assert.equal(await page.locator("#highlight").inputValue(), "rapid_inline");
    assert.match(
      await page.locator("#highlight-preview").textContent(),
      /saved highlight: tembo5_inline/,
    );
    assert.equal(await page.evaluate(() => location.hash), bookmark);
    await page.mouse.move(5, 5);
    assert.equal(
      await curve.evaluate((node) => getComputedStyle(node).stroke),
      muted,
    );
    assert.equal(
      await legend
        .locator("text")
        .evaluate((node) => getComputedStyle(node).fontWeight),
      "400",
    );
    const point = await curve.evaluate((node) => {
      const box = node.closest("#chart").getBoundingClientRect();
      // Hovering the legend can scroll a narrow chart. Pick a visible segment
      // so the pointer reaches the curve rather than an adjacent side panel.
      for (const fraction of [
        0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1, 0.3, 0.2, 0.1, 0,
      ]) {
        const point = node.getPointAtLength(node.getTotalLength() * fraction);
        const screen = point.matrixTransform(node.getScreenCTM());
        if (
          screen.x > box.left &&
          screen.x < box.right &&
          screen.y > box.top &&
          screen.y < box.bottom
        )
          return { x: screen.x, y: screen.y };
      }
      throw new Error("No curve segment is visible in the chart.");
    });
    await page.mouse.move(point.x, point.y);
    assert.equal(
      await page.locator("#chart svg").getAttribute("data-hovered-algorithm"),
      "rapid_inline",
    );
    assert.equal(
      await curve.evaluate((node) => getComputedStyle(node).stroke),
      color,
    );
    assert.equal(await page.evaluate(() => location.hash), bookmark);
    await page.mouse.move(5, 5);
    await page.locator("#highlight").selectOption("none");
    await page.locator('[data-highlight="rapid_inline"]').hover();
    assert.equal(
      await page
        .locator('[data-highlight="rapid_inline"] text')
        .evaluate((node) => getComputedStyle(node).fontWeight),
      "700",
    );
    await page.mouse.move(5, 5);
    assert.equal(await page.locator("#highlight").inputValue(), "none");
    assert.equal(
      await page
        .locator('[data-series="rapid_inline"] polyline')
        .evaluate((node) => getComputedStyle(node).stroke),
      color,
    );
    assert.deepEqual(errors, []);
  } finally {
    await browser.close();
  }
});

const capabilityFixture = {
  ...fixture,
  algorithms: ["mumbo", "jumbo", "rapid_inline", "tembo_5_4_X", "unknown"],
  default_selected: [
    "mumbo",
    "jumbo",
    "rapid_inline",
    "tembo_5_4_X",
    "unknown",
  ],
  algorithm_metadata: {
    mumbo: {
      bits: 64,
      quality: "pass",
      starlark: true,
      streaming: true,
      streaming_bits: 64,
      constexpr: true,
      license: "Apache-2.0",
      notice_required: false,
      seeded: "yes",
    },
    jumbo: {
      bits: 128,
      quality: "pass",
      starlark: false,
      streaming: true,
      streaming_bits: 64,
      constexpr: true,
      license: "Apache-2.0",
      notice_required: false,
      seeded: "yes",
    },
    rapid_inline: {
      bits: 64,
      quality: "pass",
      starlark: false,
      streaming: false,
      constexpr: true,
      license: "MIT",
      notice_required: true,
      seeded: "yes",
    },
    tembo_5_4_X: {
      bits: 64,
      quality: "fail",
      starlark: false,
      streaming: false,
      constexpr: true,
      license: "Apache-2.0",
      notice_required: false,
      seeded: "yes",
    },
  },
  profiles: {
    test: {
      ...fixture.profiles.test,
      algorithms: Object.fromEntries(
        ["mumbo", "jumbo", "rapid_inline", "tembo_5_4_X", "unknown"].map(
          (name) => [
            name,
            { exact: cases(2, 4), short: cases(2, 4), web: cases(2, 4) },
          ],
        ),
      ),
    },
  },
};

test("large-input profiles retain their measured range through bookmarks and exports", () => {
  const large = structuredClone(fixture);
  large.maximum_bytes = 1048576;
  large.profiles.test.maximum_bytes = 1048576;
  for (const workloads of Object.values(large.profiles.test.algorithms)) {
    workloads.exact.push({ bytes: 1048576, cpu_ns: 20000, gib_per_second: 50 });
  }
  const state = normalizeState(large, { minimum: 8192 });
  assert.equal(state.maximum, 1048576);
  assert.deepEqual(decodeState(large, encodeState(state)), state);
  const view = buildView(large, state);
  assert(view.series.every((series) => series.points.length === 1));
  assert(csvText(view).includes("1048576"));
  assert(renderSvg(view).includes("1,048,576"));
  assert.equal(normalizeState(fixture).maximum, 4096);
});

test("focused viewers link the matching complete profile and retain release snapshots", () => {
  const data = {
    complete_profile_map: { test: "linux-clang-all" },
    complete_viewer_path: "../hash_visualizer.html",
  };
  const state = normalizeState(fixture, { workload: "web", mode: "relative" });
  for (const href of [
    "https://mboworks.github.io/mbo/hash/tembo-20261229/",
    "file:///tmp/tembo/visualizer.html",
  ]) {
    const target = new URL(completeViewerHref(data, state, href));
    assert.equal(target.pathname, "/mbo/hash/");
    const bookmark = new URLSearchParams(target.hash.slice(1));
    assert.equal(bookmark.get("profile"), "linux-clang-all");
    assert.equal(bookmark.get("workload"), "web");
    assert.equal(bookmark.get("selected"), state.selected.join(","));
  }
  const retained = new URL(
    completeViewerHref(
      data,
      state,
      "https://mboworks.github.io/mbo/site/tag/v1.2.3/mbo/hash/measurements/tembo_reduction_20261229/visualizer.html",
    ),
  );
  assert.equal(
    retained.pathname,
    "/mbo/site/tag/v1.2.3/mbo/hash/measurements/hash_visualizer.html",
  );
});

test("output width switches preserve selection and reject incompatible references", () => {
  const initial = normalizeState(capabilityFixture);
  assert.deepEqual(
    buildView(capabilityFixture, initial).series.map((line) => line.bits),
    [64, 64, 64, 64],
  );
  const wide = normalizeState(capabilityFixture, {
    ...initial,
    bits: "128",
    baseline: "rapid_inline",
  });
  assert.deepEqual(
    buildView(capabilityFixture, wide).series.map((line) => line.name),
    ["jumbo"],
  );
  assert.equal(wide.baseline, "jumbo");
  assert.deepEqual(wide.selected, initial.selected);
  const both = normalizeState(capabilityFixture, { ...wide, bits: "all" });
  assert.equal(buildView(capabilityFixture, both).series.length, 5);
  assert.deepEqual(
    decodeState(capabilityFixture, "#" + encodeState(both)),
    both,
  );
  assert(
    csvText(buildView(capabilityFixture, wide)).includes("jumbo,128,exact"),
  );
});

test("capability, quality and license filters compose without treating unknown as false", () => {
  const names = (filters) =>
    availableNames(
      capabilityFixture,
      normalizeState(capabilityFixture, filters),
    );
  assert.deepEqual(
    names({
      quality: "pass",
      starlark: "yes",
      streaming: "yes",
      constexpr: "yes",
      license: "Apache-2.0",
      notice: "no",
    }),
    ["mumbo"],
  );
  assert.deepEqual(names({ bits: "all", license: "MIT", notice: "yes" }), [
    "rapid_inline",
  ]);
  assert.deepEqual(names({ quality: "unknown" }), ["unknown"]);
  assert.deepEqual(names({ quality: "fail" }), ["tembo_5_4_X"]);
  assert(!names({ starlark: "no" }).includes("unknown"));
  assert.deepEqual(names({ bits: "128", streaming: "yes" }), ["jumbo"]);
  assert.deepEqual(names({ bits: "128", streaming: "native" }), []);
  const view = buildView(capabilityFixture, {
    bits: "all",
    quality: "pass",
    starlark: "yes",
    mode: "relative",
    baseline: "rapid_inline",
  });
  assert.equal(view.state.baseline, "mumbo");
  assert.equal(view.series[0].points[0].value, 100);
  const hidden = normalizeState(capabilityFixture, {
    bits: "all",
    license: "MIT",
    starlark: "yes",
  });
  assert.equal(buildView(capabilityFixture, hidden).series.length, 0);
  assert.equal(
    buildView(capabilityFixture, { ...hidden, license: "any", starlark: "any" })
      .series.length,
    5,
  );
});

test("embedded gzip measurements decode offline with the same model", async () => {
  const encoded = gzipSync(JSON.stringify(capabilityFixture)).toString(
    "base64",
  );
  assert.deepEqual(
    await decodePayload(encoded, "gzip-base64"),
    capabilityFixture,
  );
  assert.deepEqual(await decodePayload(JSON.stringify(fixture)), fixture);
});

test("layout confirmations retain qualified identities, boundary sizes and separate facade profiles offline", async () => {
  const browser = await chromium.launch({ headless: true });
  try {
    const page = await browser.newPage();
    const failures = [];
    const external = [];
    page.on("pageerror", (error) => failures.push(error.message));
    page.on("request", (request) => {
      if (/^https?:/.test(request.url())) external.push(request.url());
    });
    await page.goto(
      new URL(
        "../../mbo/hash/measurements/fambo_tembo_layout_20261231/visualizer.html",
        import.meta.url,
      ).href,
    );
    await page.locator("#chart svg").waitFor();
    assert.equal(await page.locator("#profile option").count(), 15);
    assert.equal(await page.locator("#maximum").inputValue(), "1048576");
    assert.equal(
      await page.locator('#algorithms input[name="algorithm"]').count(),
      12,
    );
    await page.locator("#quality").selectOption("pass");
    await page.locator("#notice").selectOption("no");
    await page
      .locator('input[name="algorithm"][value="fambo_next5_u1"]')
      .check();
    assert.match(
      await page.locator("#algorithm-details").textContent(),
      /PASS 188\/188/,
    );
    assert.equal(
      await page
        .locator('input[name="algorithm"][value="rapid_inline"]')
        .count(),
      0,
    );
    await page.locator("#quality").selectOption("any");
    await page.locator("#notice").selectOption("any");
    await page.locator("#profile").selectOption("family_api-linux-clang");
    await settle(page);
    assert.equal(
      await page.locator('#algorithms input[name="algorithm"]').count(),
      18,
    );
    await page.locator("#profile").selectOption("macos-generic");
    await settle(page);
    assert(
      await page
        .locator('input[name="algorithm"][value="fambo_next5_u1"]')
        .isChecked(),
    );
    await page.locator("#highlight").selectOption("fambo_next5_u1");
    const bookmark = new URL(page.url()).hash;
    await page.reload();
    await page.locator("#chart svg").waitFor();
    assert.equal(new URL(page.url()).hash, bookmark);
    assert.deepEqual(failures, []);
    assert.deepEqual(external, []);
  } finally {
    await browser.close();
  }
});

test("complete hash viewer filters widths, capabilities, licenses and notices offline", async () => {
  const browser = await chromium.launch({ headless: true });
  try {
    const page = await browser.newPage();
    const failures = [];
    const external = [];
    page.on("pageerror", (error) => failures.push(error.message));
    page.on("request", (request) => {
      if (/^https?:/.test(request.url())) external.push(request.url());
    });
    await page.goto(
      new URL(
        "../../mbo/hash/measurements/hash_visualizer.html",
        import.meta.url,
      ).href,
    );
    await page.locator("#chart svg").waitFor();
    const candidates = page.locator(
      'input[name="algorithm-group"][data-group-toggle="candidates"]',
    );
    const candidateAlgorithms = page
      .locator("fieldset")
      .filter({ has: candidates })
      .locator('input[name="algorithm"]');
    assert(await candidates.evaluate((input) => input.indeterminate));
    assert.equal(
      await candidates.evaluate(
        (input) => input.parentElement.firstChild.tagName,
      ),
      "INPUT",
    );
    await candidates.check();
    assert.equal(await candidateAlgorithms.count(), 4);
    assert(
      await candidateAlgorithms.evaluateAll((inputs) =>
        inputs.every((input) => input.checked),
      ),
    );
    assert(
      await page
        .locator('input[name="algorithm"][value="rapid_inline"]')
        .isChecked(),
    );
    await candidates.uncheck();
    assert(
      await candidateAlgorithms.evaluateAll((inputs) =>
        inputs.every((input) => !input.checked),
      ),
    );
    await page.locator('input[name="algorithm"][value="fambo_next6"]').check();
    assert(await candidates.evaluate((input) => input.indeterminate));
    assert.equal(
      await candidates.locator("..").getAttribute("class"),
      "group-toggle partial",
    );
    await page.locator("#bits").selectOption("128");
    assert.equal(await candidates.count(), 0);
    await page.locator("#bits").selectOption("64");
    assert(await candidates.evaluate((input) => input.indeterminate));
    await candidates.press("Space");
    assert(await candidates.isChecked());
    await page.locator("#reset").click();
    assert.equal(await page.locator("#profile option").count(), 24);
    assert.equal(
      await page.locator('#algorithms input[name="algorithm"]').count(),
      43,
    );
    await page.locator("#bits").selectOption("all");
    assert.equal(
      await page.locator('#algorithms input[name="algorithm"]').count(),
      46,
    );
    await page.locator('[data-group="all"]').click();
    assert.equal(await page.locator("polyline[data-algorithm]").count(), 46);
    await page.locator("#bits").selectOption("128");
    assert.equal(
      await page.locator('#algorithms input[name="algorithm"]').count(),
      3,
    );
    assert.equal(await page.locator("polyline[data-algorithm]").count(), 3);
    assert.match(
      await page.locator("#algorithm-details").textContent(),
      /64-bit output/,
    );
    await page.locator("#bits").selectOption("64");
    assert.equal(await page.locator("polyline[data-algorithm]").count(), 43);
    await page.locator("#quality").selectOption("pass");
    await page.locator("#starlark").selectOption("yes");
    await page.locator("#streaming").selectOption("yes");
    await page.locator("#constexpr").selectOption("yes");
    await page.locator("#license").selectOption("Apache-2.0");
    await page.locator("#notice").selectOption("no");
    assert.equal(
      await page.locator('#algorithms input[name="algorithm"]').count(),
      1,
    );
    assert.equal(
      await page.locator('#algorithms input[name="algorithm"]').inputValue(),
      "mumbo",
    );
    await page.locator("#bits").selectOption("128");
    assert.match(
      await page.locator("#message").textContent(),
      /No measured algorithms match/,
    );
    await page.locator("#quality").selectOption("fail");
    await page.locator("#starlark").selectOption("any");
    await page.locator("#streaming").selectOption("any");
    await page.locator("#license").selectOption("BSD-2-Clause");
    await page.locator("#notice").selectOption("yes");
    assert.equal(
      await page.locator('#algorithms input[name="algorithm"]').count(),
      1,
    );
    assert.equal(
      await page.locator('#algorithms input[name="algorithm"]').inputValue(),
      "xxh3_128",
    );
    const bookmark = new URL(page.url()).hash;
    await page.reload();
    await page.locator("#chart svg").waitFor();
    assert.equal(new URL(page.url()).hash, bookmark);
    await page.locator("#reset").click();
    await page.locator("#license").selectOption("CC0-1.0");
    await page.locator("#streaming").selectOption("yes");
    await page.locator("#quality").selectOption("pass");
    assert.equal(
      await page.locator('#algorithms input[name="algorithm"]').count(),
      1,
    );
    assert.equal(
      await page.locator('#algorithms input[name="algorithm"]').inputValue(),
      "siphash24",
    );
    await page.locator('#algorithms input[name="algorithm"]').check();
    assert.match(
      await page.locator("#algorithm-details").textContent(),
      /PASS 186\/186/,
    );
    await page.locator("#reset").click();
    await page.locator('[data-group="references"]').click();
    await page.locator("#profile").selectOption("linux-clang-runtime");
    await settle(page);
    await page.locator("#metric").selectOption("throughput");
    await page.locator("#mode").selectOption("relative");
    await page.locator("#baseline").selectOption("rapid_inline");
    await page.locator("#workload").selectOption("web");
    await page.locator("#highlight").selectOption("fambo_next6");
    assert.match(await page.locator("#ranking").textContent(), /fambo_next6/);
    assert.doesNotMatch(
      await page.locator("#chart").innerHTML(),
      /NaN|Infinity/,
    );
    await page.locator("#reset").click();
    await page.locator("#profile").selectOption("finalists-macos-generic");
    await settle(page);
    assert.equal(await page.locator("#maximum").inputValue(), "1048576");
    await page.locator('[data-group="all"]').click();
    assert.equal(
      await page.locator('#algorithms input[name="algorithm"]').count(),
      12,
    );
    await page.locator("#highlight").selectOption("fambo12_bulk");
    await page.locator("#minimum").fill("8192");
    await page.locator("#minimum").press("Tab");
    assert.match(await page.locator("#chart svg").textContent(), /1,048,576/);
    const [csvDownload] = await Promise.all([
      page.waitForEvent("download"),
      page.locator("#export-csv").click(),
    ]);
    const exportedCsv = readFileSync(await csvDownload.path(), "utf8");
    assert.match(exportedCsv, /fambo12_bulk/);
    assert.match(exportedCsv, /1048576/);
    const [svgDownload] = await Promise.all([
      page.waitForEvent("download"),
      page.locator("#export-svg").click(),
    ]);
    assert.match(readFileSync(await svgDownload.path(), "utf8"), /1,048,576/);
    const finalistBookmark = new URL(page.url()).hash;
    await page.reload();
    await page.locator("#chart svg").waitFor();
    assert.equal(new URL(page.url()).hash, finalistBookmark);
    assert.equal(await page.locator("#maximum").inputValue(), "1048576");
    await page.locator("#minimum").fill("1");
    await page.locator("#minimum").press("Tab");
    await page.locator("#profile").selectOption("macos-all");
    await settle(page);
    assert.equal(await page.locator("#maximum").inputValue(), "4096");
    assert.deepEqual(failures, []);
    assert.deepEqual(external, []);
  } finally {
    await browser.close();
  }
});

test("relative CPU and throughput retain their independent directions", () => {
  const cpu = buildView(fixture, { mode: "relative", baseline: "fambo" });
  assert.equal(cpu.series[0].points[0].value, 100);
  assert.equal(cpu.series[1].points[0].value, 200);
  assert.equal(cpu.rankings[0].name, "fambo");
  const speed = buildView(fixture, {
    metric: "throughput",
    mode: "relative",
    baseline: "fastest",
  });
  assert.equal(speed.series[0].points[0].value, 50);
  assert.equal(speed.series[1].points[0].value, 100);
  assert.equal(speed.rankings[0].name, "tembo_3_4");
});

test("range filtering, hidden reference, and empty selection remain explicit", () => {
  const view = buildView(fixture, {
    mode: "relative",
    selected: ["tembo_3_4"],
    baseline: "fambo",
    minimum: 64,
    maximum: 64,
  });
  assert.equal(view.series[0].points.length, 1);
  assert.equal(view.series[0].points[0].value, 200);
  assert.equal(view.rankings[0].count, 1);
  assert.equal(buildView(fixture, { selected: [] }).rankings.length, 0);
  assert.equal(renderSvg(buildView(fixture, { selected: [] })), "");
  const narrow = renderSvg(view);
  assert(narrow.includes(">64</text>"));
  assert(!narrow.includes("NaN"));
});

test("bookmarks round-trip selections and ignore unknown settings", () => {
  const state = normalizeState(fixture, {
    metric: "throughput",
    mode: "relative",
    workload: "web",
    baseline: "fastest",
    selected: ["tembo_3_4"],
    highlight: "tembo_3_4",
    minimum: 32,
    maximum: 128,
    scale: "linear",
  });
  assert.deepEqual(decodeState(fixture, "#" + encodeState(state)), state);
  assert.deepEqual(decodeState(fixture, "#selected=").selected, []);
  const invalid = decodeState(
    fixture,
    "#profile=missing&metric=bad&selected=fambo,missing&minimum=4096&maximum=1",
  );
  assert.equal(invalid.profile, "test");
  assert.equal(invalid.metric, "cpu");
  assert.deepEqual(invalid.selected, ["fambo"]);
  assert.equal(invalid.minimum, 1);
  assert.equal(invalid.maximum, 4096);
});

test("reduction viewer labels quality and accommodates all 24 legend entries", async () => {
  const options = { headless: true };
  if (process.env.CHROME_PATH) options.executablePath = process.env.CHROME_PATH;
  const browser = await chromium.launch(options);
  try {
    const page = await browser.newPage();
    const errors = [];
    page.on("pageerror", (error) => errors.push(error.message));
    await page.goto(
      new URL(
        "../../mbo/hash/measurements/tembo_reduction_20261229/visualizer.html",
        import.meta.url,
      ).href,
    );
    await page.waitForSelector("#chart svg");
    assert.equal(await page.title(), "Tembo lane reduction");
    assert.match(
      await page.locator("#quality-note").textContent(),
      /tembo_5_4_X fails SeedZeroes/,
    );
    assert.equal(
      await page
        .locator('input[name="algorithm"][value="tembo_5_4_X"]')
        .isChecked(),
      false,
    );
    await page.locator('[data-group="all"]').click();
    assert.equal(await page.locator("polyline[data-algorithm]").count(), 24);
    const clipped = await page
      .locator("g[data-highlight] text")
      .evaluateAll((nodes) =>
        nodes
          .filter((node) => {
            const box = node.getBBox();
            return (
              box.y + box.height > node.ownerSVGElement.viewBox.baseVal.height
            );
          })
          .map((node) => node.textContent),
      );
    assert.deepEqual(clipped, []);
    await page.locator("#quality").selectOption("pass");
    assert.equal(await page.locator('input[name="algorithm"]').count(), 23);
    assert.equal(await page.locator("polyline[data-algorithm]").count(), 23);
    await page.locator("#quality").selectOption("fail");
    assert.equal(await page.locator('input[name="algorithm"]').count(), 1);
    assert.equal(
      await page.locator('input[name="algorithm"]').inputValue(),
      "tembo_5_4_X",
    );
    await page
      .getByRole("checkbox", {
        name: "Toggle XOR reduction (5/4 fails SeedZeroes)",
        exact: true,
      })
      .uncheck();
    await page.locator("#quality").selectOption("any");
    assert.equal(
      await page.locator('input[name="algorithm"]:checked').count(),
      23,
    );
    await page.locator("#profile").selectOption("linux-clang");
    await settle(page);
    assert.match(
      await page.locator("#dataset-scope").textContent(),
      /24 algorithms/,
    );
    const complete = new URL(
      await page.locator("#all-algorithms").getAttribute("href"),
    );
    assert.equal(complete.pathname, "/mbo/hash/");
    assert.equal(
      new URLSearchParams(complete.hash.slice(1)).get("profile"),
      "linux-clang-all",
    );
    await page.locator('[data-group="none"]').click();
    await page.locator('input[name="algorithm"][value="tembo_4_4"]').check();
    await page.locator('input[name="algorithm"][value="tembo_4_4_X"]').check();
    await page.locator("#mode").selectOption("relative");
    await page.locator("#baseline").selectOption("tembo_4_4");
    await page.locator("#highlight").selectOption("tembo_4_4_X");
    assert.equal(await page.locator("polyline[data-algorithm]").count(), 2);
    assert.equal(
      await page
        .locator("polyline[data-algorithm]")
        .last()
        .getAttribute("data-algorithm"),
      "tembo_4_4_X",
    );
    assert.match(
      await page.locator("#chart svg").textContent(),
      /Tembo lane reduction/,
    );
    assert.deepEqual(errors, []);
  } finally {
    await browser.close();
  }
});

test("focused exports preserve source values and draw the selected series last", () => {
  const view = buildView(fixture, { mode: "relative", highlight: "fambo" });
  const svg = renderSvg(view);
  assert(
    svg.lastIndexOf('data-algorithm="fambo"') >
      svg.lastIndexOf('data-algorithm="tembo_3_4"'),
  );
  assert(svg.includes('stroke="#94a3b8" opacity="0.3"'));
  const csv = csvText(view);
  assert(csv.includes("fambo,64,exact,16,2,4,100,%"));
  assert(csv.includes("tembo_3_4,64,exact,16,4,8,200,%"));
});

test("Fambo viewer: offline controls, bookmarks, focus, tooltips and exports", async () => {
  const path = fileURLToPath(
    new URL(
      "../../mbo/hash/measurements/fambo_comparison_20261229/visualizer.html",
      import.meta.url,
    ),
  );
  const html = readFileSync(path, "utf8"),
    root = mkdtempSync(join(tmpdir(), "mbo-hash-viewer-"));
  const options = { headless: true };
  if (process.env.CHROME_PATH) options.executablePath = process.env.CHROME_PATH;
  let browser, server;
  try {
    browser = await chromium.launch(options);
    const page = await browser.newPage({
      acceptDownloads: true,
      viewport: { width: 1280, height: 1000 },
    });
    page.setDefaultTimeout(10000);
    const errors = [],
      external = [];
    page.on("pageerror", (error) => errors.push(error.message));
    page.on("request", (request) => {
      if (/^https?:/.test(request.url())) external.push(request.url());
    });
    await page.goto(
      new URL(
        "../../mbo/hash/measurements/fambo_comparison_20261229/visualizer.html",
        import.meta.url,
      ).href,
    );
    await page.waitForSelector("#chart svg");
    const data = await decodePayload(
      await page.locator("#measurement-data").textContent(),
      await page.locator("#measurement-data").getAttribute("data-encoding"),
    );
    assert.equal(data.algorithms.length, 16);
    assert.equal(
      await page
        .locator("polyline[data-algorithm]")
        .last()
        .getAttribute("data-algorithm"),
      "fambo",
    );
    for (const profile of Object.keys(data.profiles))
      for (const metric of ["cpu", "throughput"])
        for (const mode of ["absolute", "relative"])
          for (const workload of ["exact", "short", "web"]) {
            await page.locator("#profile").selectOption(profile);
            await settle(page);
            await page.locator("#metric").selectOption(metric);
            await page.locator("#mode").selectOption(mode);
            await page.locator("#workload").selectOption(workload);
            const state = decodeState(data, new URL(page.url()).hash),
              expected = buildView(data, state);
            assert.equal(
              await page
                .locator("#ranking tbody tr")
                .first()
                .locator("td")
                .first()
                .textContent(),
              expected.rankings[0].name,
            );
            assert(
              !(await page
                .locator("#chart")
                .innerHTML()
                .then((value) => /NaN|Infinity/.test(value))),
            );
          }
    await page.locator("#reset").click();
    await page
      .getByRole("button", { name: "Fambo + references", exact: true })
      .click();
    assert.equal(
      await page.locator('#algorithms input[name="algorithm"]:checked').count(),
      5,
    );
    await page.locator("#highlight").selectOption("rapidhash");
    assert.equal(
      await page
        .locator("polyline[data-algorithm]")
        .last()
        .getAttribute("data-algorithm"),
      "rapidhash",
    );
    await page.locator("#mode").selectOption("relative");
    await page.locator("#baseline").selectOption("fastest");
    await page.locator("#metric").selectOption("throughput");
    await page.locator("#minimum").fill("16");
    await page.locator("#minimum").press("Tab");
    await page.locator("#maximum").fill("128");
    await page.locator("#maximum").press("Tab");
    const bookmark = new URL(page.url()).hash;
    await page.reload();
    await page.waitForSelector("#chart svg");
    assert.equal(new URL(page.url()).hash, bookmark);
    const state = decodeState(data, bookmark),
      view = buildView(data, state),
      geometry = chartGeometry(view);
    await page.locator("#chart").scrollIntoViewIfNeeded();
    const box = await page.locator("#chart svg").boundingBox();
    await page.mouse.move(
      box.x + (geometry.x(64) / geometry.width) * box.width,
      box.y + ((geometry.top + 40) / geometry.height) * box.height,
    );
    await page.locator("#tooltip:not([hidden])").waitFor();
    assert((await page.locator("#tooltip").textContent()).includes("64 bytes"));
    const svgDownload = page.waitForEvent("download");
    await page.locator("#export-svg").click();
    const svg = await svgDownload;
    await svg.saveAs(join(root, "chart.svg"));
    assert.equal(
      readFileSync(join(root, "chart.svg"), "utf8"),
      renderSvg(view),
    );
    const csvDownload = page.waitForEvent("download");
    await page.locator("#export-csv").click();
    const csv = await csvDownload;
    await csv.saveAs(join(root, "chart.csv"));
    assert.equal(readFileSync(join(root, "chart.csv"), "utf8"), csvText(view));
    await page.getByRole("button", { name: "Clear", exact: true }).click();
    assert.equal(await page.locator("#chart svg").count(), 0);
    assert.equal(
      await page.locator("#message").textContent(),
      "Select at least one algorithm.",
    );
    assert.equal(await page.locator("#export-svg").isDisabled(), true);
    assert.deepEqual(external, []);
    assert.deepEqual(errors, []);
    server = createServer((request, response) => {
      response.setHeader("Content-Type", "text/html");
      response.end(html);
    });
    await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
    await page.goto(
      `http://127.0.0.1:${server.address().port}/mbo/site/tag/v0.7.1/hash_visualizer.html${bookmark}`,
    );
    await page.waitForSelector("#chart svg");
    assert.equal(await page.locator("#highlight").inputValue(), "rapidhash");
    assert.equal(await page.locator("#metric").inputValue(), "throughput");
    await page.setViewportSize({ width: 390, height: 844 });
    assert(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth + 1,
      ),
    );
    assert.deepEqual(errors, []);
  } finally {
    if (browser) await browser.close();
    if (server) await new Promise((resolve) => server.close(resolve));
    rmSync(root, { recursive: true, force: true });
  }
});
