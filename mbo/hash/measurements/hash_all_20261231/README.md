# Complete hash measurement catalog

[Open the interactive viewer](visualizer.html) · [Dense Next6/Next7 study](../fambo_dual_loop_20261231/README.md)

The catalog contains 195 distinct captured profiles, 224 algorithm names and 44 measurement sets. Each profile keeps its own measurements, physical host, compiler, CPU target, optimization and recorded averaging choices.

## Controls

- The View selector stays above the panels: Algorithms on one configuration, Workload comparison table, or One algorithm across configurations. The across-configurations view has an explicit Algorithm selector; switching views remembers the pin and does not reset smoothing or drawing choices. Machine/compiler, CPU target, optimization, averaging and measurement set are independent selectors.
- Draw selects Lines, Bands or Lines and bands in every chart view. Measurement range stays visible in all views and controls which ranges appear. Choosing a drawing mode with bands enables ranges if they were off; turning Measurement range off selects Lines. Smoothing remains independent and never enables bands.
- Each viewer remembers its full UI state in a one-year cookie: controls, algorithm/configuration selections, panel states, expanded sections, configuration breakdown and scroll positions. Direct file access uses browser storage instead. Explicit bookmark URLs take precedence over saved preferences. Invalid or incompatible saved state is ignored.
- Both desktop side panels scroll vertically within the viewport. Their headings and fold buttons stay at the top of the panel, below the sticky View selector. Panel scroll positions are saved with the UI. Narrow layouts use normal page scrolling.
- Chevron buttons independently collapse the left controls and right comparison panel into narrow rails, giving the middle chart the released width. Bookmarks preserve both panel states. Collapsing the comparison panel in table-only mode reveals the focused chart; reopening restores the table layout.
- Exact displays every measured coordinate. Short mix and Web mix retain their original input distributions.
- Relative CPU, absolute CPU and throughput use the selected capture and averaging policy. Hover highlights the curve and legend temporarily; bookmarks retain the chosen comparison.
- Line smoothing is off by default. Choose a centered, triangular weighted average over 3, 5, 9, 17 or 33 neighboring measurement points. Only the chart and SVG change; tooltips, rankings and CSV retain measured values. Edges renormalize the available weights; sparse captures therefore smooth over wider byte ranges.
- Measurement range is independent of line smoothing: choose Off, Highlight only, Reference only or Both. Bands use 18% opacity. Highlight-only follows the active highlight and hover; reference-only keeps the reference band. Bands show observed min–max over all repetitions, not a confidence interval or a range of selectable means. Average of best N changes the central line without trimming the band repetitions. CPU and throughput have separate extrema. In relative mode, both edges are 100 times the observed edge divided by the chosen reference mean; changing that mean can therefore rescale the band. Relative bounds use the same reference mean as the lines. Smoothing applies the same weights to both bounds. Historical captures without retained extrema stay line-only. Hover a curve, legend entry or comparison row, or focus its algorithm button, to move both highlight and band. Leaving hover or focus restores the selected highlight and its band without changing the bookmark. Highlight and Both modes include every displayed algorithm range in the axes to keep curves stationary during hover; Reference-only uses the reference bounds. Tooltips show unsmoothed means and bounds; bookmarks and saved UI retain both chart options.
- Relative views keep a gray reference band around 100% when the selected range mode includes the reference, even if its algorithm curve is hidden. The same smoothing applies to that band. Fastest uses the observed range of the winning selected algorithm at each coordinate; missing extrema are not synthesized.
- Max above 100% and Max below 100% independently choose 5, 10, 20, 50, 100 percent or No restriction. For example, below 10 and above 20 fixes the axis at 90–120%. Curves and bands are clipped to the plot; tooltips, rankings and CSV keep all measurements. Both limits persist while absolute mode hides the controls. A logarithmic axis keeps a positive floor for a 100-percent lower limit.
- Output width, recorded quality, license, notice, seeding, Starlark, streaming and constexpr filters use metadata attached to the selected capture.
- Earlier nine-sample viewers retain their recorded best-three mean. Eleven-sample profiles provide mean best 3/5/7/9 and all eleven.

- Workload comparison table chooses multiple configurations within one measurement set, including any subset of the twenty dense runs. Algorithm/group selections and capability filters apply across every checked configuration. The focused chart remains optional.
- The right-side table reports Exact, Web and Short improvement, point-win percentages and configuration wins against the chosen reference. Exact follows the byte range; mixed workloads keep all recorded bounds. Overall gives equal weight to each workload and configuration, rather than balancing physical hosts. Ties are not wins; incomplete measurements are excluded explicitly.
- Workload and ranking criterion are independent: rank by CPU improvement (or throughput gain), point-win percentage or configuration wins. Overall point wins average the three workload percentages; an overall configuration win uses the three-workload geometric mean. Hover or focus a table algorithm to highlight its chart curve and legend temporarily without changing the bookmark.

- Ranked selection chooses Top 1 through Top 20, All candidates or Custom selection. It changes checked algorithms and chart curves using the selected ranking workload and CPU/throughput, point-win or configuration-win criterion. All matching algorithms is the default candidate source; Checked algorithms captures the current selection as a restricted pool. Reducing the count keeps that pool so increasing it restores candidates. Filters, configurations, averaging and ranking changes recompute the selection. Fastest uses the same candidate pool throughout. Manual algorithm/group changes return to Custom selection. Bookmarks and saved UI retain the count, source and restricted pool.
- Use the chart icon beside an algorithm name to pin a chart across every checked configuration. Each configuration has a stable color and retains its own CPU target, optimization and captured means. Choose Lines, Bands or Lines and bands. Hover or focus another table row to preview its algorithm; leaving restores the pin. Hover a configuration curve, band or legend to emphasize it. Highlight configuration saves a persistent focus. Back restores the previous view and layout.
- Configuration charts use the same workload, byte range, smoothing and relative limits as the algorithm chart. Relative values use the chosen reference within each configuration; Fastest considers the eligible ranked candidate pool or selected algorithms, independently of the pinned or previewed algorithm. Gray reference shading follows the focused configuration. Axes include all checked ranges and stay stationary during hover. Target bands use 12% opacity, rising to 22% for the focused configuration while others dim to 3.5%. Missing recorded ranges remain line-only; unavailable means are excluded explicitly. SVG and CSV export the displayed algorithm and configurations, including per-capture provenance. Bookmarks and saved UI retain the pin, drawing mode and configuration focus; hover previews are temporary.
- Select an algorithm name for its configuration breakdown. Download table CSV for both aggregate and per-configuration rows. Bookmarks include configurations, table ordering and averaging. Eleven-sample data uses the v3 display precision: at most five significant digits, capped at four decimal places. Point wins use the published values; rounding can turn very close results into ties.

## Data and offline use

- `measurements.json.gz` is the Git LFS source for all numerical means, original view metadata, capture provenance, source-validation receipts and import/publication digests. Raw repetition JSON, logs, assembly, source snapshots and redundant CSV/SVG exports remain local research evidence.
- `ranges.json.gz` adds observed extrema for the 29 dense, finalist and repeat profiles with exact capture provenance identities (all twenty CPU/compiler configurations in the dense set). Its receipts retain the raw archive checksums and repetition count. Bounds round outward at 0.01% of the published primary mean and use signed delta coding. Regenerate from retained archives with `sample_ranges.py --evidence PATH`.
- Run `git lfs pull --include="mbo/hash/measurements/hash_all_20261231/*.json.gz"`, then `python3 mbo/hash/measurements/hash_all_20261231/bundle.py` to prepare all viewers. The generated browser files are ignored by Git. No third-party Python packages are required.
- Keep the generated measurement directory structure for offline use. Focused viewers share the catalog's gzip `.data.js` files; the measurements are stored only once. Both HTTP and direct file access work.
- Only the selected configurations' files load, with at most two configurations loading concurrently. Native browser decompression reports a missing file explicitly. Each HTML/data file stays below 500 KiB.
- After changing viewer sources, run `bundle.py --update-manifest` and commit the reviewed `generated-files.json` checksums. Normal preparation verifies that manifest. Publication accepts generated files only when their checksums match it. Gzip payloads are checked after decompression, while all surrounding script/HTML bytes remain checked; different zlib implementations can emit different transport bytes for the same data. Chunk filenames hash the uncompressed payload. The manifest supplies generated asset mappings automatically, so `release-site.json` does not list measurement-chunk filenames. Other untracked inputs and symlinks remain errors.
- Export SVG and CSV from the viewer instead of retaining duplicated static representations. `catalog-index.json` maps every profile to its recorded viewer and identifier; mirrored captures share one profile while retaining every source reference and presentation group.

## Measurement sets

| Measurement set                                                           | Profiles | Algorithm names | Exact coordinates | Available means |
| ------------------------------------------------------------------------- | -------: | --------------: | ----------------: | --------------: |
| All 119 · 1 ms · Complete registry and Next6/Next7 · 459 lengths          |       20 |             119 |               459 |     3,5,7,9,all |
| Complete registry · compiler default targets · 11 samples                 |        6 |              59 |                72 |     3,5,7,9,all |
| Complete registry · explicit CPU targets · 72 lengths · 5 ms              |       20 |              59 |                72 |     3,5,7,9,all |
| Constant placement · 11 samples                                           |        6 |              13 |               323 |     3,5,7,9,all |
| Deferred folds · Next6 bulk-loop experiments                              |        2 |              13 |                72 |     3,5,7,9,all |
| Dense confirmation · Next6 bulk-loop experiments                          |        4 |               6 |               153 |     3,5,7,9,all |
| domain · Fambo finalization · qualified candidates                        |        3 |              10 |               116 |               3 |
| Fambo comparison · 2026-12-29                                             |        3 |              16 |                64 |               3 |
| family · Medium dispatch and bulk unrolling · screens                     |        3 |              18 |               114 |               3 |
| family_api · Medium dispatch and bulk unrolling                           |        3 |              18 |               114 |               3 |
| Finalists · 5 ms · Complete registry and Next6/Next7 · 459 lengths        |        6 |              18 |               459 |     3,5,7,9,all |
| finalists-generic · Complete registry and Fambo finalists · 9 samples     |        3 |              12 |                72 |               3 |
| finalists-reverse · Complete registry and Fambo finalists · 9 samples     |        3 |              12 |                72 |               3 |
| finalists-runtime · Complete registry and Fambo finalists · 9 samples     |        3 |              12 |                72 |               3 |
| finalists-zero · Complete registry and Fambo finalists · 9 samples        |        3 |              12 |                72 |               3 |
| fuse-lean · Tembo5 and Fambo implementation controls                      |        2 |               6 |               116 |               3 |
| fuse-lean-repeat · Tembo5 and Fambo implementation controls               |        1 |               6 |               116 |               3 |
| generic · Complete registry and Fambo finalists · 9 samples               |        3 |              11 |                64 |               3 |
| generic · Medium dispatch and bulk unrolling                              |        3 |              12 |               114 |               3 |
| Lane and constant placement · all screens                                 |       12 |              29 |                72 |     3,5,7,9,all |
| Lane and constant placement · confirmations                               |       20 |              17 |               116 |     3,5,7,9,all |
| lean · Fambo finalization · all retained screens                          |        1 |              13 |               116 |               3 |
| lean · Fambo finalization · qualified candidates                          |        2 |              13 |               116 |               3 |
| lean-repeat · Fambo finalization · qualified candidates                   |        1 |              13 |               116 |               3 |
| Loop controls · Next6 bulk-loop experiments                               |        4 |              17 |                72 |     3,5,7,9,all |
| mask · Medium dispatch and bulk unrolling · screens                       |        3 |              14 |               114 |               3 |
| mix · Fambo finalization · all retained screens                           |        3 |               9 |               116 |               3 |
| post · Fambo finalization · all retained screens                          |        3 |              10 |               116 |               3 |
| Prepared operands · Next6 bulk-loop experiments                           |        2 |              13 |                72 |     3,5,7,9,all |
| registry · Tembo5 and Fambo implementation controls                       |        3 |              46 |                64 |               3 |
| Repeat finalists · 5 ms · Complete registry and Next6/Next7 · 459 lengths |        3 |              18 |               459 |     3,5,7,9,all |
| reverse · Medium dispatch and bulk unrolling                              |        3 |              12 |               114 |               3 |
| reverse · Tembo5 implementation confirmations                             |        3 |              10 |               137 |               3 |
| Reversed registration · Next6 bulk-loop experiments                       |        2 |               6 |               153 |     3,5,7,9,all |
| rounds · Fambo finalization · all retained screens                        |        3 |              10 |               116 |               3 |
| runtime · Complete registry and Fambo finalists · 9 samples               |        3 |              11 |                64 |               3 |
| runtime · Medium dispatch and bulk unrolling                              |        3 |              12 |               114 |               3 |
| screen · Fambo finalization · all retained screens                        |        3 |              14 |               116 |               3 |
| screen · Medium dispatch and bulk unrolling · screens                     |        3 |              20 |               114 |               3 |
| screen · Tembo5 implementation confirmations                              |        3 |              10 |               137 |               3 |
| targeted · Complete registry and Fambo finalists · 9 samples              |        3 |              11 |                64 |               3 |
| Tembo reduction comparison · 2026-12-29                                   |        3 |              24 |                64 |               3 |
| View callers · 11 samples                                                 |        6 |              13 |               323 |     3,5,7,9,all |
| zero · Medium dispatch and bulk unrolling                                 |        3 |              12 |               114 |               3 |
