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

export function algorithmBits(data, name, profile) {
  return (
    data.profiles?.[profile]?.algorithm_metadata?.[name]?.bits ??
    data.algorithm_metadata?.[name]?.bits ??
    (name === "jumbo" || name.endsWith("_128") ? 128 : 64)
  );
}

function profileNames(data, state) {
  return Object.keys(data.profiles[state.profile].algorithms).filter((name) => {
    const meta =
      data.profiles[state.profile].algorithm_metadata?.[name] ||
      data.algorithm_metadata?.[name] ||
      {};
    if (
      state.bits !== "all" &&
      algorithmBits(data, name, state.profile) !== Number(state.bits)
    )
      return false;
    if (
      state.quality !== "any" &&
      (meta.quality || "unknown") !== state.quality
    )
      return false;
    if (
      state.license !== "any" &&
      (meta.license || "unknown") !== state.license
    )
      return false;
    if (state.seeded !== "any" && (meta.seeded || "unknown") !== state.seeded)
      return false;
    for (const field of ["starlark", "streaming", "constexpr", "notice"]) {
      const value = meta[field === "notice" ? "notice_required" : field];
      const status =
        value === true ? "yes" : value === false ? "no" : "unknown";
      if (field === "streaming" && state.streaming === "native") {
        if (
          value !== true ||
          meta.streaming_bits !== algorithmBits(data, name, state.profile)
        )
          return false;
      } else if (state[field] !== "any" && state[field] !== status)
        return false;
    }
    return true;
  });
}

// Configuration cohorts never combine different measurement sets. Older
// single-capture pages without sets keep their machine/compiler family.
export function comparisonConfigs(data, profileId) {
  const focus = data.profiles[profileId];
  return Object.keys(data.profiles).filter((id) => {
    const profile = data.profiles[id];
    return (
      !profile.deferred &&
      (focus.measurement_set
        ? profile.measurement_set === focus.measurement_set
        : (profile.profile_family || id) ===
          (focus.profile_family || profileId))
    );
  });
}

export const configurationChartActive = (state) =>
  state.view === "configurations" ||
  (!state.view &&
    Boolean(state.chart_algorithm && state.chart_algorithm !== "none"));
const matrixAnalysis = (state) =>
  (state.view || state.analysis) === "matrix" ||
  configurationChartActive(state);

const rankedSelectionActive = (state) =>
  state.rank_top && state.rank_top !== "custom";
const rankCandidates = (data, state) =>
  state.rank_source === "selected" ? state.rank_pool : data.algorithms;
const fastestLabel = (state) =>
  rankedSelectionActive(state) ? "Fastest candidate" : "Fastest selected";

export const confidenceMode = (state) =>
  state.band_statistic === "confidence" &&
  state.bands !== "off" &&
  state.config_draw !== "lines";
const rankingWorkload = (state) =>
  state.table_sort === "chart" ? state.workload : state.table_sort;
function chartPolicy(data, state) {
  if (!confidenceMode(state)) return state;
  const choices =
    data.profiles[state.profile].sample_choices || data.sample_choices || [];
  return {
    ...state,
    ...(choices.map(String).includes("all") ? { best: "all" } : {}),
    smoothing: "off",
  };
}
export const CONFIDENCE_T = {
  90: 1.812461122811673,
  95: 2.228138851986275,
  99: 3.169272672616987,
};
export function intervalBounds(profile, state, point) {
  if (!confidenceMode(state))
    return state.metric === "cpu"
      ? [point.cpu_min_ns, point.cpu_max_ns]
      : [point.gib_min_per_second, point.gib_max_per_second];
  if (profile.confidence_interval?.degrees_of_freedom !== 10)
    return [undefined, undefined];
  const cpu = state.metric === "cpu";
  const mean = point[cpu ? "mean_cpu_ns" : "mean_gib_per_second"];
  const error =
    point[cpu ? "cpu_standard_error_ns" : "gib_standard_error_per_second"];
  const rounding =
    point[cpu ? "cpu_mean_rounding_ns" : "gib_mean_rounding_per_second"] || 0;
  if (!(mean > 0) || !Number.isFinite(error) || error < 0)
    return [undefined, undefined];
  const radius =
    CONFIDENCE_T[state.confidence_level || "95"] * error + rounding;
  return [mean - radius, mean + radius];
}
const confidenceNote = (state) =>
  `Pointwise ${state.confidence_level}% Student-t intervals for the all-repetition mean, calculated in the browser from the retained standard error. Confidence charts use all 11 repetitions without length smoothing. Average of still controls workload comparisons; other charts use that selection. Smoothing resumes when confidence bands are off. Assumes independent, approximately normal repetitions. In relative mode the recorded reference mean is fixed; reference uncertainty is not propagated into a ratio interval.`;

export function availableNames(data, state) {
  if (!matrixAnalysis(state)) return profileNames(data, state);
  const profiles = state.configs?.length
    ? state.configs
    : comparisonConfigs(data, state.profile);
  const matches = profiles.map(
    (profile) => new Set(profileNames(data, { ...state, profile })),
  );
  return data.algorithms.filter((name) =>
    matches.every((names) => names.has(name)),
  );
}

// Loaded captures are immutable; the loader replaces the algorithm object when data arrives.
const comparisonCoordinateCache = new WeakMap();
export function comparisonByteRange(data, state) {
  const ids = matrixAnalysis(state)
    ? state.configs?.length
      ? state.configs
      : comparisonConfigs(data, state.profile)
    : [state.profile];
  const sizes = new Set();
  for (const id of ids) {
    const profile = data.profiles[id];
    let coordinates = comparisonCoordinateCache.get(profile.algorithms);
    if (!coordinates) {
      const measured = new Set();
      if (profile.point_sizes) {
        for (const points of Object.values(profile.point_sizes))
          for (const bytes of points) measured.add(bytes);
      } else if (!profile.external_data && !profile.deferred) {
        for (const workloads of Object.values(profile.algorithms))
          for (const points of Object.values(workloads))
            if (Array.isArray(points))
              for (const point of points) measured.add(point.bytes);
      }
      coordinates = [...measured];
      if (coordinates.length)
        comparisonCoordinateCache.set(profile.algorithms, coordinates);
    }
    if (!coordinates.length)
      coordinates = [
        profile.minimum_bytes || 1,
        profile.maximum_bytes || data.maximum_bytes || 4096,
      ];
    for (const bytes of coordinates) sizes.add(bytes);
  }
  const coordinates = [...sizes]
    .filter((bytes) => Number.isSafeInteger(bytes) && bytes > 0)
    .sort((a, b) => a - b);
  if (!coordinates.length) coordinates.push(1);
  const absoluteMinimum = coordinates[0],
    absoluteMaximum = coordinates.at(-1);
  const limit = (value, fallback) =>
    Number.isFinite(Number(value))
      ? Math.max(
          absoluteMinimum,
          Math.min(absoluteMaximum, Math.round(Number(value))),
        )
      : fallback;
  const maximum = limit(state.comparison_maximum, absoluteMaximum);
  const minimum = Math.min(
    maximum,
    limit(state.comparison_minimum, absoluteMinimum),
  );
  return {
    minimum,
    maximum,
    absoluteMinimum,
    absoluteMaximum,
    sizes: coordinates,
  };
}

export function normalizeState(data, input = {}) {
  const choose = (value, choices, fallback) =>
    choices.includes(value) ? value : fallback;
  const requested = data.profile_aliases?.[input.profile] || input.profile;
  let profile = Object.hasOwn(data.profiles, requested)
    ? requested
    : data.default_profile || Object.keys(data.profiles)[0];
  const measurement = {};
  if (
    data.profiles[profile].optimization ||
    data.profiles[profile].architecture ||
    data.profiles[profile].measurement_set
  ) {
    const original = data.profiles[profile];
    let matches = Object.entries(data.profiles).filter(
      ([id, other]) =>
        (other.profile_family || id) === (original.profile_family || profile),
    );
    if (original.measurement_set) {
      measurement.measurement_set = choose(
        input.measurement_set,
        matches.map(([, other]) => other.measurement_set),
        original.measurement_set,
      );
      matches = matches.filter(
        ([, other]) => other.measurement_set === measurement.measurement_set,
      );
    }
    if (original.architecture) {
      const architectures = matches.map(([, other]) => other.architecture);
      measurement.architecture = choose(
        input.architecture,
        architectures,
        choose(original.architecture, architectures, architectures[0]),
      );
      matches = matches.filter(
        ([, other]) => other.architecture === measurement.architecture,
      );
    }
    if (original.optimization) {
      const optimizations = matches.map(([, other]) => other.optimization);
      measurement.optimization = choose(
        input.optimization,
        optimizations,
        choose(original.optimization, optimizations, optimizations[0]),
      );
      matches = matches.filter(
        ([, other]) => other.optimization === measurement.optimization,
      );
    }
    profile = matches[0][0];
  }
  const sampleChoices =
    data.profiles[profile].sample_choices || data.sample_choices;
  if (sampleChoices) {
    measurement.best = choose(
      String(input.best),
      sampleChoices.map(String),
      choose(
        String(data.default_best || 7),
        sampleChoices.map(String),
        String(sampleChoices[0]),
      ),
    );
  }
  const view = choose(
    input.view,
    ["single", "matrix", "configurations"],
    input.chart_algorithm && input.chart_algorithm !== "none"
      ? "configurations"
      : choose(input.analysis, ["single", "matrix"], "single"),
  );
  let bands = choose(
    input.bands,
    ["off", "highlight", "reference", "focus"],
    "off",
  );
  let draw = choose(
    input.config_draw,
    ["lines", "bands", "both"],
    !input.view && view === "configurations"
      ? "both"
      : bands === "off"
        ? "lines"
        : "both",
  );
  if (!input.view) {
    // Older configuration charts had their own drawing setting; preserve what they actually showed.
    if (view === "configurations") bands = draw === "lines" ? "off" : "focus";
    else draw = bands === "off" ? "lines" : "both";
  } else if (bands === "off") draw = "lines";
  else if (draw === "lines") draw = "both";
  const rankTop = choose(
    String(input.rank_top),
    ["custom", "all", ...Array.from({ length: 20 }, (_, i) => String(i + 1))],
    "custom",
  );
  const rankSource = choose(input.rank_source, ["all", "selected"], "all");
  const filters = {
    profile,
    ...measurement,
    view,
    analysis:
      view === "configurations"
        ? choose(input.analysis, ["single", "matrix"], "single")
        : view,
    chart_algorithm: choose(
      input.chart_algorithm,
      ["none", ...data.algorithms],
      "none",
    ),
    bits: choose(input.bits, ["64", "128", "all"], data.default_bits || "64"),
    quality: choose(input.quality, ["any", "pass", "fail", "unknown"], "any"),
    license: choose(
      input.license,
      [
        "any",
        "unknown",
        ...Object.values(data.algorithm_metadata || {}).map(
          (meta) => meta.license,
        ),
      ],
      "any",
    ),
    seeded: choose(
      input.seeded,
      ["any", "yes", "keyed", "no", "unknown"],
      "any",
    ),
  };
  for (const field of ["starlark", "streaming", "constexpr", "notice"]) {
    filters[field] = choose(
      input[field],
      field === "streaming"
        ? ["any", "yes", "native", "no", "unknown"]
        : ["any", "yes", "no", "unknown"],
      "any",
    );
  }
  const cohort = comparisonConfigs(data, profile);
  filters.configs =
    Array.isArray(input.configs) &&
    (!input.configs.length || input.configs.some((id) => cohort.includes(id)))
      ? cohort.filter((id) => input.configs.includes(id))
      : cohort;
  const names = availableNames(data, filters);
  const defaults =
    data.default_selected ||
    data.algorithms.filter(
      (name) => name === "fambo" || name.startsWith("tembo_"),
    );
  // Keep hidden selections so changing width, profile, or capabilities is reversible.
  const selected = data.algorithms.filter((name) =>
    (Array.isArray(input.selected) ? input.selected : defaults).includes(name),
  );
  const visible = selected.filter((name) => names.includes(name));
  const maximumBytes = data.maximum_bytes || 4096;
  const profileMaximum = Math.min(
    maximumBytes,
    data.profiles[profile].maximum_bytes || 4096,
  );
  let minimum = Math.max(1, Math.min(maximumBytes, Number(input.minimum) || 1));
  let maximum = Math.max(
    1,
    Math.min(maximumBytes, Number(input.maximum) || profileMaximum),
  );
  if (minimum > maximum) {
    minimum = 1;
    maximum = profileMaximum;
  }
  const defaultBaseline = names.includes(data.default_baseline)
    ? data.default_baseline
    : names.includes("fambo")
      ? "fambo"
      : names[0] || "fastest";
  const baseline = choose(
    input.baseline,
    [...names, "fastest"],
    defaultBaseline,
  );
  const highlight = visible.includes(data.default_highlight)
    ? data.default_highlight
    : visible.includes("fambo")
      ? "fambo"
      : "none";
  const comparisonRange = comparisonByteRange(data, {
    ...filters,
    comparison_minimum: input.comparison_minimum,
    comparison_maximum: input.comparison_maximum,
  });
  const rightPanel = choose(input.right_panel, ["open", "closed"], "open");
  const revealChart =
    view === "matrix" && rightPanel === "closed" && input.show_chart !== "yes";
  return {
    ...filters,
    selected,
    minimum,
    maximum,
    comparison_minimum:
      input.comparison_minimum === undefined ||
      input.comparison_minimum === "min"
        ? "min"
        : comparisonRange.minimum,
    comparison_maximum:
      input.comparison_maximum === undefined ||
      input.comparison_maximum === "max"
        ? "max"
        : comparisonRange.maximum,
    metric: choose(input.metric, ["cpu", "throughput"], "cpu"),
    mode: choose(
      input.mode,
      ["absolute", "relative"],
      data.default_mode || "absolute",
    ),
    workload: choose(input.workload, ["exact", "short", "web"], "exact"),
    scale: choose(input.scale, ["auto", "linear", "log"], "auto"),
    x_scale: choose(input.x_scale, ["log", "linear"], "log"),
    smoothing: choose(
      String(input.smoothing),
      ["off", "3", "5", "9", "17", "33"],
      "off",
    ),
    bands,
    band_statistic: choose(
      input.band_statistic === "confidence95"
        ? "confidence"
        : input.band_statistic,
      ["minmax", "confidence"],
      "minmax",
    ),
    confidence_level: choose(
      String(input.confidence_level),
      ["90", "95", "99"],
      "95",
    ),
    relative_positive: choose(
      String(input.relative_positive),
      ["auto", "5", "10", "20", "50", "100"],
      "auto",
    ),
    relative_negative: choose(
      String(input.relative_negative),
      ["auto", "5", "10", "20", "50", "100"],
      "auto",
    ),
    baseline,
    highlight: choose(input.highlight, [...visible, "none"], highlight),
    config_draw: draw,
    rank_top: rankTop,
    rank_source: rankSource,
    rank_pool:
      rankSource === "selected" && rankTop !== "custom"
        ? data.algorithms.filter((name) =>
            (Array.isArray(input.rank_pool)
              ? input.rank_pool
              : selected
            ).includes(name),
          )
        : [],
    config_highlight: choose(
      input.config_highlight,
      ["none", ...filters.configs],
      "none",
    ),
    show_chart: revealChart
      ? "yes"
      : choose(String(input.show_chart), ["yes", "no"], "no"),
    folded_table:
      rightPanel === "closed" &&
      view === "matrix" &&
      (revealChart || input.folded_table === "yes")
        ? "yes"
        : "no",
    left_panel: choose(input.left_panel, ["open", "closed"], "open"),
    right_panel: rightPanel,
    table_sort: choose(
      input.table_sort,
      ["overall", "exact", "web", "short", "name", "chart"],
      "overall",
    ),
    table_rank:
      baseline === "fastest"
        ? "metric"
        : choose(input.table_rank, ["metric", "points", "configs"], "metric"),
  };
}

export function changeView(data, input, view) {
  const state = normalizeState(data, input);
  if (view !== "configurations")
    return normalizeState(data, { ...state, view, analysis: view });
  const names = availableNames(data, { ...state, view }).filter((name) =>
    state.selected.includes(name),
  );
  const algorithm = names.includes(state.chart_algorithm)
    ? state.chart_algorithm
    : names.includes(state.highlight)
      ? state.highlight
      : names[0] || "none";
  return normalizeState(data, { ...state, view, chart_algorithm: algorithm });
}

export function decodeState(data, hash) {
  const params = new URLSearchParams(hash.replace(/^#/, ""));
  const input = Object.fromEntries(params);
  if (params.has("selected"))
    input.selected = params.get("selected").split(",").filter(Boolean);
  if (params.has("rank_pool"))
    input.rank_pool = params.get("rank_pool").split(",").filter(Boolean);
  if (params.has("configs"))
    input.configs = params.get("configs").split(",").filter(Boolean);
  return normalizeState(data, input);
}

export function encodeState(state) {
  return new URLSearchParams({
    ...state,
    selected: state.selected.join(","),
    configs: state.configs.join(","),
  }).toString();
}

export const geometricMean = (values) =>
  Math.exp(
    values.reduce((sum, value) => sum + Math.log(value), 0) / values.length,
  );

export function sampleValue(profile, best, point, metric) {
  const key =
    !best || best === String(profile.aggregation?.kept || 3)
      ? metric
      : best === "all"
        ? metric === "cpu_ns"
          ? "mean_cpu_ns"
          : "mean_gib_per_second"
        : metric === "cpu_ns"
          ? `cpu_best${best}_ns`
          : `gib_best${best}_per_second`;
  if (!(point[key] > 0) || !Number.isFinite(point[key]))
    throw new Error("The selected sample mean is missing or invalid.");
  return point[key];
}

export function buildComparison(data, input) {
  const state = normalizeState(data, input);
  if (rankedSelectionActive(state)) {
    const pool = buildComparison(data, {
      ...state,
      rank_top: "custom",
      selected: rankCandidates(data, state),
    });
    const workload = rankingWorkload(state);
    const candidates = ["overall", "name"].includes(workload)
      ? pool.rows
      : pool.rows.filter((row) => row.workloads[workload].points > 0);
    return {
      ...pool,
      state,
      empty_range:
        pool.empty_range || (!candidates.length && pool.rows.length > 0),
      candidate_count: candidates.length,
      rows:
        state.rank_top === "all"
          ? candidates
          : candidates.slice(0, Number(state.rank_top)),
    };
  }
  const configs = matrixAnalysis(state) ? state.configs : [state.profile];
  const names = availableNames(data, state).filter((name) =>
    state.selected.includes(name),
  );
  const range = comparisonByteRange(data, state);
  const result = {
    state,
    configs,
    range,
    rows: [],
    excluded: [],
    metric: state.metric,
  };
  if (!configs.length || !names.length) return result;
  const metric = state.metric === "cpu" ? "cpu_ns" : "gib_per_second";
  const workloadNames = ["exact", "web", "short"];
  const tables = configs.map((id) => {
    const profile = data.profiles[id];
    if (profile.external_data || profile.deferred)
      throw new Error("Comparison measurements are still loading.");
    if (
      state.best &&
      !(profile.sample_choices || data.sample_choices || [])
        .map(String)
        .includes(state.best)
    )
      throw new Error(
        "The selected configurations do not share this sample mean.",
      );
    return Object.fromEntries(
      workloadNames.map((workload) => {
        const withinRange = (point) =>
          point.bytes >= range.minimum && point.bytes <= range.maximum;
        const peers = new Map(
          names.map((name) => [
            name,
            new Map(
              (profile.algorithms[name]?.[workload] || [])
                .filter(withinRange)
                .map((point) => [
                  point.bytes,
                  sampleValue(profile, state.best, point, metric),
                ]),
            ),
          ]),
        );
        let reference;
        if (state.baseline === "fastest") {
          reference = new Map();
          for (const points of peers.values())
            for (const [bytes, value] of points) {
              const old = reference.get(bytes);
              reference.set(
                bytes,
                old === undefined
                  ? value
                  : state.metric === "cpu"
                    ? Math.min(old, value)
                    : Math.max(old, value),
              );
            }
        } else {
          reference = new Map(
            (profile.algorithms[state.baseline]?.[workload] || [])
              .filter(withinRange)
              .map((point) => [
                point.bytes,
                sampleValue(profile, state.best, point, metric),
              ]),
          );
        }
        return [workload, { peers, reference }];
      }),
    );
  });
  if (
    !tables.some((table) =>
      Object.values(table).some((workload) => workload.reference.size),
    )
  ) {
    result.empty_range = true;
    return result;
  }
  for (const name of names) {
    const workloads = {};
    let valid = true;
    for (const workload of workloadNames) {
      let wins = 0,
        points = 0;
      const profiles = [];
      for (let index = 0; index < configs.length; ++index) {
        const { peers, reference } = tables[index][workload];
        const values = peers.get(name);
        if (!reference.size) {
          profiles.push({
            id: configs[index],
            ratio: null,
            wins: 0,
            points: 0,
          });
          continue;
        }
        if (
          values.size !== reference.size ||
          [...reference.keys()].some((size) => !values.has(size))
        ) {
          valid = false;
          break;
        }
        const ratios = [...reference].map(
          ([bytes, baseline]) => values.get(bytes) / baseline,
        );
        const won = ratios.filter((ratio) =>
          state.metric === "cpu" ? ratio < 1 : ratio > 1,
        ).length;
        wins += won;
        points += ratios.length;
        profiles.push({
          id: configs[index],
          ratio: geometricMean(ratios),
          wins: won,
          points: ratios.length,
        });
      }
      if (!valid) break;
      const available = profiles.filter((profile) => profile.points > 0);
      const ratio = available.length
        ? geometricMean(available.map((profile) => profile.ratio))
        : null;
      workloads[workload] = {
        ratio,
        change: available.length
          ? 100 * (state.metric === "cpu" ? 1 - ratio : ratio - 1)
          : null,
        wins,
        points,
        win_percent: points ? (100 * wins) / points : null,
        config_wins: available.filter((profile) =>
          state.metric === "cpu" ? profile.ratio < 1 : profile.ratio > 1,
        ).length,
        configurations: available.length,
        profiles,
      };
    }
    if (!valid) {
      result.excluded.push(name);
      continue;
    }
    const available = Object.values(workloads).filter(
      (workload) => workload.points > 0,
    );
    if (!available.length) continue;
    const overall = geometricMean(available.map((workload) => workload.ratio));
    const perConfiguration = configs
      .map((id, index) => {
        const ratios = available
          .map((workload) => workload.profiles[index])
          .filter((profile) => profile.points > 0)
          .map((profile) => profile.ratio);
        return ratios.length ? geometricMean(ratios) : null;
      })
      .filter((ratio) => ratio !== null);
    result.rows.push({
      name,
      workloads,
      overall,
      change: 100 * (state.metric === "cpu" ? 1 - overall : overall - 1),
      overall_win_percent:
        available.reduce((sum, workload) => sum + workload.win_percent, 0) /
        available.length,
      overall_config_wins: perConfiguration.filter((ratio) =>
        state.metric === "cpu" ? ratio < 1 : ratio > 1,
      ).length,
      overall_configurations: perConfiguration.length,
    });
  }
  const score = (row, rank) => {
    const stats =
      rankingWorkload(state) === "overall"
        ? {
            change: row.change,
            win_percent: row.overall_win_percent,
            config_wins: row.overall_config_wins,
          }
        : row.workloads[rankingWorkload(state)];
    if (stats.change === null) return -Infinity;
    return rank === "points"
      ? stats.win_percent
      : rank === "configs"
        ? stats.config_wins
        : stats.change;
  };
  result.rows.sort((left, right) =>
    state.table_sort === "name"
      ? left.name.localeCompare(right.name)
      : score(right, state.table_rank) - score(left, state.table_rank) ||
        score(right, "metric") - score(left, "metric") ||
        left.name.localeCompare(right.name),
  );
  return result;
}

export function comparisonCsv(comparison) {
  const { state } = comparison;
  const rows = [
    [
      "algorithm",
      "configuration",
      "workload",
      "metric",
      "baseline",
      "averaged_samples",
      "minimum_comparison_bytes",
      "maximum_comparison_bytes",
      "ratio",
      "improvement_percent",
      "point_wins",
      "points",
      "point_win_percent",
      "configuration_wins",
      "configurations",
      "overall_ratio",
      "overall_improvement_percent",
    ],
  ];
  for (const row of comparison.rows)
    for (const [workload, stats] of Object.entries(row.workloads)) {
      const common = [
        row.name,
        "selected configurations",
        workload,
        state.metric,
        state.baseline,
        state.best || "recorded",
        comparison.range.minimum,
        comparison.range.maximum,
      ];
      rows.push([
        ...common,
        stats.ratio,
        stats.change,
        stats.wins,
        stats.points,
        stats.win_percent,
        stats.config_wins,
        stats.configurations,
        row.overall,
        row.change,
      ]);
      for (const [index, profile] of stats.profiles.entries()) {
        const ratios = Object.values(row.workloads)
          .map((workload) => workload.profiles[index])
          .filter((point) => point.points > 0)
          .map((point) => point.ratio);
        const overall = ratios.length ? geometricMean(ratios) : null;
        rows.push([
          row.name,
          profile.id,
          ...common.slice(2),
          profile.ratio,
          profile.points
            ? 100 *
              (state.metric === "cpu" ? 1 - profile.ratio : profile.ratio - 1)
            : null,
          profile.wins,
          profile.points,
          profile.points ? (100 * profile.wins) / profile.points : null,
          profile.points
            ? Number(
                state.metric === "cpu" ? profile.ratio < 1 : profile.ratio > 1,
              )
            : 0,
          profile.points ? 1 : 0,
          overall,
          overall === null
            ? null
            : 100 * (state.metric === "cpu" ? 1 - overall : overall - 1),
        ]);
      }
    }
  return (
    rows
      .map((row) =>
        row
          .map((value) => `"${String(value ?? "").replaceAll('"', '""')}"`)
          .join(","),
      )
      .join("\n") + "\n"
  );
}

export function smoothPoints(points, span) {
  const radius = Math.floor(Number(span) / 2);
  if (!(radius > 0)) return points;
  return points.map((point, index) => {
    const neighbors = points.slice(
      Math.max(0, index - radius),
      index + radius + 1,
    );
    const start = Math.max(0, index - radius);
    const average = (key) => {
      let sum = 0,
        weights = 0;
      for (const [offset, peer] of neighbors.entries()) {
        if (!Number.isFinite(peer[key])) return undefined;
        const weight = radius + 1 - Math.abs(start + offset - index);
        sum += weight * peer[key];
        weights += weight;
      }
      return sum / weights;
    };
    return {
      ...point,
      value: average("value"),
      lower: average("lower"),
      upper: average("upper"),
    };
  });
}

export function rangeSeries(view, highlight = view.state.highlight) {
  if (view.configAlgorithm) {
    if (view.state.config_draw === "lines") return [];
    const ordered = [...view.series].sort(
      (a, b) => Number(a.name === highlight) - Number(b.name === highlight),
    );
    const references =
      view.state.bands === "reference" || view.state.bands === "focus"
        ? [
            view.referenceEnvelope,
            view.series.find((line) => line.name === highlight)?.referenceBand,
          ].filter(Boolean)
        : [];
    const targets =
      view.state.bands === "focus"
        ? ordered
        : view.state.bands === "highlight"
          ? ordered.filter((line) => line.name === highlight)
          : [];
    return [...references, ...targets];
  }
  const reference =
    view.state.bands === "reference" || view.state.bands === "focus";
  const highlighted =
    view.state.bands === "highlight" || view.state.bands === "focus";
  const result = [];
  if (reference) {
    const line =
      view.referenceBand ||
      view.series.find((item) => item.name === view.state.baseline);
    if (line) result.push(line);
  }
  if (highlighted) {
    const line = view.series.find((item) => item.name === highlight);
    if (line && !result.some((item) => item.name === line.name))
      result.push(line);
  }
  return result;
}

function bandFallback(view, rebuild) {
  if (
    view.state.config_draw !== "bands" ||
    !view.series.some((line) => line.points.length) ||
    rangeSeries(view).some((line) =>
      line.points.some(
        (point) => Number.isFinite(point.lower) && Number.isFinite(point.upper),
      ),
    )
  )
    return view;
  const fallback = rebuild();
  return {
    ...fallback,
    bandFallback:
      "No recorded bounds for the requested bands. Showing lines instead; the band preference is retained.",
  };
}

// Project drawn series without narrowing the pointwise Fastest reference pool.
export function buildView(data, input, displayed = null) {
  const preferences = normalizeState(data, input);
  const state = chartPolicy(data, preferences);
  const profile = data.profiles[state.profile];
  if (profile.deferred || profile.external_data)
    throw new Error(
      "Open the selected architecture's viewer before rendering its measurements.",
    );
  const metricKey = state.metric === "cpu" ? "cpu_ns" : "gib_per_second";
  const value = (point, metric) =>
    sampleValue(profile, state.best, point, metric);
  const names = availableNames(data, state);
  const referenceNames = (
    rankedSelectionActive(state) ? rankCandidates(data, state) : state.selected
  ).filter((name) => names.includes(name) && profile.algorithms[name]);
  const series = referenceNames
    .filter(
      (name) =>
        state.selected.includes(name) &&
        (!displayed || displayed.includes(name)),
    )
    .map((name) => ({
      bits: algorithmBits(data, name, state.profile),
      name,
      color: COLORS[data.algorithms.indexOf(name) % COLORS.length],
      points: profile.algorithms[name][state.workload]
        .filter(
          (point) =>
            point.bytes >= state.minimum && point.bytes <= state.maximum,
        )
        .map((point) => {
          const [lower, upper] = intervalBounds(profile, state, point);
          return {
            ...point,
            cpu_ns: value(point, "cpu_ns"),
            gib_per_second: value(point, "gib_per_second"),
            raw: value(point, metricKey),
            value: value(point, metricKey),
            lower,
            upper,
          };
        }),
    }));
  const reference = new Map(
    (profile.algorithms[state.baseline]?.[state.workload] || []).map(
      (point) => [point.bytes, value(point, metricKey)],
    ),
  );
  const fastest = new Map();
  if (state.mode === "relative" || state.baseline === "fastest")
    for (const name of referenceNames)
      for (const point of profile.algorithms[name][state.workload]) {
        if (point.bytes < state.minimum || point.bytes > state.maximum)
          continue;
        const raw = value(point, metricKey),
          previous = fastest.get(point.bytes);
        if (
          Number.isFinite(raw) &&
          (!previous ||
            (state.metric === "cpu" ? raw < previous.raw : raw > previous.raw))
        )
          fastest.set(point.bytes, { point, name, raw });
      }
  const sources =
    state.baseline === "fastest"
      ? [...fastest.values()]
      : (profile.algorithms[state.baseline]?.[state.workload] || [])
          .filter(
            (point) =>
              point.bytes >= state.minimum && point.bytes <= state.maximum,
          )
          .map((point) => ({ point, name: state.baseline }));
  const referencePoints = sources
    .map(({ point, name, raw }) => {
      const [lower, upper] = intervalBounds(profile, state, point);
      const base = state.baseline === "fastest" ? raw : value(point, metricKey);
      return {
        ...point,
        cpu_ns: value(point, "cpu_ns"),
        gib_per_second: value(point, "gib_per_second"),
        raw: base,
        value: state.mode === "relative" ? 100 : base,
        source_algorithm: name,
        lower: state.mode === "relative" ? (100 * lower) / base : lower,
        upper: state.mode === "relative" ? (100 * upper) / base : upper,
      };
    })
    .sort((a, b) => a.bytes - b.bytes);
  const referenceCurve = {
    name: state.baseline,
    label: state.baseline === "fastest" ? fastestLabel(state) : state.baseline,
    color: "#64748b",
    reference: true,
    points: referencePoints,
    chartPoints: smoothPoints(referencePoints, state.smoothing),
  };
  const referenceBand = state.mode === "relative" ? referenceCurve : undefined;
  if (state.mode === "relative")
    for (const line of series)
      for (const point of line.points) {
        const base =
          state.baseline === "fastest"
            ? fastest.get(point.bytes)?.raw
            : reference.get(point.bytes);
        if (!(base > 0) || !Number.isFinite(point.raw))
          throw new Error(
            "The comparison requires positive matched measurements.",
          );
        point.value = (100 * point.raw) / base;
        point.lower = (100 * point.lower) / base;
        point.upper = (100 * point.upper) / base;
      }
  const rankings = series
    .filter((line) => line.points.length)
    .map((line) => ({
      name: line.name,
      bits: line.bits,
      mean: geometricMean(line.points.map((point) => point.value)),
      rawMean: geometricMean(line.points.map((point) => point.raw)),
      count: line.points.length,
    }))
    .sort((left, right) =>
      state.metric === "cpu" ? left.mean - right.mean : right.mean - left.mean,
    );
  for (const line of series)
    line.chartPoints = smoothPoints(line.points, state.smoothing);
  const unit = state.metric === "cpu" ? "CPU ns / hash" : "GiB / second";
  return bandFallback(
    {
      state,
      metadata: { ...data.algorithm_metadata, ...profile.algorithm_metadata },
      title: data.title,
      profile,
      series,
      referenceBand,
      referenceCurve,
      rankings,
      unit: state.mode === "absolute" ? unit : "%",
      yLabel:
        state.mode === "absolute"
          ? unit
          : `${state.metric === "cpu" ? "CPU time" : "Throughput"} / ${state.baseline === "fastest" ? fastestLabel(state).toLowerCase() : state.baseline} (%)`,
      xLabel:
        state.workload === "exact"
          ? "Key length (bytes)"
          : "Maximum key length (bytes)",
      direction:
        state.metric === "cpu"
          ? "Lower is less CPU time."
          : "Higher is more bytes per second.",
    },
    () =>
      buildView(
        data,
        { ...preferences, bands: "off", config_draw: "lines" },
        displayed,
      ),
  );
}

function configurationLabel(profile) {
  const [host, compiler = ""] = profile.label
    .split("/")
    .map((part) => part.trim());
  const target = (profile.architecture || "")
    .replace("apple-", "")
    .replace("x86-64-", "")
    .replace("compiler-default", "default");
  return [
    host,
    compiler.split(" ")[0],
    target === "recorded" ? "" : target,
    profile.optimization && profile.optimization !== "recorded"
      ? "-" + profile.optimization
      : "",
  ]
    .filter(Boolean)
    .join(" ");
}

function referenceEnvelope(bands, state) {
  if (!bands.length) return undefined;
  const valid = (point) =>
    Number.isFinite(point?.lower) &&
    Number.isFinite(point?.upper) &&
    (point.lower > 0 || confidenceMode(state));
  const combine = (key) => {
    const points = new Map();
    const include = (point) => {
      let envelope = points.get(point.bytes);
      if (!envelope) {
        envelope = { bytes: point.bytes, value: 100, contributors: 0 };
        points.set(point.bytes, envelope);
      }
      if (!valid(point)) return;
      envelope.lower = Math.min(envelope.lower ?? Infinity, point.lower);
      envelope.upper = Math.max(envelope.upper ?? -Infinity, point.upper);
      ++envelope.contributors;
    };
    for (const band of bands) for (const point of band[key]) include(point);
    const ordered = [...points.values()].sort((a, b) => a.bytes - b.bytes);
    if (key === "chartPoints") {
      const x = (value) =>
        state.x_scale === "linear" ? value : Math.log(value);
      for (const band of bands) {
        const samples = band.chartPoints;
        let index = 0;
        for (const point of ordered) {
          while (index < samples.length && samples[index].bytes < point.bytes)
            ++index;
          if (samples[index]?.bytes === point.bytes) continue;
          const before = samples[index - 1],
            after = samples[index];
          if (!valid(before) || !valid(after)) continue;
          const weight =
            (x(point.bytes) - x(before.bytes)) /
            (x(after.bytes) - x(before.bytes));
          const interpolate = (bound) => {
            const lower = before[bound],
              upper = after[bound];
            if (state.scale !== "log") return lower + weight * (upper - lower);
            // Clipped nonpositive CI endpoints must still enclose the segment.
            return lower > 0 && upper > 0
              ? Math.exp(
                  Math.log(lower) +
                    weight * (Math.log(upper) - Math.log(lower)),
                )
              : Math.min(lower, upper);
          };
          include({
            bytes: point.bytes,
            lower: interpolate("lower"),
            upper: interpolate("upper"),
          });
        }
      }
    }
    return ordered;
  };
  return {
    name: "reference:envelope",
    label: "Reference envelope across checked configurations",
    color: "#94a3b8",
    reference: true,
    envelope: true,
    points: combine("points"),
    // Enclose the actual displayed bands when their coordinate grids differ.
    chartPoints: combine("chartPoints"),
  };
}

export function buildConfigurationView(
  data,
  input,
  algorithm = input.chart_algorithm,
) {
  const preferences = normalizeState(data, input),
    state = chartPolicy(data, preferences),
    cohort = comparisonConfigs(data, state.profile);
  const selected = state.configs,
    excluded = [],
    referenceBands = [],
    referenceCurves = [],
    series = [];
  const eligible =
    state.selected.includes(algorithm) &&
    availableNames(data, state).includes(algorithm);
  let template;
  if (eligible)
    for (const id of selected) {
      const profile = data.profiles[id],
        choices = profile.sample_choices || data.sample_choices;
      if (profile.external_data || profile.deferred)
        throw new Error(
          "Selected configuration measurements are still loading.",
        );
      if (state.best && choices && !choices.map(String).includes(state.best)) {
        excluded.push({ id, reason: "Selected sample mean is unavailable" });
        continue;
      }
      // Override every coordinate so the focused O2/ISA selection cannot remap this capture.
      const local = buildView(
        data,
        {
          ...state,
          profile: id,
          architecture: profile.architecture,
          optimization: profile.optimization,
          measurement_set: profile.measurement_set,
        },
        [algorithm],
      );
      template ||= local;
      const referenceCurve = {
        ...local.referenceCurve,
        name: "reference:" + id,
        label:
          configurationLabel(profile) +
          " reference: " +
          local.referenceCurve.label,
        configuration: id,
      };
      referenceCurves.push(referenceCurve);
      const referenceBand = local.referenceBand && referenceCurve;
      if (referenceBand) referenceBands.push(referenceBand);
      const measured = local.series[0];
      if (!measured?.points.length) {
        excluded.push({ id, reason: "No measured sizes in this range" });
        continue;
      }
      series.push({
        ...measured,
        name: id,
        label: configurationLabel(profile),
        tooltip_label: profile.label,
        configuration: id,
        capture: profile,
        algorithm,
        color: COLORS[cohort.indexOf(id) % COLORS.length],
        referenceBand,
      });
    }
  template ||= buildView(data, {
    ...state,
    chart_algorithm: "none",
    view: "single",
    analysis: "single",
    selected: [],
  });
  const ranks = series
    .map((line) => ({
      name: line.name,
      label: line.label,
      bits: line.bits,
      mean: geometricMean(line.points.map((point) => point.value)),
      rawMean: geometricMean(line.points.map((point) => point.raw)),
      count: line.points.length,
    }))
    .sort((a, b) =>
      state.metric === "cpu" ? a.mean - b.mean : b.mean - a.mean,
    );
  const focus =
    series.find((line) => line.name === state.config_highlight) ||
    series.find((line) => line.name === state.profile) ||
    series[0];
  return bandFallback(
    {
      ...template,
      bandFallback: undefined,
      state: {
        ...state,
        highlight: state.config_highlight,
        bands: state.bands,
      },
      title: algorithm + " across configurations",
      profile: {
        ...template.profile,
        label: series.length + " checked configurations",
      },
      configAlgorithm: algorithm,
      pinnedAlgorithm: state.chart_algorithm,
      series,
      rankings: ranks,
      excluded,
      unavailable: !eligible,
      referenceBand: focus?.referenceBand,
      referenceBands,
      referenceCurves,
      referenceEnvelope: referenceEnvelope(referenceBands, state),
    },
    () =>
      buildConfigurationView(
        data,
        { ...preferences, bands: "off", config_draw: "lines" },
        algorithm,
      ),
  );
}

function csvRows(rows) {
  const cell = (value) =>
    /[",\n]/.test(String(value))
      ? `"${String(value).replaceAll('"', '""')}"`
      : String(value);
  return rows.map((row) => row.map(cell).join(",")).join("\n") + "\n";
}

function bandCsv(view, rows) {
  if (confidenceMode(view.state)) {
    rows[0].push("band_statistic", "interval_lower", "interval_upper");
    let index = 1;
    for (const line of view.series)
      for (const point of line.points)
        rows[index++].push(
          `confidence${view.state.confidence_level}`,
          Number.isFinite(point.lower) ? point.lower : "",
          Number.isFinite(point.upper) ? point.upper : "",
        );
  }
  return csvRows(rows);
}

export function csvText(view) {
  if (view.configAlgorithm) {
    const rows = [
      [
        "configuration",
        "configuration_label",
        "algorithm",
        "bits",
        "workload",
        "bytes",
        "cpu_ns",
        "gib_per_second",
        "displayed_value",
        "displayed_unit",
        "optimization",
        "averaged_samples",
        "total_samples",
        "architecture",
        "measurement_set",
        "revision",
        "measured",
      ],
    ];
    for (const line of view.series)
      for (const point of line.points) {
        const profile = line.capture;
        rows.push([
          line.name,
          profile.label,
          view.configAlgorithm,
          line.bits,
          view.state.workload,
          point.bytes,
          point.cpu_ns,
          point.gib_per_second,
          point.value,
          view.unit,
          profile.optimization || "recorded",
          view.state.best === "all"
            ? profile.aggregation?.repetitions
            : view.state.best || profile.aggregation?.kept || 3,
          profile.aggregation?.repetitions || 9,
          profile.architecture || "recorded",
          profile.measurement_set || "recorded",
          profile.revision,
          profile.measured,
        ]);
      }
    return bandCsv(view, rows);
  }
  const rows = [
    [
      "algorithm",
      "bits",
      "workload",
      "bytes",
      "cpu_ns",
      "gib_per_second",
      "displayed_value",
      "displayed_unit",
    ],
  ];
  if (view.state.best)
    rows[0].push("optimization", "averaged_samples", "total_samples");
  if (view.state.architecture) rows[0].push("architecture");
  if (view.state.measurement_set) rows[0].push("measurement_set");
  for (const line of view.series)
    for (const point of line.points) {
      const row = [
        line.name,
        line.bits,
        view.state.workload,
        point.bytes,
        point.cpu_ns,
        point.gib_per_second,
        point.value,
        view.unit,
      ];
      if (view.state.best)
        row.push(
          view.state.optimization,
          view.state.best === "all"
            ? view.profile.aggregation.repetitions
            : Number(view.state.best),
          view.profile.aggregation.repetitions,
        );
      if (view.state.architecture) row.push(view.state.architecture);
      if (view.state.measurement_set) row.push(view.state.measurement_set);
      rows.push(row);
    }
  return bandCsv(view, rows);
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

export function linearAxis(minimum, maximum, anchor = 0) {
  if (!Number.isFinite(minimum) || !Number.isFinite(maximum))
    throw new RangeError("axis bounds must be finite");
  if (maximum <= minimum) {
    const padding = Math.max(Math.abs(minimum) * 0.01, 0.01);
    minimum -= padding;
    maximum += padding;
  }
  const rough = (maximum - minimum) / 5;
  const power = 10 ** Math.floor(Math.log10(rough));
  const step =
    [1, 1.5, 2, 2.5, 5, 10].find(
      (multiple) => multiple * power >= rough * (1 - 1e-12),
    ) * power;
  const first = Math.floor((minimum - anchor) / step + 1e-10);
  const last = Math.ceil((maximum - anchor) / step - 1e-10);
  const clean = (value) => Number(value.toPrecision(12));
  const ticks = Array.from({ length: last - first + 1 }, (_, index) =>
    clean(anchor + (first + index) * step),
  );
  return { minimum: ticks[0], maximum: ticks.at(-1), step: clean(step), ticks };
}

function formatAxisTick(value, geometry, relative) {
  const decimals = geometry.tickStep
    ? Math.min(12, Math.max(0, 1 - Math.floor(Math.log10(geometry.tickStep))))
    : 12;
  return (
    Number(value).toLocaleString("en", { maximumFractionDigits: decimals }) +
    (relative ? "%" : "")
  );
}

export function chartGeometry(view) {
  if (!view.series.some((line) => line.chartPoints.length)) return null;
  let xMin = Infinity,
    xMax = -Infinity,
    low = Infinity,
    high = -Infinity,
    positiveLow = Infinity;
  const curves =
    view.configAlgorithm && view.state.config_draw !== "bands"
      ? [...view.series, ...view.referenceCurves]
      : view.series;
  for (const line of curves) {
    const ranged =
      !line.reference &&
      view.state.bands !== "off" &&
      (view.state.bands !== "reference" || line.name === view.state.baseline);
    for (const point of line.chartPoints) {
      if (point.value > 0) positiveLow = Math.min(positiveLow, point.value);
      xMin = Math.min(xMin, point.bytes);
      xMax = Math.max(xMax, point.bytes);
      const values =
        ranged &&
        Number.isFinite(point.lower) &&
        Number.isFinite(point.upper) &&
        (point.lower > 0 || confidenceMode(view.state))
          ? [point.value, point.lower, point.upper]
          : [point.value];
      low = Math.min(low, ...values);
      high = Math.max(high, ...values);
    }
  }
  if (xMin === Infinity) return null;
  const references = view.configAlgorithm
    ? [view.referenceEnvelope, ...view.referenceBands]
    : [view.referenceBand];
  if (view.state.bands === "reference" || view.state.bands === "focus")
    for (const reference of references || [])
      for (const point of reference?.chartPoints || [])
        if (
          point.bytes >= xMin &&
          point.bytes <= xMax &&
          (point.lower > 0 || confidenceMode(view.state)) &&
          Number.isFinite(point.lower) &&
          Number.isFinite(point.upper)
        ) {
          low = Math.min(low, point.lower);
          high = Math.max(high, point.upper);
        }
  const logarithmic =
    view.state.scale === "log" ||
    (view.state.scale === "auto" &&
      view.state.metric === "cpu" &&
      view.state.mode === "absolute" &&
      low > 0);
  const relative = view.state.mode === "relative";
  const lowerLimit =
    relative && view.state.relative_negative !== "auto"
      ? 100 - Number(view.state.relative_negative)
      : null;
  const upperLimit =
    relative && view.state.relative_positive !== "auto"
      ? 100 + Number(view.state.relative_positive)
      : null;
  const fixedLower = lowerLimit !== null && (!logarithmic || lowerLimit > 0);
  const positiveFloor = positiveLow * 0.1;
  let yMin = logarithmic
    ? low > 0
      ? low * 0.9
      : positiveFloor
    : Math.min(0, low * 1.05);
  let yMax = high * 1.05;
  if (relative) {
    const minimum = fixedLower ? lowerLimit : Math.min(low, 100);
    const maximum = upperLimit ?? Math.max(high, 100);
    const padding = maximum > minimum ? (maximum - minimum) * 0.05 : 1;
    yMin = fixedLower
      ? lowerLimit
      : minimum > 0
        ? Math.max(Number.MIN_VALUE * 10, minimum / 2, minimum - padding)
        : logarithmic
          ? positiveFloor
          : minimum - padding;
    yMax = upperLimit ?? maximum + padding;
  }
  let ticks;
  let tickStep;
  if (logarithmic) {
    const expanded = logTicks(yMin / 10, yMax * 10);
    if (!fixedLower) yMin = expanded.filter((value) => value <= yMin).at(-1);
    if (upperLimit === null) yMax = expanded.find((value) => value >= yMax);
    ticks = logTicks(yMin, yMax);
    if ((fixedLower || upperLimit !== null) && yMax / yMin < 10) {
      const axis = linearAxis(yMin, yMax, 100);
      ticks = axis.ticks.filter((value) => value >= yMin && value <= yMax);
      tickStep = axis.step;
    }
  } else {
    const axis = linearAxis(yMin, yMax, relative ? 100 : 0);
    if (!fixedLower) yMin = axis.minimum;
    if (upperLimit === null) yMax = axis.maximum;
    ticks = axis.ticks.filter((value) => value >= yMin && value <= yMax);
    tickStep = axis.step;
  }
  if (relative) {
    ticks.push(100);
    if (fixedLower) ticks.push(yMin);
    if (upperLimit !== null) ticks.push(yMax);
    ticks = [...new Set(ticks)].sort((a, b) => a - b);
  }
  const transform = (value) => (logarithmic ? Math.log10(value) : value);
  const xLogarithmic = view.state.x_scale !== "linear";
  const transformX = (value) => (xLogarithmic ? Math.log10(value) : value);
  // Keep drawing coordinates stable across JS engines; data and CSV retain the measurements.
  const pixel = (value) => Number(value.toFixed(3));
  const x = (value) =>
    pixel(
      76 +
        ((transformX(value) - transformX(xMin)) /
          (transformX(xMax) - transformX(xMin) || 1)) *
          728,
    );
  const candidates = xLogarithmic
    ? [1, 4, 16, 64, 256, 1024, 4096, 16384, 65536, 262144, 1048576]
    : linearAxis(xMin, xMax).ticks.filter(Number.isInteger);
  const xTicks = [
    ...new Set([
      xMin,
      ...candidates.filter(
        (value) =>
          value > xMin &&
          value < xMax &&
          x(value) - x(xMin) > 35 &&
          x(xMax) - x(value) > 35,
      ),
      xMax,
    ]),
  ];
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
    xLogarithmic,
    xTicks,
    tickStep,
    x,
    y: (value) =>
      pixel(
        470 -
          ((transform(value) - transform(yMin)) /
            (transform(yMax) - transform(yMin) || 1)) *
            406,
      ),
    ticks,
  };
}

export function hoveredAlgorithm(view, position, tolerance = 8) {
  const geometry = chartGeometry(view);
  if (
    !geometry ||
    position.x < geometry.left ||
    position.x > geometry.right ||
    position.y < geometry.top ||
    position.y > geometry.bottom
  )
    return null;
  let nearest = null;
  let distance = tolerance * tolerance;
  for (const line of view.series) {
    const points = line.chartPoints.map((point) => ({
      x: geometry.x(point.bytes),
      y: geometry.y(point.value),
    }));
    for (let index = 0; index < points.length; ++index) {
      const first = points[Math.max(0, index - 1)];
      const second = points[index];
      const dx = second.x - first.x;
      const dy = second.y - first.y;
      const length = dx * dx + dy * dy;
      const fraction = length
        ? Math.max(
            0,
            Math.min(
              1,
              ((position.x - first.x) * dx + (position.y - first.y) * dy) /
                length,
            ),
          )
        : 0;
      const offsetX = position.x - first.x - fraction * dx;
      const offsetY = position.y - first.y - fraction * dy;
      const squared = offsetX * offsetX + offsetY * offsetY;
      if (squared <= distance) {
        nearest = line.name;
        distance = squared;
      }
    }
  }
  return nearest;
}

export function chartOptionsText(view, highlight = view.state.highlight) {
  const state = view.state;
  if (view.configAlgorithm) {
    const missing = view.series.filter(
      (line) =>
        !line.points.some(
          (point) =>
            Number.isFinite(point.lower) && Number.isFinite(point.upper),
        ),
    ).length;
    return [
      view.bandFallback || "",
      confidenceMode(state) ? confidenceNote(state) : "",
      state.mode === "relative"
        ? `Each configuration uses ${state.baseline === "fastest" ? fastestLabel(state).toLowerCase() + " at each point" : state.baseline} from its own capture.${state.bands === "reference" || state.bands === "focus" ? " Faint gray reference shading encloses the smallest normalized lower bound and largest upper bound across checked configurations at each size. Hover or a saved configuration highlight overlays its matching reference band. The envelope describes configuration spread, not a pooled confidence interval." : ""}`
        : "Absolute values retain each configuration's recorded timings.",
      state.config_draw !== "bands"
        ? `Gray reference curves show ${state.baseline === "fastest" ? fastestLabel(state).toLowerCase() : state.baseline} for every checked capture.${state.mode === "relative" ? " They coincide at 100%; hover a configuration curve, band or legend, or save a configuration highlight to emphasize its reference." : " Configuration hover or selection emphasizes the matching reference timings."}`
        : "",
      state.smoothing !== "off"
        ? `${state.smoothing}-point chart smoothing; tooltips, rankings and CSV retain measured values.`
        : "",
      state.bands === "off"
        ? "Bands are off; enable them with Draw or Measurement range."
        : "",
      missing && state.config_draw !== "lines"
        ? `${missing} configurations have no recorded ${confidenceMode(state) ? "confidence intervals" : "ranges"}; their lines remain available.`
        : "",
      view.excluded.length
        ? `${view.excluded.length} configurations are excluded: ${view.excluded.map((item) => item.reason).join("; ")}.`
        : "",
      state.mode === "relative" &&
      (state.relative_positive !== "auto" || state.relative_negative !== "auto")
        ? "Relative display limits clip the plot only."
        : "",
      "Hover a configuration's curve, band or legend to emphasize it.",
    ]
      .filter(Boolean)
      .join(" ");
  }
  const bandNames = rangeSeries(view, highlight)
    .filter((line) =>
      line.points.some(
        (point) => Number.isFinite(point.lower) && Number.isFinite(point.upper),
      ),
    )
    .map((line) => line.label || line.name);
  return [
    view.bandFallback || "",
    confidenceMode(state) ? confidenceNote(state) : "",
    state.mode === "relative" &&
    (state.relative_positive !== "auto" || state.relative_negative !== "auto")
      ? `Relative plot limits: below ${state.relative_negative === "auto" ? "unrestricted" : state.relative_negative + "%"}, above ${state.relative_positive === "auto" ? "unrestricted" : state.relative_positive + "%"}. Curves and bands are clipped; tooltips, rankings and CSV retain all measurements.`
      : "",
    state.smoothing !== "off"
      ? `Chart only: centered ${state.smoothing}-point weighted average. Tooltips, rankings and CSV retain measured values.`
      : "",
    state.bands !== "off"
      ? bandNames.length
        ? `${confidenceMode(state) ? `${state.confidence_level}% confidence intervals for the all-repetition mean` : "Observed min–max over all repetitions"}: ${bandNames.join(", ")}. ${state.mode === "relative" ? "Bounds use the same reference mean as the curves. " : ""}${state.smoothing !== "off" ? "Bounds use the same smoothing. " : ""}${state.bands === "reference" ? "Axes include the reference range." : "Axes include all displayed ranges to keep hover stable."} ${confidenceMode(state) ? "Intervals describe means, not individual benchmark timings." : "Shading is not a confidence interval."}`
        : `No recorded ${confidenceMode(state) ? "confidence intervals" : "sample ranges"} for this band selection. Historical means alone cannot supply a range.`
      : "",
  ]
    .filter(Boolean)
    .join(" ");
}

export function renderRangeBands(
  view,
  highlight = view.state.highlight,
  geometry = chartGeometry(view),
) {
  if (!geometry) return "";
  const { x, y } = geometry;
  const lowerY = (value) =>
    y(geometry.logarithmic ? Math.max(value, geometry.yMin) : value);
  const fragments = [];
  for (const line of rangeSeries(view, highlight)) {
    const focused =
      highlight !== "none" &&
      (line.name === highlight || line.configuration === highlight);
    const opacity = view.configAlgorithm
      ? line.envelope
        ? 0.06
        : line.reference
          ? 0.18
          : highlight !== "none"
            ? focused
              ? 0.22
              : 0.035
            : 0.12
      : 0.18;
    const configuration = line.configuration
      ? ` data-configuration="${escapeHtml(line.configuration)}"`
      : "";
    const reference = line.reference
      ? ` data-reference-band=""${line.envelope ? ' data-reference-envelope=""' : ""}`
      : "";
    const segments = [];
    let segment = [];
    for (const point of line.chartPoints) {
      if (
        Number.isFinite(point.lower) &&
        Number.isFinite(point.upper) &&
        (point.lower > 0 || confidenceMode(view.state))
      ) {
        segment.push(point);
      } else if (segment.length) {
        segments.push(segment);
        segment = [];
      }
    }
    if (segment.length) segments.push(segment);
    for (const points of segments) {
      if (points.length === 1) {
        const point = points[0];
        fragments.push(
          `<rect data-band="${escapeHtml(line.name)}" data-band-statistic="${view.state.band_statistic}"${configuration}${reference} x="${x(point.bytes) - 2}" y="${y(point.upper)}" width="4" height="${lowerY(point.lower) - y(point.upper)}" fill="${line.color}" opacity="${opacity}"/>`,
        );
      } else {
        const outline = [
          ...points.map((point) => `${x(point.bytes)},${y(point.upper)}`),
          ...points
            .toReversed()
            .map((point) => `${x(point.bytes)},${lowerY(point.lower)}`),
        ];
        fragments.push(
          `<polygon data-band="${escapeHtml(line.name)}" data-band-statistic="${view.state.band_statistic}"${configuration}${reference} points="${outline.join(" ")}" fill="${line.color}" opacity="${opacity}"/>`,
        );
      }
    }
  }
  return fragments.join("\n");
}

function renderReferenceCurves(view, geometry) {
  if (!view.configAlgorithm || view.state.config_draw === "bands") return "";
  const { x, y } = geometry;
  const curve = (line) =>
    `<g data-reference-curve="${escapeHtml(line.configuration)}"><title>${escapeHtml(line.label)}</title><polyline points="${line.chartPoints.map((point) => `${x(point.bytes)},${y(point.value)}`).join(" ")}"/>${line.chartPoints.length === 1 ? `<circle cx="${x(line.chartPoints[0].bytes)}" cy="${y(line.chartPoints[0].value)}" r="3" fill="currentColor"/>` : ""}</g>`;
  const focus = view.state.highlight;
  return `<g data-reference-curves="${escapeHtml(view.state.baseline)}" pointer-events="none" clip-path="url(#plot-clip)" fill="none"><g data-reference-background="" stroke="#94a3b8" color="#94a3b8" stroke-width="1.2" opacity="0.45">${view.referenceCurves
    .filter((line) => line.configuration !== focus)
    .map(curve)
    .join(
      "",
    )}</g><g data-reference-foreground="" stroke="#475569" color="#475569" stroke-width="3">${view.referenceCurves
    .filter((line) => line.configuration === focus)
    .map(curve)
    .join("")}</g></g>`;
}

function highlightHoveredSeries(svg, name, view) {
  if (!svg) return;
  const lines = [...svg.querySelectorAll("[data-series]")];
  const active = lines.find((line) => line.dataset.series === name);
  const hovered = active ? name : null;
  if ((svg.dataset.hoveredAlgorithm || null) === hovered) return;
  svg.dataset.hoveredAlgorithm = hovered || "";
  const referenceLayer = svg.querySelector("[data-reference-curves]");
  if (referenceLayer) {
    const focus = hovered || view.state.highlight;
    const background = referenceLayer.querySelector(
      "[data-reference-background]",
    );
    const foreground = referenceLayer.querySelector(
      "[data-reference-foreground]",
    );
    for (const curve of referenceLayer.querySelectorAll(
      "[data-reference-curve]",
    ))
      (curve.dataset.referenceCurve === focus ? foreground : background).append(
        curve,
      );
  }
  if (
    view.state.bands === "highlight" ||
    view.state.bands === "focus" ||
    (view.configAlgorithm && view.state.bands === "reference")
  ) {
    const focus = hovered || view.state.highlight;
    svg.querySelector("[data-range-layer]").innerHTML = renderRangeBands(
      view,
      focus,
    );
  }
  svg.ownerDocument.getElementById("chart-options-note").textContent =
    chartOptionsText(view, hovered || view.state.highlight);
  svg.classList.toggle("has-hover", Boolean(active));
  for (const line of lines) line.classList.toggle("hovered", line === active);
  for (const legend of svg.querySelectorAll("[data-highlight]"))
    legend.classList.toggle("hovered", legend.dataset.highlight === hovered);
  if (active) {
    active.parentElement.append(active);
  } else if (lines.length) {
    lines.sort(
      (a, b) => Number(a.dataset.seriesOrder) - Number(b.dataset.seriesOrder),
    );
    lines[0].parentElement.append(...lines);
  }
}

export function renderSvg(view) {
  const geometry = chartGeometry(view);
  if (!geometry) return "";
  const bands = rangeSeries(view);
  const hasRanges = bands.some((line) =>
    line.chartPoints.some(
      (point) => Number.isFinite(point.lower) && Number.isFinite(point.upper),
    ),
  );
  const hasEnvelope = bands.some(
    (line) =>
      line.envelope &&
      line.chartPoints.some(
        (point) => Number.isFinite(point.lower) && Number.isFinite(point.upper),
      ),
  );
  const policy = view.profile.aggregation;
  const rounds = view.configAlgorithm
    ? "per-configuration captures"
    : policy
      ? `${policy.repetitions} randomized samples`
      : "nine rounds";
  const kept = view.state.best || policy?.kept;
  const statistic = view.configAlgorithm
    ? `Recorded sample policies are retained in CSV.${view.state.config_draw !== "bands" ? " Gray curves: reference per capture." : ""}${hasEnvelope ? " Gray shading: reference envelope and matching capture." : ""}`
    : policy
      ? kept === "all"
        ? `CPU and throughput: mean of all ${policy.repetitions} samples.`
        : `CPU: mean fastest ${kept}/${policy.repetitions}; throughput: mean highest ${kept}/${policy.repetitions}.`
      : "CPU: mean fastest 3; throughput: mean highest 3.";
  const { x, y, left, right, top, bottom, width, height } = geometry;
  const svg = [
    `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${width} ${height}" width="${width}" height="${height}" font-family="system-ui,sans-serif" role="img" aria-label="${escapeHtml(view.yLabel)}">`,
    `<rect width="${width}" height="${height}" fill="white"/>`,
    `<defs><clipPath id="plot-clip"><rect x="${left}" y="${top}" width="${right - left}" height="${bottom - top}"/></clipPath></defs>`,
    `<text x="500" y="23" text-anchor="middle" font-size="14" font-weight="650" fill="#18263a">${escapeHtml(view.title || "Fambo comparisons")} / ${escapeHtml(view.profile.label)}</text>`,
    `<text x="500" y="44" text-anchor="middle" font-size="11" fill="#607087">${escapeHtml(view.direction)} ${escapeHtml(view.state.workload)} workload; ${rounds}.${view.state.smoothing === "off" ? "" : ` ${view.state.smoothing}-point weighted smoothing.`}${hasRanges ? ` Shading: ${confidenceMode(view.state) ? `${view.state.confidence_level}% ${hasEnvelope ? "mean intervals" : "confidence interval for mean"}` : `${view.state.smoothing === "off" ? "observed" : "smoothed observed"} min–max`}${hasEnvelope ? "; reference envelope" : ""}.` : ""}</text>`,
  ];
  if (hasEnvelope)
    svg.push(
      "<desc>Faint gray encloses the normalized reference bounds across checked configurations at each size. Darker gray shows the matching highlighted capture. The envelope describes configuration spread, not a pooled confidence interval.</desc>",
    );
  for (const tick of geometry.ticks) {
    svg.push(
      `<line x1="${left}" y1="${y(tick)}" x2="${right}" y2="${y(tick)}" stroke="#e7ecf4"/>`,
      `<text x="${left - 8}" y="${y(tick) + 4}" text-anchor="end" font-size="10" fill="#607087">${formatAxisTick(tick, geometry, view.state.mode === "relative")}</text>`,
    );
  }
  for (const tick of geometry.xTicks) {
    svg.push(
      `<line x1="${x(tick)}" y1="${top}" x2="${x(tick)}" y2="${bottom}" stroke="#f0f3f8"/>`,
      `<text x="${x(tick)}" y="${bottom + 20}" text-anchor="middle" font-size="10" fill="#607087">${Number(tick).toLocaleString("en")}</text>`,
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
  svg.push(
    `<g data-range-layer="" pointer-events="${view.configAlgorithm ? "visiblePainted" : "none"}" clip-path="url(#plot-clip)">`,
  );
  svg.push(renderRangeBands(view, view.state.highlight, geometry));
  svg.push("</g>");
  svg.push(renderReferenceCurves(view, geometry));
  svg.push('<g data-series-layer="" clip-path="url(#plot-clip)">');
  for (const [order, line] of ordered.entries()) {
    const selected = line.name === view.state.highlight,
      muted = view.state.highlight !== "none" && !selected;
    svg.push(
      `<g data-series="${escapeHtml(line.name)}"${line.configuration ? ` data-configuration="${escapeHtml(line.configuration)}"` : ""} data-series-order="${order}" style="--series-color:${line.color}">`,
    );
    if (view.state.config_draw !== "bands")
      svg.push(
        `<polyline data-algorithm="${escapeHtml(line.name)}" points="${line.chartPoints.map((point) => `${x(point.bytes)},${y(point.value)}`).join(" ")}" fill="none" stroke="${muted ? "#94a3b8" : line.color}" opacity="${muted ? 0.3 : 1}" stroke-width="${selected ? 3.5 : 1.6}"/>`,
      );
    if (line.points.length === 1 && view.state.config_draw !== "bands")
      svg.push(
        `<circle cx="${x(line.points[0].bytes)}" cy="${y(line.chartPoints[0].value)}" r="3" fill="${line.color}"/>`,
      );
    svg.push("</g>");
  }
  svg.push("</g>");
  view.series.forEach((line, index) =>
    svg.push(
      `<g data-highlight="${escapeHtml(line.name)}" role="button" tabindex="0" aria-label="Highlight ${view.configAlgorithm ? "configuration " : ""}${escapeHtml(line.label || line.name)}" aria-pressed="${line.name === view.state.highlight}" style="cursor:pointer;--series-color:${line.color}"><rect x="818" y="${65 + index * 21}" width="174" height="20" fill="transparent"/><line x1="825" y1="${75 + index * 21}" x2="841" y2="${75 + index * 21}" stroke="${line.color}" stroke-width="${line.name === view.state.highlight ? 3.5 : 1.6}"/><text x="847" y="${79 + index * 21}" font-size="11" font-weight="${line.name === view.state.highlight ? 700 : 400}" fill="${line.name === view.state.highlight ? line.color : "#607087"}">${escapeHtml(line.label || line.name)}</text><title>${escapeHtml(line.tooltip_label || line.label || line.name)}</title></g>`,
    ),
  );
  svg.push(
    `<text x="440" y="514" text-anchor="middle" font-size="11" fill="#18263a">${escapeHtml(view.xLabel)} / ${geometry.xLogarithmic ? "logarithmic" : "linear"} scale</text>`,
    `<text x="17" y="267" transform="rotate(-90 17 267)" text-anchor="middle" font-size="11" fill="#18263a">${escapeHtml(view.yLabel)} / ${geometry.logarithmic ? "logarithmic" : "linear"} scale</text>`,
    `<text x="76" y="535" font-size="9" fill="#607087">${escapeHtml(view.profile.revision.slice(0, 12))} / ${statistic}</text>`,
    "</svg>",
  );
  return svg.join("\n");
}

export function completeViewerHref(data, state, href) {
  const current = new URL(href);
  const local =
    current.protocol === "file:" ||
    ["127.0.0.1", "localhost", "[::1]"].includes(current.hostname);
  const target =
    local && data.local_complete_viewer_path
      ? new URL(data.local_complete_viewer_path, current)
      : current.pathname.includes("/site/tag/") && data.complete_viewer_path
        ? new URL(data.complete_viewer_path, current)
        : new URL("https://mboworks.github.io/mbo/hash/");
  const profile = data.complete_profile_map?.[state.profile];
  if (profile)
    target.hash = encodeState({
      ...state,
      profile,
      configs: state.configs.map((id) => data.complete_profile_map[id] || id),
      config_highlight:
        data.complete_profile_map[state.config_highlight] ||
        state.config_highlight,
    });
  return target.href;
}

export function profileViewerHref(data, state, href) {
  if (!data.profiles[state.profile].deferred) return null;
  const route = data.profile_routes?.[state.profile];
  if (!route)
    throw new Error("No viewer contains the selected architecture profile.");
  const target = new URL(route, href);
  target.hash = encodeState(state);
  return target.href;
}

export async function loadProfileMeasurements(data, id, href, transport) {
  const profile = data.profiles[id];
  if (!profile?.external_data) return;
  if (profile.loading) return profile.loading;
  const loadScript =
    transport ||
    ((file) =>
      new Promise((resolve, reject) => {
        const script = document.createElement("script");
        script.src = new URL(file, href).href;
        script.onload = () => {
          script.remove();
          resolve();
        };
        script.onerror = () => {
          script.remove();
          reject(new Error(`Missing measurement file: ${file}`));
        };
        document.head.append(script);
      }));
  const pending = (async () => {
    const algorithms = {};
    const expected = new Set(Object.keys(profile.algorithms));
    for (const part of profile.external_data) {
      if (
        !/^(?:[a-zA-Z0-9_.-]+\/)*measurements-[a-f0-9]{64}\.data\.js$/.test(
          part.file,
        )
      )
        throw new Error("Invalid measurement file name.");
      await loadScript(part.file);
      const payload = globalThis.MBO_HASH_CHUNKS?.[part.key];
      if (typeof payload !== "string")
        throw new Error("Measurement file has no payload.");
      const decoded = await decodePayload(payload, "gzip-base64");
      const loaded = decoded.profiles?.[part.profile || id];
      if (
        !loaded ||
        (!part.profile &&
          (loaded.measurement_set !== profile.measurement_set ||
            loaded.architecture !== profile.architecture ||
            loaded.optimization !== profile.optimization))
      )
        throw new Error(
          "Measurement file does not match the selected profile.",
        );
      for (const [name, points] of Object.entries(loaded.algorithms)) {
        if (!expected.delete(name))
          throw new Error("Duplicate or unexpected measured algorithm.");
        algorithms[name] = points;
      }
      delete globalThis.MBO_HASH_CHUNKS[part.key];
    }
    if (expected.size) throw new Error("Measurement files omit algorithms.");
    profile.algorithms = algorithms;
    delete profile.external_data;
  })();
  profile.loading = pending;
  try {
    await pending;
  } finally {
    delete profile.loading;
  }
}

function stateKey(text) {
  let value = 2166136261;
  for (let index = 0; index < text.length; ++index)
    value = Math.imul(value ^ text.charCodeAt(index), 16777619);
  return (value >>> 0).toString(36);
}

function stateDictionary(data) {
  return stateKey(
    JSON.stringify([data.algorithms, Object.keys(data.profiles)]),
  );
}

export function encodeSavedUi(data, state, ui = {}) {
  const profiles = Object.keys(data.profiles);
  const compact = {
    ...state,
    selected: state.selected.map((name) => data.algorithms.indexOf(name)),
    configs: state.configs.map((name) => profiles.indexOf(name)),
  };
  if (state.comparison_minimum === "min") delete compact.comparison_minimum;
  if (state.comparison_maximum === "max") delete compact.comparison_maximum;
  if (state.x_scale === "log") delete compact.x_scale;
  if (state.rank_top === "custom") delete compact.rank_top;
  if (state.rank_source === "all") delete compact.rank_source;
  if (
    !state.rank_pool.length ||
    JSON.stringify(state.rank_pool) === JSON.stringify(state.selected)
  )
    delete compact.rank_pool;
  else
    compact.rank_pool = state.rank_pool.map((name) =>
      data.algorithms.indexOf(name),
    );
  delete compact.chart_algorithm;
  delete compact.config_draw;
  delete compact.config_highlight;
  const chart =
    state.chart_algorithm !== "none" ||
    state.config_draw !== "both" ||
    state.config_highlight !== "none"
      ? [
          data.algorithms.indexOf(state.chart_algorithm),
          ["lines", "bands", "both"].indexOf(state.config_draw),
          profiles.indexOf(state.config_highlight),
        ]
      : undefined;
  const bytes = new TextEncoder().encode(
    JSON.stringify({
      chart,
      version: 1,
      dictionary: stateDictionary(data),
      state: compact,
      ui,
    }),
  );
  return btoa(String.fromCharCode(...bytes));
}

export function decodeSavedUi(data, value) {
  try {
    const saved = JSON.parse(
      new TextDecoder("utf-8", { fatal: true }).decode(
        Uint8Array.from(atob(value), (letter) => letter.charCodeAt(0)),
      ),
    );
    if (saved.version !== 1 || saved.dictionary !== stateDictionary(data))
      return null;
    const profiles = Object.keys(data.profiles);
    for (const [key, names] of [
      ["selected", data.algorithms],
      ["configs", profiles],
      ...(saved.state.rank_pool === undefined
        ? []
        : [["rank_pool", data.algorithms]]),
    ]) {
      if (
        !Array.isArray(saved.state[key]) ||
        !saved.state[key].every(
          (index) =>
            Number.isInteger(index) && index >= 0 && index < names.length,
        )
      )
        return null;
      saved.state[key] = saved.state[key].map((index) => names[index]);
    }
    if (saved.chart) {
      const [algorithm, draw, highlight] = saved.chart;
      if (
        !Array.isArray(saved.chart) ||
        saved.chart.length !== 3 ||
        !saved.chart.every(Number.isInteger) ||
        algorithm < -1 ||
        algorithm >= data.algorithms.length ||
        draw < 0 ||
        draw > 2 ||
        highlight < -1 ||
        highlight >= profiles.length
      )
        return null;
      Object.assign(saved.state, {
        chart_algorithm: data.algorithms[algorithm] || "none",
        config_draw: ["lines", "bands", "both"][draw],
        config_highlight: profiles[highlight] || "none",
      });
    }
    const ui = saved.ui || {};
    if (typeof ui !== "object" || Array.isArray(ui)) return null;
    ui.details = Array.isArray(ui.details)
      ? ui.details.filter((id) => typeof id === "string")
      : [];
    ui.breakdown = typeof ui.breakdown === "string" ? ui.breakdown : undefined;
    return { state: normalizeState(data, saved.state), ui };
  } catch {
    return null;
  }
}

function readSavedUi(data, key) {
  try {
    const cookie = document.cookie
      .split(";")
      .map((part) => part.trim())
      .find((part) => part.startsWith(key + "="));
    if (cookie) {
      const saved = decodeSavedUi(
        data,
        decodeURIComponent(cookie.slice(key.length + 1)),
      );
      if (saved) return saved;
    }
  } catch {
    /* File URLs may not expose cookies. */
  }
  try {
    return decodeSavedUi(data, localStorage.getItem(key));
  } catch {
    return null;
  }
}

function startVisualizer(data) {
  const element = (id) => document.getElementById(id);
  const viewToolbar = document.querySelector(".view-toolbar");
  new ResizeObserver(() =>
    document.documentElement.style.setProperty(
      "--view-toolbar-height",
      `${viewToolbar.getBoundingClientRect().height}px`,
    ),
  ).observe(viewToolbar);
  for (const id of ["minimum", "maximum"]) {
    element(id).max = String(data.maximum_bytes || 4096);
  }
  if (data.title) {
    document.title = data.title;
    document.querySelector("h1").textContent = data.title;
  }
  element("dataset-scope").textContent =
    data.scope_note ||
    "Compare hash algorithms measured together in each machine and compiler profile.";
  element("all-algorithms").hidden = !data.complete_profile_map;
  element("quality-note").textContent = data.quality_note || "";
  const fields = [
    "profile",
    "bits",
    "quality",
    "starlark",
    "streaming",
    "constexpr",
    "license",
    "notice",
    "seeded",
    "metric",
    "mode",
    "workload",
    "baseline",
    "highlight",
    "minimum",
    "maximum",
    "scale",
    "x_scale",
    "relative_positive",
    "relative_negative",
    "smoothing",
    "bands",
    "band_statistic",
    "confidence_level",
    "config_draw",
  ];
  const hasOptimization = Object.values(data.profiles).some(
    (profile) => profile.optimization,
  );
  if (element("optimization-control"))
    element("optimization-control").hidden = !hasOptimization;
  if (hasOptimization) fields.push("optimization");
  const hasArchitecture = Object.values(data.profiles).some(
    (profile) => profile.architecture,
  );
  if (element("architecture-control"))
    element("architecture-control").hidden = !hasArchitecture;
  if (hasArchitecture) fields.push("architecture");
  const hasMeasurementSet = Object.values(data.profiles).some(
    (profile) => profile.measurement_set,
  );
  if (element("measurement-set-control"))
    element("measurement-set-control").hidden = !hasMeasurementSet;
  if (hasMeasurementSet) fields.push("measurement_set");
  if (element("best-control"))
    element("best-control").hidden = !data.sample_choices;
  element("comparison-best-control").hidden = !data.sample_choices;
  if (data.sample_choices) fields.push("best");
  const options = (select, entries) =>
    select.replaceChildren(
      ...entries.map(([value, label]) => {
        const option = document.createElement("option");
        option.value = value;
        option.textContent = label;
        return option;
      }),
    );
  if (data.profile_groups) {
    element("profile").replaceChildren();
    for (const group of data.profile_groups) {
      const optgroup = document.createElement("optgroup");
      optgroup.label = group.label;
      for (const name of group.profiles) {
        const option = document.createElement("option");
        option.value = name;
        option.textContent =
          data.profiles[name].selector_label || data.profiles[name].label;
        optgroup.append(option);
      }
      element("profile").append(optgroup);
    }
  } else {
    options(
      element("profile"),
      Object.entries(data.profiles).map(([id, profile]) => [
        id,
        profile.selector_label || profile.label,
      ]),
    );
  }
  options(element("license"), [
    ["any", "Any"],
    ...[
      ...new Set(
        Object.values(data.algorithm_metadata || {})
          .map((meta) => meta.license)
          .filter(Boolean),
      ),
    ]
      .sort()
      .map((license) => [license, license]),
    ["unknown", "Unknown"],
  ]);
  for (const [id, label] of Object.entries(data.button_labels || {})) {
    const button = document.querySelector(`[data-group="${id}"]`);
    if (button) button.textContent = label;
  }
  for (const button of document.querySelectorAll("[data-group]")) {
    const preset = data.selection_groups?.[button.dataset.group];
    if (preset && data.algorithms.every((name) => preset.includes(name)))
      button.hidden = true;
  }
  const renderGroups = (names) => {
    element("algorithms").replaceChildren();
    for (const group of data.groups) {
      const members = group.algorithms.filter((name) => names.includes(name));
      if (!members.length) continue;
      const fieldset = document.createElement("fieldset"),
        legend = document.createElement("legend");
      const choices = document.createElement("div");
      choices.className = "choices";
      if (members.length > 3) fieldset.className = "wide";
      const groupLabel = document.createElement("label"),
        groupToggle = document.createElement("input");
      groupLabel.className = "group-toggle";
      groupToggle.type = "checkbox";
      groupToggle.name = "algorithm-group";
      groupToggle.dataset.groupToggle = group.id || group.label;
      groupToggle.setAttribute("aria-label", `Toggle ${group.label}`);
      const selectedCount = members.filter((name) =>
        state.selected.includes(name),
      ).length;
      groupToggle.checked = selectedCount === members.length;
      groupToggle.indeterminate =
        selectedCount > 0 && selectedCount < members.length;
      groupLabel.classList.toggle("partial", groupToggle.indeterminate);
      groupToggle.addEventListener("change", (event) => {
        event.stopPropagation();
        update({
          ...state,
          rank_top: "custom",
          selected: groupToggle.checked
            ? [...new Set([...state.selected, ...members])]
            : state.selected.filter((name) => !members.includes(name)),
        });
      });
      groupLabel.append(groupToggle, document.createTextNode(group.label));
      legend.append(groupLabel);
      fieldset.append(legend, choices);
      for (const name of members) {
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
  };
  const storageKey = "mbo_hash_viewer_" + stateKey(location.pathname);
  const savedUi = readSavedUi(data, storageKey);
  let state = location.hash
      ? decodeState(data, location.hash)
      : savedUi?.state || normalizeState(data, {}),
    view,
    comparison;
  let updateNumber = 0;
  let restoredUi =
    savedUi && encodeState(savedUi.state) === encodeState(state)
      ? savedUi.ui
      : null;
  let restoreState = encodeState(state);
  let persistenceReady = false,
    currentBreakdown,
    saveTimer;
  const scrollElements = () => [
    ...document.querySelectorAll(
      "#chart, #controls-content, #comparison-content, #configurations, .table-scroll",
    ),
    // Append panel scroll areas to preserve indices in older saved UI states.
    element("controls-panel"),
    element("comparison-panel"),
  ];
  const persistUi = () => {
    if (!persistenceReady) return;
    const value = encodeSavedUi(data, state, {
      details: [...document.querySelectorAll("details[id][open]")].map(
        (item) => item.id,
      ),
      breakdown: currentBreakdown,
      scroll: {
        window: [scrollX, scrollY],
        elements: scrollElements().map((item) => [
          item.scrollLeft,
          item.scrollTop,
        ]),
      },
    });
    try {
      localStorage.setItem(storageKey, value);
    } catch {
      /* Storage can be disabled. */
    }
    try {
      const path = `; Path=${location.pathname}; SameSite=Lax${location.protocol === "https:" ? "; Secure" : ""}`;
      document.cookie =
        value.length < 3600
          ? `${storageKey}=${encodeURIComponent(value)}; Max-Age=31536000${path}`
          : `${storageKey}=; Max-Age=0${path}`;
    } catch {
      /* Direct files use the browser-storage fallback. */
    }
  };
  const finishUiRestore = () => {
    if (persistenceReady) {
      persistUi();
      return;
    }
    if (restoredUi) {
      if (restoredUi.breakdown) renderBreakdown(restoredUi.breakdown);
      for (const item of document.querySelectorAll("details[id]"))
        item.open = (restoredUi.details || []).includes(item.id);
    }
    requestAnimationFrame(() => {
      const scroll = restoredUi?.scroll;
      if (
        Array.isArray(scroll?.window) &&
        scroll.window.length === 2 &&
        scroll.window.every(Number.isFinite)
      )
        window.scrollTo(...scroll.window);
      scrollElements().forEach((item, index) => {
        const position = scroll?.elements?.[index];
        if (
          Array.isArray(position) &&
          position.length === 2 &&
          position.every(Number.isFinite)
        )
          item.scrollTo(...position);
      });
      restoredUi = null;
      persistenceReady = true;
      persistUi();
    });
  };
  const queueSaveUi = () => {
    if (!persistenceReady) return;
    clearTimeout(saveTimer);
    saveTimer = setTimeout(persistUi, 150);
  };
  document.addEventListener("toggle", queueSaveUi, true);
  document.addEventListener("scroll", queueSaveUi, {
    capture: true,
    passive: true,
  });
  window.addEventListener("pagehide", persistUi);
  const loadQueue = [];
  let activeLoads = 0;
  const drainLoads = () => {
    while (activeLoads < 2 && loadQueue.length) {
      const task = loadQueue.shift();
      if (task.number !== updateNumber) {
        task.resolve();
        continue;
      }
      ++activeLoads;
      loadProfileMeasurements(data, task.id, location.href)
        .then(task.resolve, task.reject)
        .finally(() => {
          --activeLoads;
          drainLoads();
        });
    }
  };
  const loadConfiguration = (id, number) =>
    new Promise((resolve, reject) => {
      loadQueue.push({ id, number, resolve, reject });
      drainLoads();
    });
  const tooltip = element("tooltip");
  const changeText = (value) => `${value >= 0 ? "+" : ""}${value.toFixed(2)}%`;
  const statCell = (stats) =>
    !stats.points
      ? "&ndash;<small>No measurements</small>"
      : `<strong class="${stats.change > 0 ? "gain" : stats.change < 0 ? "loss" : ""}">${changeText(stats.change)}</strong><small title="${stats.wins} of ${stats.points} measurement points won">${stats.win_percent.toFixed(1)}% points</small><small>${stats.config_wins}/${stats.configurations} configs</small>`;
  const renderBreakdown = (name) => {
    const row = comparison?.rows.find((row) => row.name === name);
    currentBreakdown = row ? name : undefined;
    element("configuration-breakdown").hidden = !row;
    if (!row) return;
    element("configuration-breakdown").open = true;
    element("breakdown-title").textContent =
      `${name} · configuration breakdown`;
    element("breakdown-table").tBodies[0].innerHTML = comparison.configs
      .map(
        (id, index) =>
          `<tr><th scope="row">${escapeHtml(data.profiles[id].label)}</th>${[
            "exact",
            "web",
            "short",
          ]
            .map((workload) => {
              const point = row.workloads[workload].profiles[index];
              if (!point.points)
                return "<td>&ndash;<small>No measurements in range</small></td>";
              const change =
                100 *
                (state.metric === "cpu" ? 1 - point.ratio : point.ratio - 1);
              return `<td>${changeText(change)}<small>${point.wins}/${point.points} points</small></td>`;
            })
            .join("")}</tr>`,
      )
      .join("");
    persistUi();
  };
  const renderPanels = () => {
    const workspace = document.querySelector(".workspace");
    for (const [side, name, content, label] of [
      ["left", "controls-panel", "controls-content", "controls"],
      ["right", "comparison-panel", "comparison-content", "comparison"],
    ]) {
      const closed = state[`${side}_panel`] === "closed";
      const button = element(`toggle-${side}-panel`);
      workspace.classList.toggle(`${side}-closed`, closed);
      element(name).classList.toggle("is-collapsed", closed);
      element(content).hidden = closed;
      button.setAttribute("aria-expanded", String(!closed));
      button.title = `${closed ? "Expand" : "Collapse"} ${label} panel`;
      button.setAttribute("aria-label", button.title);
    }
    const showChart =
      configurationChartActive(state) ||
      state.analysis === "single" ||
      state.show_chart === "yes";
    workspace.classList.toggle("table-mode", !showChart);
    document.querySelector(".results").hidden = !showChart;
  };
  let comparisonRangeTimer, pendingComparisonRange;
  const renderComparisonRange = (input = state) => {
    const range = comparisonByteRange(data, input);
    for (const [end, value] of [
      ["minimum", range.minimum],
      ["maximum", range.maximum],
    ]) {
      const number = element("comparison-" + end),
        slider = element("comparison-" + end + "-slider");
      number.min = range.absoluteMinimum;
      number.max = range.absoluteMaximum;
      number.value = value;
      slider.min = 0;
      slider.max = range.sizes.length - 1;
      slider.disabled = range.sizes.length < 2;
      slider.value =
        end === "minimum"
          ? Math.max(
              0,
              range.sizes.findIndex((bytes) => bytes >= value),
            )
          : Math.max(
              0,
              range.sizes.findLastIndex((bytes) => bytes <= value),
            );
      slider.setAttribute(
        "aria-valuetext",
        value.toLocaleString("en") + " bytes",
      );
    }
    element("comparison-byte-summary").textContent =
      range.minimum.toLocaleString("en") +
      "–" +
      range.maximum.toLocaleString("en") +
      " B";
  };
  const renderConfigurations = () => {
    renderComparisonRange();
    const cohort = comparisonConfigs(data, state.profile);
    element("configuration-controls").hidden = !matrixAnalysis(state);
    element("config-count").textContent =
      `${state.configs.length} / ${cohort.length} configurations`;
    element("configurations").replaceChildren();
    const groups = Map.groupBy(
      cohort,
      (id) => data.profiles[id].profile_family || id,
    );
    for (const [family, members] of groups) {
      const fieldset = document.createElement("fieldset"),
        legend = document.createElement("legend"),
        label = document.createElement("label"),
        toggle = document.createElement("input");
      const title =
        data.profiles[family]?.selector_label ||
        data.profiles[family]?.label ||
        family;
      const selected = members.filter((id) =>
        state.configs.includes(id),
      ).length;
      toggle.type = "checkbox";
      toggle.name = "configuration-group";
      toggle.setAttribute("aria-label", `Toggle configurations: ${title}`);
      toggle.checked = selected === members.length;
      toggle.indeterminate = selected > 0 && selected < members.length;
      label.className = "group-toggle";
      label.classList.toggle("partial", toggle.indeterminate);
      toggle.addEventListener("change", () =>
        update({
          ...state,
          configs: toggle.checked
            ? [...new Set([...state.configs, ...members])]
            : state.configs.filter((id) => !members.includes(id)),
        }),
      );
      label.append(toggle, document.createTextNode(title));
      legend.append(label);
      fieldset.append(legend);
      for (const id of members) {
        const profile = data.profiles[id],
          label = document.createElement("label"),
          checkbox = document.createElement("input");
        checkbox.type = "checkbox";
        checkbox.name = "configuration";
        checkbox.value = id;
        checkbox.checked = state.configs.includes(id);
        label.title = profile.label;
        label.append(
          checkbox,
          document.createTextNode(
            profile.architecture
              ? `${profile.architecture}${profile.optimization ? " / -" + profile.optimization : ""}`
              : profile.label,
          ),
        );
        checkbox.addEventListener("change", () =>
          update({
            ...state,
            configs: checkbox.checked
              ? [...state.configs, id]
              : state.configs.filter((config) => config !== id),
          }),
        );
        fieldset.append(label);
      }
      element("configurations").append(fieldset);
    }
    element("show-chart").checked = state.show_chart === "yes";
    element("table-sort").value = state.table_sort;
    const rank = element("table-rank");
    rank.value = state.table_rank;
    rank.disabled = state.table_sort === "name";
    for (const option of rank.options)
      option.disabled =
        option.value !== "metric" && state.baseline === "fastest";
    options(element("rank-top"), [
      ["custom", "Custom selection"],
      ...Array.from({ length: 20 }, (_, i) => [
        String(i + 1),
        "Top " + (i + 1),
      ]),
      ["all", "All candidates"],
    ]);
    element("rank-top").value = state.rank_top;
    element("rank-source").value = state.rank_source;
    rank.options[0].textContent =
      state.metric === "cpu" ? "CPU improvement" : "Throughput gain";
    renderPanels();
    const configChart = configurationChartActive(state);
    element("configuration-chart-controls").hidden = !configChart;
    element("back-to-algorithms").textContent =
      state.analysis === "matrix"
        ? "Back to workload table"
        : "Back to algorithm chart";
    element("show-chart").closest("label").hidden = configChart;
    for (const [id, visible] of [
      ["profile-control", true],
      ["architecture-control", hasArchitecture],
      ["optimization-control", hasOptimization],
      ["highlight-control", true],
    ])
      element(id).hidden = configChart || !visible;
    options(element("config_highlight"), [
      ["none", "None: show all colors"],
      ...state.configs.map((id) => [id, configurationLabel(data.profiles[id])]),
    ]);
    element("config_highlight").value = state.config_highlight;
    element("config_draw").value = state.config_draw;
    element("analysis").querySelector('option[value="matrix"]').textContent =
      state.show_chart === "yes"
        ? "Workload table + focused chart"
        : "Workload comparison table";
    element("analysis").value = state.view;
    element("pinned-algorithm-control").hidden = !configChart;
    const algorithms = availableNames(data, state).filter((name) =>
      state.selected.includes(name),
    );
    options(element("chart_algorithm"), [
      ["none", "Choose an algorithm"],
      ...algorithms.map((name) => [name, name]),
      ...(state.chart_algorithm !== "none" &&
      !algorithms.includes(state.chart_algorithm)
        ? [[state.chart_algorithm, state.chart_algorithm + " (unavailable)"]]
        : []),
    ]);
    element("chart_algorithm").value = state.chart_algorithm;
    element("bands").querySelector('option[value="focus"]').textContent =
      configChart ? "All configurations + reference" : "Both";
    element("view-description").textContent = configChart
      ? "One algorithm; one curve per checked configuration. Hover table rows to preview another algorithm."
      : state.view === "matrix"
        ? "Rank algorithms across checked configurations. Enable the focused chart to inspect one configuration."
        : "Compare selected algorithms on the machine, CPU target and optimization chosen below.";
    element("chart-focus").hidden = configChart || state.analysis !== "matrix";
    element("chart-focus").textContent =
      `Focused chart only: ${data.profiles[state.profile].label}. The table compares the checked configurations.`;
  };
  const chartCache = new Map();
  let previewAlgorithm = null,
    pendingLegendFocus = null,
    selectionNotice = "";
  const comparisonSelection = (algorithm = state.chart_algorithm) => {
    for (const row of element("comparison-table").querySelectorAll(
      "tr[data-algorithm]",
    )) {
      const selected = row.dataset.algorithm === algorithm;
      row.classList.toggle("selected", selected);
      row
        .querySelector("[data-chart-algorithm]")
        .setAttribute("aria-pressed", String(selected));
    }
  };
  const previewHighlight = (name) => {
    const active = view?.series.some((line) => line.name === name)
      ? name
      : null;
    highlightHoveredSeries(element("chart").querySelector("svg"), active, view);
    const config = Boolean(view?.configAlgorithm),
      saved = config ? state.config_highlight : state.highlight,
      control = element(config ? "config_highlight" : "highlight"),
      note = element(
        config ? "configuration-highlight-preview" : "highlight-preview",
      );
    control.value = active || saved;
    note.hidden = !active || active === saved;
    note.textContent = note.hidden ? "" : `Preview; saved highlight: ${saved}`;
  };
  const paintChart = (nextView) => {
    view = nextView;
    element("chart").hidden = false;
    element("ranking").closest("section").hidden = false;
    const count = view.series[0]?.points.length || 0;
    element("message").textContent = view.configAlgorithm
      ? !state.configs.length
        ? "Choose at least one configuration."
        : view.unavailable
          ? state.chart_algorithm === "none"
            ? "Choose an algorithm above or select algorithms in the left panel."
            : "The pinned algorithm is not selected or does not match the current filters."
          : !count
            ? "No matched measurements in the selected range."
            : ""
      : !availableNames(data, state).length
        ? "No measured algorithms match these filters."
        : !view.series.length
          ? "Select at least one algorithm."
          : !count
            ? "No measured sizes fall in this range."
            : "";
    if (view.bandFallback) element("message").textContent = view.bandFallback;
    if (selectionNotice)
      element("message").textContent +=
        (element("message").textContent ? " " : "") + selectionNotice;
    element("chart").innerHTML = renderSvg(view);
    element("chart-options-note").textContent = chartOptionsText(view);
    element("export-svg").disabled = !count;
    element("export-csv").disabled = !count;
    element("direction").textContent =
      view.direction +
      (state.mode === "relative"
        ? state.baseline === "fastest"
          ? ` 100% is ${fastestLabel(state).toLowerCase()} at each point.`
          : ` 100% is ${state.baseline}.`
        : "");
    if (view.configAlgorithm)
      element("chart_algorithm").value = view.configAlgorithm;
    const algorithmPreview = element("algorithm-preview");
    algorithmPreview.hidden =
      !view.configAlgorithm || view.configAlgorithm === state.chart_algorithm;
    algorithmPreview.textContent = algorithmPreview.hidden
      ? ""
      : `Preview; saved algorithm: ${state.chart_algorithm}`;
    comparisonSelection(view.configAlgorithm || state.chart_algorithm);
    previewHighlight(null);
    for (const field of ["smoothing", "config_draw", "bands"]) {
      if (view.state[field] !== undefined)
        element(field).value =
          view.bandFallback && ["config_draw", "bands"].includes(field)
            ? state[field]
            : view.state[field];
      if (field === "smoothing")
        element(field).disabled = confidenceMode(view.state);
    }
    element("config_draw").querySelector('option[value="bands"]').textContent =
      view.bandFallback ? "Bands (showing lines)" : "Bands";
    if (pendingLegendFocus) {
      const legend = [
        ...element("chart").querySelectorAll("[data-highlight]"),
      ].find((item) => item.dataset.highlight === pendingLegendFocus);
      pendingLegendFocus = null;
      legend?.focus({ preventScroll: true });
    }
    element("configuration-chart-title").textContent = view.configAlgorithm
      ? `${view.configAlgorithm} · ${view.series.length} configurations${view.configAlgorithm !== state.chart_algorithm ? " (preview; pinned: " + state.chart_algorithm + ")" : ""}`
      : "";
    if (view.configAlgorithm) {
      element("provenance").textContent =
        `${view.configAlgorithm} / ${view.series.length} checked configurations / per-capture measurements`;
      element("measurement-protocol").textContent =
        "Each configuration retains its recorded sample policy. Relative values use the reference from the same capture. CSV includes per-configuration revision, date, target and optimization.";
      element("source").textContent =
        "Capture revisions and dates are retained per configuration in the chart CSV and comparison report.";
    }
    tooltip.hidden = true;
    const headers = [
      view.configAlgorithm ? "Configuration" : "Algorithm",
      "Bits",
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
      if (row.name === view.state.highlight) tr.className = "selected";
      const label = document.createElement("td"),
        button = document.createElement("button");
      button.type = "button";
      button.textContent = row.label || row.name;
      button.setAttribute("aria-label", `Highlight ${row.name}`);
      button.addEventListener("click", () =>
        update({
          ...state,
          [view.configAlgorithm ? "config_highlight" : "highlight"]: row.name,
        }),
      );
      label.append(button);
      tr.append(label);
      const delta = 100 * (row.mean / view.rankings[0].mean - 1);
      for (const value of [
        String(row.bits),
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
  };
  const paintConfigurationChart = (algorithm = state.chart_algorithm) => {
    if (!configurationChartActive(state)) return;
    let next = chartCache.get(algorithm);
    if (!next) {
      next = buildConfigurationView(data, state, algorithm);
      chartCache.set(algorithm, next);
      if (chartCache.size > 3) {
        const oldest = [...chartCache.keys()].find(
          (name) => name !== state.chart_algorithm && name !== algorithm,
        );
        if (oldest) chartCache.delete(oldest);
      }
    }
    paintChart(next);
  };
  const updateComparison = async (number) => {
    comparison = undefined;
    element("comparison-table").tBodies[0].replaceChildren();
    element("configuration-breakdown").hidden = true;
    element("export-comparison").disabled = true;
    const requested = state;
    const configs = matrixAnalysis(state) ? state.configs : [state.profile];
    const matching = availableNames(data, state);
    const hidden = state.selected.filter((name) => !matching.includes(name));
    const renderBasis = (range) => {
      element("comparison-basis").textContent =
        `${configs.length} configuration${configs.length === 1 ? "" : "s"} · ${state.baseline === "fastest" ? fastestLabel(state).toLowerCase() + " at each point" : "reference: " + state.baseline} · ${state.metric === "cpu" ? "CPU reduction" : "throughput gain"} (+ is better) · Comparison ${range.minimum.toLocaleString("en")}–${range.maximum.toLocaleString("en")} B (all workloads) · ${state.best ? "average " + (state.best === "all" ? "all samples" : "best " + state.best) : "recorded mean"}.`;
      if (state.baseline === "fastest")
        element("comparison-basis").textContent +=
          " Choose a named reference to rank by point or configuration wins. No candidate can beat Fastest.";
      if (data.numeric_precision)
        element("comparison-basis").textContent +=
          " Compact means use at most five significant digits, capped at four decimal places. Rounded ties are not wins.";
    };
    renderBasis(comparisonByteRange(data, state));
    try {
      let completed = 0,
        next = 0;
      const pending = configs.filter((id) => data.profiles[id].external_data);
      const worker = async () => {
        while (next < pending.length && number === updateNumber) {
          const id = pending[next++];
          element("comparison-status").textContent =
            `Loading configurations: ${completed}/${pending.length}…`;
          await loadConfiguration(id, number);
          ++completed;
        }
      };
      await Promise.all([worker(), worker()]);
      if (number !== updateNumber) return;
      renderComparisonRange();
      if (configurationChartActive(state)) paintConfigurationChart();
      comparison = preparedRanking || buildComparison(data, requested);
      renderBasis(comparison.range);
      if (rankedSelectionActive(state)) {
        const selected = data.algorithms.filter((name) =>
          comparison.rows.some((row) => row.name === name),
        );
        const pinChanged =
          state.chart_algorithm !== "none" &&
          !selected.includes(state.chart_algorithm);
        const pin = pinChanged
          ? comparison.rows[0]?.name || "none"
          : state.chart_algorithm;
        if (
          pinChanged ||
          JSON.stringify(selected) !== JSON.stringify(state.selected)
        ) {
          update(
            { ...requested, selected, chart_algorithm: pin },
            comparison,
            pinChanged
              ? `Ranked selection moved Algorithm from ${state.chart_algorithm} to ${pin}.`
              : selectionNotice,
          );
          return;
        }
        if (!configurationChartActive(state))
          paintChart(buildView(data, state));
      }
      element("rank-selection-note").textContent = rankedSelectionActive(state)
        ? `${comparison.rows.length} of ${comparison.candidate_count} matching candidates selected by ${state.table_sort === "name" ? "algorithm name" : (rankingWorkload(state) === "overall" ? "Overall" : rankingWorkload(state)) + " / " + (state.table_rank === "points" ? "point wins" : state.table_rank === "configs" ? "configuration wins" : state.metric === "cpu" ? "CPU improvement" : "throughput gain")}. Increasing the count restores candidates. Fastest uses the same candidate pool. Manual algorithm/group changes return to Custom selection.`
        : "Top 1–20 selects algorithms using the current ranking. Filters apply to every candidate; use Checked algorithms to restrict the pool before ranking.";
      const messages = [];
      if (!configs.length) messages.push("Choose at least one configuration.");
      else if (!comparison.rows.length)
        messages.push(
          comparison.empty_range
            ? "No matched measurements for the ranking workload in the comparison byte range."
            : "No selected algorithms have complete matched measurements in the comparison byte range.",
        );
      if (hidden.length)
        messages.push(
          `${hidden.length} selected entries are hidden by filters or lack coverage across the chosen configurations.`,
        );
      if (comparison.excluded.length)
        messages.push(
          `Excluded unmatched measurements: ${comparison.excluded.join(", ")}.`,
        );
      element("comparison-status").textContent = messages.join(" ");
      element("comparison-table").tBodies[0].innerHTML = comparison.rows
        .map(
          (row) =>
            `<tr data-algorithm="${escapeHtml(row.name)}"${row.name === state.chart_algorithm ? ' class="selected"' : ""}><th scope="row"><button class="select-algorithm" type="button" data-chart-algorithm="${escapeHtml(row.name)}" aria-label="Select ${escapeHtml(row.name)} across configurations" aria-pressed="${row.name === state.chart_algorithm}" title="Select across configurations">${escapeHtml(row.name)}</button><button class="algorithm-breakdown" type="button" data-breakdown="${escapeHtml(row.name)}" aria-label="Configuration breakdown for ${escapeHtml(row.name)}" title="Configuration breakdown"><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M3 3h14v14H3zM3 8h14M8 3v14M3 12h14"/></svg></button></th><td><strong class="${row.change > 0 ? "gain" : row.change < 0 ? "loss" : ""}">${changeText(row.change)}</strong><small title="Equal-weight mean of the Exact, Web and Short point-win percentages">${row.overall_win_percent.toFixed(1)}% avg points</small><small>${row.overall_config_wins}/${row.overall_configurations} configs</small></td>${["exact", "web", "short"].map((workload) => `<td>${statCell(row.workloads[workload])}</td>`).join("")}</tr>`,
        )
        .join("");
      comparisonSelection(view?.configAlgorithm || state.chart_algorithm);
      element("export-comparison").disabled = !comparison.rows.length;
    } catch (error) {
      if (number === updateNumber)
        element("comparison-status").textContent = error.message;
    } finally {
      if (number === updateNumber) finishUiRestore();
    }
  };
  let preparedRanking;
  const update = (input, ranking = null, notice = "") => {
    selectionNotice = notice;
    clearTimeout(comparisonRangeTimer);
    pendingComparisonRange = null;
    const number = ++updateNumber;
    state = normalizeState(data, input);
    preparedRanking = ranking;
    chartCache.clear();
    previewAlgorithm = null;
    if (restoredUi && encodeState(state) !== restoreState) restoredUi = null;
    currentBreakdown = undefined;
    renderConfigurations();
    comparison = undefined;
    element("configuration-breakdown").hidden = true;
    element("comparison-basis").textContent = "";
    element("comparison-table").tBodies[0].replaceChildren();
    element("comparison-status").textContent = "Loading comparison…";
    element("export-comparison").disabled = true;
    const route = profileViewerHref(data, state, location.href);
    if (route) {
      location.assign(route);
      return;
    }
    if (data.profiles[state.profile].external_data) {
      const requested = state;
      element("controls").inert = true;
      element("algorithms").inert = true;
      element("chart").hidden = true;
      element("ranking").closest("section").hidden = true;
      element("export-svg").disabled = true;
      element("export-csv").disabled = true;
      element("message").textContent = "Loading the selected measurements…";
      loadConfiguration(state.profile, number)
        .then(() => {
          if (number === updateNumber)
            update({
              ...requested,
              left_panel: state.left_panel,
              right_panel: state.right_panel,
            });
        })
        .catch((error) => {
          if (number !== updateNumber) return;
          element("controls").inert = false;
          element("algorithms").inert = false;
          element("message").textContent =
            `${error.message} Keep the viewer and its measurement files together.`;
          element("comparison-status").textContent =
            element("message").textContent;
        });
      return;
    }
    element("controls").inert = false;
    element("algorithms").inert = false;
    element("chart").hidden = false;
    element("ranking").closest("section").hidden = false;
    view = buildView(data, state);
    const names = availableNames(data, state);
    renderGroups(names);
    options(element("baseline"), [
      ["fastest", "Fastest"],
      ...names.map((name) => [name, name]),
    ]);
    options(element("highlight"), [
      ["none", "None: show all colors"],
      ...view.series.map((line) => [line.name, line.name]),
    ]);
    if (hasOptimization)
      options(
        element("optimization"),
        [
          ...new Set(
            Object.values(data.profiles)
              .filter(
                (profile) =>
                  profile.profile_family === view.profile.profile_family &&
                  (!hasMeasurementSet ||
                    profile.measurement_set === state.measurement_set) &&
                  (!hasArchitecture ||
                    profile.architecture === state.architecture),
              )
              .map((profile) => profile.optimization),
          ),
        ].map((optimization) => [
          optimization,
          data.optimization_labels?.[optimization] || `-${optimization}`,
        ]),
      );
    if (hasArchitecture)
      options(
        element("architecture"),
        [
          ...new Set(
            Object.values(data.profiles)
              .filter(
                (profile) =>
                  profile.profile_family === view.profile.profile_family &&
                  (!hasMeasurementSet ||
                    profile.measurement_set === state.measurement_set),
              )
              .map((profile) => profile.architecture),
          ),
        ].map((architecture) => [
          architecture,
          data.architecture_labels?.[architecture] || architecture,
        ]),
      );
    if (hasMeasurementSet)
      options(
        element("measurement_set"),
        [
          ...new Set(
            Object.values(data.profiles)
              .filter(
                (profile) =>
                  profile.profile_family === view.profile.profile_family,
              )
              .map((profile) => profile.measurement_set),
          ),
        ].map((id) => [id, data.measurement_sets[id].label]),
      );
    if (data.sample_choices)
      options(
        element("best"),
        (view.profile.sample_choices || data.sample_choices).map((count) => [
          String(count),
          count === "all"
            ? `All ${view.profile.aggregation.repetitions}`
            : `Best ${count} of ${view.profile.aggregation.repetitions}`,
        ]),
      );
    options(
      element("comparison-best"),
      [...element("best").options].map((option) => [
        option.value,
        option.textContent,
      ]),
    );
    element("comparison-best").value = state.best || "";
    for (const id of ["best-policy", "comparison-best-policy"])
      element(id).hidden = !confidenceMode(state);
    for (const field of fields) {
      const control = element(field);
      control.value =
        field === "profile"
          ? view.profile.profile_family || state.profile
          : confidenceMode(state) && field === "smoothing"
            ? view.state[field]
            : state[field];
      if (field === "smoothing") control.disabled = confidenceMode(state);
      if (control.selectedOptions)
        control.title = control.selectedOptions[0]?.textContent || "";
    }
    element("confidence-level-control").hidden =
      state.band_statistic !== "confidence";
    for (const id of ["best", "comparison-best", "smoothing"])
      element(id).title = confidenceMode(state)
        ? id === "smoothing"
          ? "Confidence charts use all 11 repetitions without smoothing. This preference returns when confidence bands are off."
          : "Average used for workload comparisons. Confidence charts always use all 11 repetitions."
        : element(id).selectedOptions[0]?.textContent || "";
    element("relative-positive-control").hidden = state.mode !== "relative";
    element("relative-negative-control").hidden = state.mode !== "relative";
    const confidenceAvailable = (
      matrixAnalysis(state) ? state.configs : [state.profile]
    ).some(
      (id) => data.profiles[id].confidence_interval?.degrees_of_freedom === 10,
    );
    const confidenceOption = element("band_statistic").querySelector(
      'option[value="confidence"]',
    );
    confidenceOption.disabled = !confidenceAvailable;
    confidenceOption.textContent = confidenceAvailable
      ? "Confidence interval (mean)"
      : "Confidence interval (not recorded)";
    element("baseline").disabled = false;
    for (const checkbox of element("algorithms").querySelectorAll(
      'input[name="algorithm"]',
    ))
      checkbox.checked = state.selected.includes(checkbox.value);
    if (configurationChartActive(state) || rankedSelectionActive(state)) {
      element("chart").hidden = true;
      element("ranking").closest("section").hidden = true;
      element("message").textContent = "Loading checked configurations…";
      element("export-svg").disabled = true;
      element("export-csv").disabled = true;
    } else paintChart(view);
    element("provenance").textContent =
      `${view.profile.label} / ${names.length} matching algorithms / ${Object.keys(view.profile.algorithms).length} measured / ${view.profile.aggregation ? view.profile.aggregation.repetitions + " randomized samples" : "nine rounds"}`;
    const measurementNote = element("measurement-note");
    if (measurementNote) {
      measurementNote.hidden = !hasMeasurementSet;
      measurementNote.textContent = hasMeasurementSet
        ? data.measurement_sets[state.measurement_set].description
        : "";
    }
    const protocol = element("measurement-protocol");
    if (protocol) {
      const policy = view.profile.aggregation || { repetitions: 9, kept: 3 };
      const kept = view.state.best || policy.kept;
      const average =
        kept === "all"
          ? `CPU and throughput use the mean of all ${policy.repetitions}.`
          : `CPU uses the mean fastest ${kept}, throughput the mean highest ${kept}.`;
      protocol.textContent = `${policy.repetitions} randomized samples per case; ${average} All raw samples are retained. Algorithms within a profile share the executable and input generator.`;
    }
    element("source").textContent =
      `Measured ${view.profile.measured.slice(0, 10)} from revision ${view.profile.revision.slice(0, 12)}. Captures and source hashes are retained in the comparison report.`;
    element("all-algorithms").href = completeViewerHref(
      data,
      state,
      location.href,
    );
    updateComparison(number);
    const details = element("algorithm-details");
    const metadataProfile = matrixAnalysis(state)
      ? state.configs[0] || state.profile
      : state.profile;
    element("metadata-scope").textContent =
      `Metadata shown for ${data.profiles[metadataProfile].label}. Comparison filters must match every checked configuration.`;
    const detailRows = state.selected
      .filter((name) => names.includes(name))
      .map((name) => {
        const meta =
          data.profiles[metadataProfile].algorithm_metadata?.[name] ||
          data.algorithm_metadata?.[name] ||
          {};
        const cells = [
          name,
          algorithmBits(data, name, metadataProfile),
          meta.quality_label || "Unknown",
          ...["starlark", "streaming", "constexpr"].map((field) =>
            meta[field] === true
              ? meta[field + "_note"] || "Yes"
              : meta[field] === false
                ? "No"
                : "Unknown",
          ),
          meta.license || "Unknown",
          meta.notice_required === true
            ? "Required"
            : meta.notice_required === false
              ? "None additional"
              : "Unknown",
          meta.seeded || "Unknown",
        ];
        return `<tr>${cells.map((value) => `<td>${escapeHtml(value)}</td>`).join("")}</tr>`;
      });
    details.querySelector("tbody").innerHTML = detailRows.join("");
    tooltip.hidden = true;
    history.replaceState(null, "", `#${encodeState(state)}`);
    persistUi();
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
    const next = {
      ...state,
      ...Object.fromEntries(
        fields
          .filter((field) => !element(field).disabled)
          .map((field) => [
            field,
            field === "highlight" && event.target.id !== "highlight"
              ? state.highlight
              : element(field).value,
          ]),
      ),
      selected: [
        ...state.selected.filter(
          (name) => !availableNames(data, state).includes(name),
        ),
        ...[
          ...element("algorithms").querySelectorAll(
            'input[name="algorithm"]:checked',
          ),
        ].map((input) => input.value),
      ],
    };
    if (
      view?.bandFallback &&
      !["config_draw", "bands"].includes(event.target.id)
    ) {
      next.config_draw = state.config_draw;
      next.bands = state.bands;
    }
    if (event.target.closest("#algorithms")) next.rank_top = "custom";
    if (event.target.id === "config_draw") {
      next.bands =
        next.config_draw === "lines"
          ? "off"
          : state.bands === "off"
            ? "focus"
            : state.bands;
    } else if (event.target.id === "bands") {
      next.config_draw =
        next.bands === "off"
          ? "lines"
          : state.config_draw === "lines"
            ? "both"
            : state.config_draw;
    }
    if (event.target.id === "profile") {
      const previousMaximum =
        data.profiles[state.profile].maximum_bytes || 4096;
      if (state.maximum === previousMaximum) {
        next.maximum = data.profiles[next.profile].maximum_bytes || 4096;
      }
    }
    if (event.target.id === "bits") {
      const normalized = normalizeState(data, next);
      const names = availableNames(data, normalized);
      if (!normalized.selected.some((name) => names.includes(name))) {
        next.selected = [...new Set([...normalized.selected, ...names])];
      }
    }
    update(next);
  };
  element("controls").addEventListener("change", readControls);
  element("controls").addEventListener("submit", readControls);
  element("algorithms").addEventListener("change", readControls);
  for (const side of ["left", "right"])
    element(`toggle-${side}-panel`).addEventListener("click", () => {
      const opening = state[`${side}_panel`] === "closed";
      if (side === "right" && state.view === "matrix") {
        update({
          ...state,
          right_panel: opening ? "open" : "closed",
          show_chart:
            opening && state.folded_table === "yes" ? "no" : state.show_chart,
          folded_table: "no",
        });
      } else {
        state = { ...state, [`${side}_panel`]: opening ? "open" : "closed" };
        renderPanels();
        history.replaceState(null, "", `#${encodeState(state)}`);
        persistUi();
      }
    });
  element("configs-all").addEventListener("click", () =>
    update({ ...state, configs: comparisonConfigs(data, state.profile) }),
  );
  element("configs-none").addEventListener("click", () =>
    update({ ...state, configs: [] }),
  );
  element("show-chart").addEventListener("change", () =>
    update({
      ...state,
      show_chart: element("show-chart").checked ? "yes" : "no",
    }),
  );
  const applyComparisonRange = () => {
    clearTimeout(comparisonRangeTimer);
    if (!pendingComparisonRange) return;
    const next = pendingComparisonRange;
    pendingComparisonRange = null;
    update({ ...state, ...next });
  };
  for (const end of ["minimum", "maximum"]) {
    const adjust = (value) => {
      const range = comparisonByteRange(data, {
        ...state,
        ...pendingComparisonRange,
      });
      if (!Number.isFinite(value)) return;
      value = Math.max(
        range.absoluteMinimum,
        Math.min(range.absoluteMaximum, Math.round(value)),
      );
      const minimum =
        end === "minimum" ? value : Math.min(range.minimum, value);
      const maximum =
        end === "maximum" ? value : Math.max(range.maximum, value);
      pendingComparisonRange = {
        comparison_minimum: minimum === range.absoluteMinimum ? "min" : minimum,
        comparison_maximum: maximum === range.absoluteMaximum ? "max" : maximum,
      };
      renderComparisonRange({ ...state, ...pendingComparisonRange });
      element("comparison-status").textContent =
        "Updating comparison byte range…";
      element("export-comparison").disabled = true;
    };
    const slider = element("comparison-" + end + "-slider");
    slider.addEventListener("input", () => {
      const range = comparisonByteRange(data, state);
      adjust(range.sizes[Number(slider.value)]);
      clearTimeout(comparisonRangeTimer);
      comparisonRangeTimer = setTimeout(applyComparisonRange, 120);
    });
    slider.addEventListener("change", applyComparisonRange);
    element("comparison-" + end).addEventListener("change", (event) => {
      if (event.target.value === "") {
        renderComparisonRange();
        return;
      }
      adjust(Number(event.target.value));
      applyComparisonRange();
    });
  }
  element("comparison-full-range").addEventListener("click", () =>
    update({ ...state, comparison_minimum: "min", comparison_maximum: "max" }),
  );
  element("table-sort").addEventListener("change", () =>
    update({ ...state, table_sort: element("table-sort").value }),
  );
  element("table-rank").addEventListener("change", () =>
    update({ ...state, table_rank: element("table-rank").value }),
  );
  element("rank-top").addEventListener("change", () =>
    update({
      ...state,
      rank_top: element("rank-top").value,
      rank_pool:
        state.rank_source === "selected"
          ? rankedSelectionActive(state)
            ? state.rank_pool
            : state.selected
          : [],
    }),
  );
  element("rank-source").addEventListener("change", () =>
    update({
      ...state,
      rank_source: element("rank-source").value,
      rank_pool: state.selected,
    }),
  );
  element("comparison-best").addEventListener("change", () =>
    update({ ...state, best: element("comparison-best").value }),
  );
  element("analysis").addEventListener("change", () =>
    update(changeView(data, state, element("analysis").value)),
  );
  element("chart_algorithm").addEventListener("change", () =>
    update({ ...state, chart_algorithm: element("chart_algorithm").value }),
  );
  element("back-to-algorithms").addEventListener("click", () =>
    update(changeView(data, state, state.analysis)),
  );
  for (const field of ["config_highlight"])
    element(field).addEventListener("change", () =>
      update({ ...state, [field]: element(field).value }),
    );
  const comparisonHover = (row) => {
    for (const item of element("comparison-table").querySelectorAll(
      "tr[data-algorithm]",
    ))
      item.classList.toggle("hovered", item === row);
    if (configurationChartActive(state)) {
      const algorithm = row?.dataset.algorithm || state.chart_algorithm;
      if (
        algorithm !== previewAlgorithm &&
        !state.configs.some((id) => data.profiles[id].external_data)
      ) {
        previewAlgorithm = algorithm;
        paintConfigurationChart(algorithm);
      }
    } else previewHighlight(row?.dataset.algorithm || null);
  };
  element("comparison-table").addEventListener("pointerover", (event) =>
    comparisonHover(event.target.closest("tr[data-algorithm]")),
  );
  element("comparison-table").addEventListener("pointerleave", () =>
    comparisonHover(null),
  );
  element("comparison-table").addEventListener("pointercancel", () =>
    comparisonHover(null),
  );
  element("comparison-table").addEventListener("focusin", (event) =>
    comparisonHover(event.target.closest("tr[data-algorithm]")),
  );
  element("comparison-table").addEventListener("focusout", (event) => {
    const legend = event.relatedTarget?.closest?.("[data-highlight]");
    if (
      legend &&
      configurationChartActive(state) &&
      view.configAlgorithm !== state.chart_algorithm
    )
      pendingLegendFocus = legend.dataset.highlight;
    comparisonHover(event.relatedTarget?.closest?.("tr[data-algorithm]"));
  });
  element("comparison-table").addEventListener("click", (event) => {
    const chart = event.target.closest("[data-chart-algorithm]");
    if (chart) {
      update({
        ...state,
        view: "configurations",
        chart_algorithm: chart.dataset.chartAlgorithm,
      });
      return;
    }
    const button = event.target.closest("[data-breakdown]");
    if (button) renderBreakdown(button.dataset.breakdown);
  });
  for (const button of document.querySelectorAll("[data-group]"))
    button.addEventListener("click", () => {
      const group = button.dataset.group;
      const names = availableNames(data, state);
      const configured = data.selection_groups?.[group];
      const selected =
        group === "none"
          ? []
          : [
              ...state.selected.filter((name) => !names.includes(name)),
              ...names.filter(
                (name) =>
                  group === "all" ||
                  (configured
                    ? configured.includes(name)
                    : (group === "tembo" &&
                        (name === "fambo" || name.startsWith("tembo_"))) ||
                      (group === "references" && !name.startsWith("tembo_"))),
              ),
            ];
      update({ ...state, rank_top: "custom", selected });
    });
  element("reset").addEventListener("click", () => {
    clearTimeout(saveTimer);
    const defaults = normalizeState(data, {});
    restoreState = encodeState(defaults);
    restoredUi = {
      details: [],
      scroll: { window: [0, 0], elements: scrollElements().map(() => [0, 0]) },
    };
    for (const item of document.querySelectorAll("details[id]"))
      item.open = false;
    currentBreakdown = undefined;
    persistenceReady = false;
    update(defaults);
  });
  const selectLegend = (legend, keyboard = false) => {
    if (!legend) return;
    if (keyboard) pendingLegendFocus = legend.dataset.highlight;
    update({
      ...state,
      [view.configAlgorithm ? "config_highlight" : "highlight"]:
        legend.dataset.highlight,
    });
  };
  element("chart").addEventListener("click", (event) =>
    selectLegend(event.target.closest("[data-highlight]")),
  );
  element("chart").addEventListener("keydown", (event) => {
    const legend = event.target.closest("[data-highlight]");
    if (legend && ["Enter", " "].includes(event.key)) {
      event.preventDefault();
      selectLegend(legend, true);
    }
  });
  element("chart").addEventListener("focusin", (event) =>
    previewHighlight(
      event.target.closest("[data-highlight]")?.dataset.highlight || null,
    ),
  );
  element("chart").addEventListener("focusout", (event) =>
    previewHighlight(
      event.relatedTarget?.closest?.("[data-highlight]")?.dataset.highlight ||
        null,
    ),
  );
  element("chart").addEventListener("pointermove", (event) => {
    const svg = element("chart").querySelector("svg"),
      geometry = chartGeometry(view);
    if (!svg || !geometry) return;
    const box = svg.getBoundingClientRect();
    const position = {
      x: ((event.clientX - box.left) / box.width) * geometry.width,
      y: ((event.clientY - box.top) / box.height) * geometry.height,
    };
    const legend = event.target.closest("[data-highlight]");
    previewHighlight(
      legend?.dataset.highlight ||
        event.target.closest("[data-configuration]")?.dataset.configuration ||
        hoveredAlgorithm(view, position, (8 * geometry.width) / box.width),
    );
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
      label: line.tooltip_label || line.label,
      point: line.points.find((point) => point.bytes === closest.bytes),
      chart: line.chartPoints.find((point) => point.bytes === closest.bytes),
    }));
    const activeBands = rangeSeries(
      view,
      svg.dataset.hoveredAlgorithm || view.state.highlight,
    );
    const bandNames = new Set(activeBands.map((line) => line.name));
    const references = [];
    const focus = svg.dataset.hoveredAlgorithm || view.state.highlight;
    const referenceCurves =
      view.configAlgorithm && view.state.config_draw !== "bands"
        ? view.referenceCurves.filter((line) => line.configuration === focus)
        : [];
    for (const reference of [
      ...activeBands.filter((line) => line.reference),
      ...referenceCurves,
    ]) {
      if ([...rows, ...references].some((row) => row.name === reference.name))
        continue;
      const point = reference.points.find(
        (item) => item.bytes === closest.bytes,
      );
      const chart = reference.chartPoints.find(
        (item) => item.bytes === closest.bytes,
      );
      if (point && chart)
        references.push({
          name: reference.name,
          label: `${reference.label} (reference)`,
          point,
          chart,
        });
    }
    rows.unshift(...references);
    tooltip.innerHTML = `<strong>${closest.bytes} bytes · measured values</strong><table>${rows
      .filter(({ point }) => point)
      .map(
        ({ name, label, point, chart }) =>
          `<tr><td>${escapeHtml(label || name)}</td><td>${format(point.value)} ${escapeHtml(view.unit)}${view.state.smoothing !== "off" ? `<small>Smoothed: ${format(chart.value)} ${escapeHtml(view.unit)}</small>` : ""}${bandNames.has(name) && Number.isFinite(point.lower) && Number.isFinite(point.upper) ? `<small>${name === "reference:envelope" ? "Envelope" : confidenceMode(view.state) ? view.state.confidence_level + "% CI" : "Range"}: ${format(point.lower)}–${format(point.upper)} ${escapeHtml(view.unit)}${point.contributors !== undefined ? ` (${point.contributors} configurations)` : ""}</small>` : ""}</td></tr>`,
      )
      .join("")}</table>`;
    tooltip.hidden = false;
    tooltip.style.left = `${Math.min(event.clientX + 15, innerWidth - tooltip.offsetWidth - 12)}px`;
    tooltip.style.top = `${Math.min(event.clientY + 15, innerHeight - tooltip.offsetHeight - 12)}px`;
  });
  element("chart").addEventListener("pointerleave", () => {
    tooltip.hidden = true;
    previewHighlight(null);
  });
  element("chart").addEventListener("pointercancel", () => {
    tooltip.hidden = true;
    previewHighlight(null);
  });
  const download = (contents, type, extension) => {
    const url = URL.createObjectURL(new Blob([contents], { type })),
      anchor = document.createElement("a");
    anchor.href = url;
    const exported =
      extension === "comparison.csv" ? comparison.state : view.state;
    anchor.download = `fambo-${view.configAlgorithm && extension !== "comparison.csv" ? "configurations-" + view.configAlgorithm : state.profile}${exported.best ? `-${exported.best === "all" ? "all" : "best" + exported.best}` : ""}-${state.metric}-${state.mode}-${state.workload}${extension !== "comparison.csv" && confidenceMode(exported) ? "-ci" + exported.confidence_level : ""}.${extension}`;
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
  element("export-comparison").addEventListener("click", () => {
    if (comparison)
      download(comparisonCsv(comparison), "text/csv", "comparison.csv");
  });
  window.addEventListener("hashchange", () =>
    update(decodeState(data, location.hash)),
  );
  update(state);
}

export async function decodePayload(text, encoding) {
  let data;
  if (encoding === "gzip-base64") {
    const bytes = Uint8Array.from(atob(text.trim()), (value) =>
      value.charCodeAt(0),
    );
    const stream = new Blob([bytes])
      .stream()
      .pipeThrough(new DecompressionStream("gzip"));
    data = JSON.parse(await new Response(stream).text());
  } else {
    data = JSON.parse(text);
  }
  for (const profile of Object.values(data.profiles || {})) {
    if (!profile.sample_encoding) continue;
    if (
      !["mean-best-3-5-7-9-all-v3", "mean-best-3-5-7-9-all-v4"].includes(
        profile.sample_encoding,
      )
    )
      throw new Error("Unknown sample encoding.");
    const precise = profile.sample_encoding.endsWith("-v4");
    const scale = precise ? 1e9 : 10000;
    const workloads = ["exact", "short", "web"];
    const count = workloads.reduce(
      (sum, workload) => sum + profile.point_sizes[workload].length,
      0,
    );
    if (
      profile.rate_predictors.length !== count ||
      !profile.rate_predictors.every(Number.isSafeInteger)
    )
      throw new Error("Invalid rate predictors.");
    for (const [name, encoded] of Object.entries(profile.algorithms)) {
      const bytes = Uint8Array.from(atob(encoded), (value) =>
        value.charCodeAt(0),
      );
      let offset = 0;
      const read = () => {
        let value = 0,
          multiple = 1;
        for (;;) {
          if (offset >= bytes.length) throw new Error("Truncated sample data.");
          const byte = bytes[offset++];
          value += (byte & 127) * multiple;
          if (!Number.isSafeInteger(value))
            throw new Error("Sample value exceeds integer range.");
          if (!(byte & 128)) return value;
          multiple *= 128;
          if (!Number.isSafeInteger(multiple))
            throw new Error("Invalid sample integer.");
        }
      };
      const columns = Array.from({ length: 12 }, (_, column) => {
        let previous = 0;
        return Array.from({ length: count }, () => {
          const value = read();
          if (column !== 1 && column < 7) return value;
          const signed = value % 2 ? -(value + 1) / 2 : value / 2;
          if (column >= 7) return signed;
          previous += signed;
          return previous;
        });
      });
      if (offset !== bytes.length)
        throw new Error("Unexpected trailing sample data.");
      let index = 0;
      const decoded = {};
      for (const workload of workloads)
        decoded[workload] = profile.point_sizes[workload].map((size) => {
          const cpuExponent = columns[0][index],
            rateExponent = columns[6][index];
          if (
            cpuExponent > 12 ||
            rateExponent > 12 ||
            (precise && (cpuExponent || rateExponent))
          )
            throw new Error("Invalid sample precision.");
          const cpuUnit = 10 ** cpuExponent,
            rateUnit = 10 ** rateExponent;
          const cpu = [columns[1][index]],
            residuals = [columns[7][index]];
          for (let retained = 1; retained < 5; ++retained) {
            cpu.push(cpu.at(-1) + columns[1 + retained][index]);
            residuals.push(residuals.at(-1) + columns[7 + retained][index]);
          }
          const predictor =
            BigInt(profile.rate_predictors[index]) *
            (precise ? 1000000000000n : 100n);
          const speed = cpu.map(
            (value, retained) =>
              Number(
                predictor /
                  (BigInt(value) * BigInt(cpuUnit) * BigInt(rateUnit)),
              ) + residuals[retained],
          );
          ++index;
          return {
            bytes: size,
            cpu_best3_ns: (cpu[0] * cpuUnit) / scale,
            cpu_best5_ns: (cpu[1] * cpuUnit) / scale,
            cpu_ns: (cpu[2] * cpuUnit) / scale,
            cpu_best9_ns: (cpu[3] * cpuUnit) / scale,
            mean_cpu_ns: (cpu[4] * cpuUnit) / scale,
            gib_best3_per_second: (speed[0] * rateUnit) / scale,
            gib_best5_per_second: (speed[1] * rateUnit) / scale,
            gib_per_second: (speed[2] * rateUnit) / scale,
            gib_best9_per_second: (speed[3] * rateUnit) / scale,
            mean_gib_per_second: (speed[4] * rateUnit) / scale,
            ...(profile.sample_statistics
              ? {
                  cpu_mean_rounding_ns: cpuUnit / scale / 2,
                  gib_mean_rounding_per_second: rateUnit / scale / 2,
                }
              : {}),
          };
        });
      profile.algorithms[name] = decoded;
    }
    delete profile.sample_encoding;
    delete profile.point_sizes;
    delete profile.rate_predictors;
  }
  for (const profile of Object.values(data.profiles)) {
    for (const interval of [
      {
        field: "sample_ranges",
        encoding: "range_encoding",
        expected: "min-max-v1",
        statistics: false,
        keys: [
          "cpu_min_ns",
          "cpu_max_ns",
          "gib_min_per_second",
          "gib_max_per_second",
        ],
      },
      {
        field: "sample_statistics",
        encoding: "statistics_encoding",
        expected: "standard-error-v1",
        statistics: true,
        keys: ["cpu_standard_error_ns", "gib_standard_error_per_second"],
      },
    ]) {
      if (!profile[interval.field]) continue;
      if (profile[interval.encoding] !== interval.expected)
        throw new Error("Unknown observed range encoding.");
      if (
        Object.keys(profile[interval.field]).some(
          (name) => !profile.algorithms[name],
        )
      )
        throw new Error("Observed ranges refer to an unknown algorithm.");
      for (const [name, encoded] of Object.entries(profile[interval.field])) {
        const points = ["exact", "short", "web"].flatMap(
          (workload) => profile.algorithms[name][workload],
        );
        const bytes = Uint8Array.from(atob(encoded), (value) =>
          value.charCodeAt(0),
        );
        let offset = 0;
        const columns = Array.from(
          { length: interval.statistics ? 2 : 4 },
          () => {
            let previous = 0;
            return points.map(() => {
              let value = 0,
                multiple = 1;
              for (;;) {
                if (offset >= bytes.length)
                  throw new Error("Truncated observed range data.");
                const byte = bytes[offset++];
                value += (byte & 127) * multiple;
                if (!Number.isSafeInteger(value))
                  throw new Error("Observed range exceeds integer limits.");
                if (!(byte & 128)) break;
                multiple *= 128;
                if (!Number.isSafeInteger(multiple))
                  throw new Error("Invalid observed range integer.");
              }
              previous += value % 2 ? -(value + 1) / 2 : value / 2;
              return previous / (interval.statistics ? 1000000 : 10000);
            });
          },
        );
        if (offset !== bytes.length)
          throw new Error("Unexpected trailing observed range data.");
        points.forEach((point, index) => {
          if (interval.statistics) {
            const [cpuError, rateError] = columns.map(
              (column) => column[index],
            );
            if (!(cpuError >= 0 && rateError >= 0))
              throw new Error("Invalid standard error.");
            Object.assign(point, {
              cpu_standard_error_ns: cpuError * point.cpu_ns,
              gib_standard_error_per_second: rateError * point.gib_per_second,
            });
            return;
          }
          const [lowCpu, highCpu, lowRate, highRate] = columns.map(
            (column) => column[index],
          );
          if (!(
            lowCpu > 0 &&
            lowRate > 0 &&
            lowCpu <= highCpu &&
            highCpu > 0 &&
            lowRate <= highRate &&
            highRate > 0
          ))
            throw new Error("Invalid observed range ordering.");
          Object.assign(point, {
            [interval.keys[0]]: lowCpu * point.cpu_ns,
            [interval.keys[1]]: highCpu * point.cpu_ns,
            [interval.keys[2]]: lowRate * point.gib_per_second,
            [interval.keys[3]]: highRate * point.gib_per_second,
          });
        });
      }
      delete profile[interval.field];
      delete profile[interval.encoding];
    }
  }
  return data;
}

if (typeof document !== "undefined") {
  const payload = document.getElementById("measurement-data");
  decodePayload(payload.textContent, payload.dataset.encoding)
    .then(startVisualizer)
    .catch((error) => {
      document.getElementById("message").textContent =
        `Unable to load measurements: ${error.message}. Use the static report or a browser with gzip decompression support.`;
    });
}
