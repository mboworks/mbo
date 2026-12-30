// SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
// SPDX-License-Identifier: Apache-2.0
import assert from "node:assert/strict";
import { mkdtempSync, readFileSync, rmSync } from "node:fs";
import { createServer } from "node:http";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { gzipSync } from "node:zlib";
import { fileURLToPath } from "node:url";
import { chromium } from "playwright";
import {
  availableNames,
  buildView,
  decodePayload,
  chartGeometry,
  completeViewerHref,
  csvText,
  decodeState,
  encodeState,
  normalizeState,
  renderSvg,
} from "../../mbo/hash/measurements/visualizer/viewer.mjs";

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
    const data = JSON.parse(
      await page.locator("#measurement-data").textContent(),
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
