<!-- SPDX-License-Identifier: Apache-2.0 -->

# Fambo tuning on macOS and Linux

Baseline: [`9eb7ebfbe872df7132fbbb6e8b1dda9e812367f0`](https://github.com/mboworks/mbo/commit/9eb7ebfbe872df7132fbbb6e8b1dda9e812367f0).

Download a chart SVG and open it in a browser to highlight a line through its
legend by hovering, using Tab, or selecting an entry with a click or Enter.
**Reset focus** restores the chart. Markdown image previews remain static;
[chart export options](README.md#highlighting-one-algorithm) support a fixed
highlighted algorithm.

## Result

Exactly 64-byte inputs, CPU ns/hash; mean of the fastest three of nine paired rounds:

<!-- BEGIN FAMBO TUNING RESULTS -->

| Platform / compiler           | Before (ns) | After (ns) | Time reduction |
| ----------------------------- | ----------: | ---------: | -------------: |
| macOS / M5 Pro / Clang 23.1.5 |       3.645 |      2.932 |          19.5% |
| Linux / 9950X / Clang 23.1.7  |       2.477 |      1.999 |          19.3% |
| Linux / 9950X / GCC 15.2.0    |       3.086 |      2.269 |          26.5% |

<!-- END FAMBO TUNING RESULTS -->

Fambo retains four independent lanes and a 64-byte bulk window. Exactly 64 bytes
use the existing tail path: three 16-byte mixing steps followed by the two-multiply
finalizer. The previous bulk path used four lane updates, one lane reduction, and
the same two-multiply finalizer. Avoiding that transition saves two widening
multiplies. Inputs longer than 64 bytes still consume every complete bulk window.

The curated 16-byte, 63-byte, 127-byte, 128-byte, 1 KiB, and 4 KiB cases and the
Short:128 and Web:4096 mixtures change by less than 1% on each platform. These
cases are part of the full 64-size curves below. Additional GCC bulk differences
vary in the independent confirmation; the 64-byte improvement repeats.

The public interface, default seeds, byte order, and constexpr/runtime agreement
are unchanged. Hash values change only for exactly 64-byte inputs. Known-answer
vectors and SMHasher3 verification values are regenerated. Frozen containers
constructed with Fambo continue to use the same implementation for construction
and lookup; rebuild consumers when updating the library.

<!-- BEGIN FAMBO FULL RESULTS -->

## Full size and distribution results

All **64 exact sizes from 1 to 4,096 bytes** and all **nine Short plus nine Web bounds** are shown below.
Before and after curves use the same retained binaries, compiler, machine, and architecture flags.
Reference algorithms reuse matching measurements at 22 exact sizes and every distribution bound.
Their curves connect those measured reference points.

![Fambo relative CPU cost across the full 64-size sweep](fambo_tuning_20261228/relative-cost.svg)

Largest observed absolute CPU-time difference outside the 64-byte case:

| Profile                       | Bytes | Before ns | After ns | Change ns | Time change |
| ----------------------------- | ----: | --------: | -------: | --------: | ----------: |
| macOS / M5 Pro / Clang 23.1.5 |  2116 |    61.889 |   62.053 |    +0.164 |      +0.27% |
| Linux / 9950X / Clang 23.1.7  |  4096 |    75.421 |   75.303 |    -0.118 |      -0.16% |
| Linux / 9950X / GCC 15.2.0    |  2540 |    53.682 |   51.351 |    -2.331 |      -4.34% |

The documented shared-host timing resolution is about 0.2 ns; small percentage changes at tiny lengths
can remain below that absolute resolution. All observations remain in the tables and curves.

### Independent GCC confirmation

A second nine-round paired run uses the same binaries and a different run-order seed at seven lengths.
The 64-byte reduction repeats at 26.5%. Several bulk differences shrink or reverse between campaigns;
the confirmed improvement is at 64 bytes. The marked GCC-repeat curve shows every confirmation point.

| Bytes | Initial time change | Confirmation time change |
| ----: | ------------------: | -----------------------: |
|    64 |             -26.46% |                  -26.47% |
|   851 |              -5.49% |                   -0.69% |
|  1024 |              -0.70% |                   +0.12% |
|  1764 |              -3.90% |                   +2.40% |
|  2116 |              -4.71% |                   -2.00% |
|  2540 |              -4.34% |                   -1.11% |
|  4096 |              +0.21% |                   -0.42% |

### macOS / M5 Pro / Clang 23.1.5

![Full exact-size CPU costs, macOS / M5 Pro / Clang 23.1.5](fambo_tuning_20261228/macos-cpu.svg)

![Small-key CPU costs, macOS / M5 Pro / Clang 23.1.5](fambo_tuning_20261228/macos-small.svg)

<details>
<summary>All 64 exact-size measurements, CPU ns/hash; negative change means less time</summary>

| Bytes | Before ns | After ns | Time change |
| ----: | --------: | -------: | ----------: |
|     1 |     1.974 |    2.001 |      +1.39% |
|     2 |     2.350 |    2.323 |      -1.14% |
|     3 |     2.097 |    2.117 |      +0.92% |
|     4 |     2.090 |    2.090 |      -0.03% |
|     5 |     2.089 |    2.089 |      +0.02% |
|     6 |     2.090 |    2.070 |      -0.94% |
|     7 |     2.089 |    2.087 |      -0.07% |
|     8 |     1.947 |    2.008 |      +3.16% |
|     9 |     1.748 |    1.744 |      -0.21% |
|    11 |     1.747 |    1.744 |      -0.17% |
|    12 |     1.749 |    1.745 |      -0.19% |
|    13 |     1.750 |    1.746 |      -0.24% |
|    15 |     1.754 |    1.744 |      -0.58% |
|    16 |     1.752 |    1.748 |      -0.23% |
|    18 |     2.223 |    2.266 |      +1.97% |
|    19 |     2.207 |    2.333 |      +5.68% |
|    22 |     2.143 |    2.170 |      +1.27% |
|    23 |     2.180 |    2.091 |      -4.08% |
|    24 |     2.136 |    2.036 |      -4.68% |
|    25 |     2.203 |    2.139 |      -2.87% |
|    27 |     2.437 |    2.397 |      -1.62% |
|    29 |     2.127 |    2.171 |      +2.08% |
|    31 |     2.279 |    2.328 |      +2.15% |
|    32 |     2.371 |    2.337 |      -1.44% |
|    38 |     2.468 |    2.465 |      -0.15% |
|    40 |     2.436 |    2.387 |      -2.00% |
|    46 |     2.446 |    2.398 |      -1.94% |
|    47 |     2.448 |    2.472 |      +0.98% |
|    48 |     2.455 |    2.433 |      -0.91% |
|    49 |     2.908 |    2.932 |      +0.82% |
|    55 |     2.920 |    2.910 |      -0.33% |
|    63 |     2.933 |    2.917 |      -0.55% |
|    64 |     3.645 |    2.932 |     -19.55% |
|    66 |     3.615 |    3.629 |      +0.40% |
|    72 |     3.686 |    3.624 |      -1.68% |
|    79 |     3.619 |    3.634 |      +0.41% |
|    80 |     3.625 |    3.638 |      +0.36% |
|    95 |     4.154 |    4.156 |      +0.06% |
|   107 |     4.639 |    4.619 |      -0.43% |
|   114 |     5.120 |    5.140 |      +0.38% |
|   127 |     5.160 |    5.198 |      +0.73% |
|   128 |     5.194 |    5.206 |      +0.23% |
|   137 |     5.180 |    5.200 |      +0.40% |
|   165 |     6.201 |    6.295 |      +1.52% |
|   198 |     6.638 |    6.645 |      +0.11% |
|   237 |     7.838 |    7.888 |      +0.65% |
|   256 |     8.382 |    8.367 |      -0.18% |
|   285 |     8.905 |    8.957 |      +0.58% |
|   342 |    10.547 |   10.539 |      -0.07% |
|   410 |    12.381 |   12.357 |      -0.19% |
|   492 |    14.761 |   14.784 |      +0.16% |
|   591 |    16.986 |   16.934 |      -0.31% |
|   709 |    20.538 |   20.483 |      -0.27% |
|   851 |    24.678 |   24.669 |      -0.04% |
|  1021 |    29.972 |   29.975 |      +0.01% |
|  1024 |    29.748 |   29.741 |      -0.02% |
|  1225 |    35.439 |   35.429 |      -0.03% |
|  1470 |    42.459 |   42.482 |      +0.05% |
|  1764 |    51.336 |   51.318 |      -0.04% |
|  2116 |    61.889 |   62.053 |      +0.27% |
|  2540 |    74.116 |   74.231 |      +0.16% |
|  3048 |    89.438 |   89.582 |      +0.16% |
|  3657 |   108.179 |  108.159 |      -0.02% |
|  4096 |   121.534 |  121.489 |      -0.04% |

</details>

<details>
<summary>Matched reference comparison at all 22 curated sizes, CPU ns/hash</summary>

| Bytes | Fambo before | Fambo after |   dumbo |  mumbo | rapidhash | tembo_3_4 | tembo_4_4 |    xxh3 |
| ----: | -----------: | ----------: | ------: | -----: | --------: | --------: | --------: | ------: |
|     1 |        1.974 |       2.001 |   1.361 |  2.218 |     1.964 |     2.246 |     2.375 |   2.438 |
|     3 |        2.097 |       2.117 |   1.506 |  2.339 |     2.088 |     2.170 |     2.167 |   2.437 |
|     5 |        2.089 |       2.089 |   1.448 |  2.754 |     1.740 |     2.406 |     2.285 |   2.086 |
|     7 |        2.089 |       2.087 |   1.434 |  2.745 |     1.740 |     2.435 |     2.325 |   2.082 |
|     8 |        1.947 |       2.008 |   1.457 |  2.088 |     1.739 |     2.015 |     2.000 |   2.088 |
|    11 |        1.747 |       1.744 |   1.895 |  2.014 |     1.739 |     1.852 |     1.851 |   2.363 |
|    15 |        1.754 |       1.744 |   1.869 |  2.027 |     1.740 |     1.857 |     1.850 |   2.338 |
|    16 |        1.752 |       1.748 |   1.880 |  2.018 |     1.739 |     1.853 |     1.847 |   2.374 |
|    19 |        2.207 |       2.333 |   2.367 |  2.938 |     2.025 |     2.059 |     2.087 |   2.898 |
|    22 |        2.143 |       2.170 |   2.355 |  2.940 |     2.001 |     2.159 |     2.147 |   2.897 |
|    27 |        2.437 |       2.397 |   3.088 |  2.940 |     1.975 |     2.089 |     2.137 |   2.886 |
|    32 |        2.371 |       2.337 |   3.094 |  2.938 |     2.057 |     2.067 |     2.156 |   2.882 |
|    38 |        2.468 |       2.465 |   3.595 |  3.323 |     2.436 |     2.458 |     2.424 |   4.271 |
|    47 |        2.448 |       2.472 |   4.395 |  3.319 |     2.435 |     2.429 |     2.476 |   4.284 |
|    48 |        2.455 |       2.433 |   4.418 |  3.325 |     2.436 |     3.188 |     2.463 |   4.277 |
|    63 |        2.933 |       2.917 |   5.734 |  3.745 |     2.891 |     3.200 |     2.876 |   4.278 |
|    64 |        3.645 |       2.932 |   5.877 |  3.741 |     2.923 |     3.182 |     3.676 |   4.275 |
|   127 |        5.160 |       5.198 |  12.882 |  6.107 |     4.851 |     5.087 |     5.164 |   6.963 |
|   128 |        5.194 |       5.206 |  12.827 |  7.027 |     4.852 |     5.086 |     5.171 |   6.956 |
|   256 |        8.382 |       8.367 |  31.584 |  9.152 |     7.493 |     8.582 |     8.392 |  25.199 |
|  1024 |       29.748 |      29.741 | 196.040 | 23.998 |    22.480 |    34.664 |    29.768 |  57.543 |
|  4096 |      121.534 |     121.489 | 884.548 | 82.383 |    84.000 |   156.328 |   121.461 | 174.285 |

</details>

#### Short bounded throughput

![Short throughput, macOS / M5 Pro / Clang 23.1.5](fambo_tuning_20261228/macos-short.svg)

| Maximum bytes | Before GiB/s | After GiB/s | Throughput change |
| ------------: | -----------: | ----------: | ----------------: |
|             8 |        1.287 |       1.279 |            -0.66% |
|            12 |        2.452 |       2.500 |            +1.98% |
|            16 |        4.115 |       4.107 |            -0.18% |
|            23 |        4.771 |       4.725 |            -0.97% |
|            31 |        5.699 |       5.678 |            -0.38% |
|            38 |        5.653 |       5.596 |            -1.01% |
|            53 |        6.094 |       5.789 |            -4.99% |
|            80 |        5.914 |       5.857 |            -0.97% |
|           128 |        5.749 |       5.773 |            +0.42% |

#### Web bounded throughput

![Web throughput, macOS / M5 Pro / Clang 23.1.5](fambo_tuning_20261228/macos-web.svg)

| Maximum bytes | Before GiB/s | After GiB/s | Throughput change |
| ------------: | -----------: | ----------: | ----------------: |
|            15 |        2.754 |       2.702 |            -1.87% |
|            28 |        4.989 |       5.097 |            +2.17% |
|            45 |        8.397 |       8.064 |            -3.96% |
|            75 |       10.552 |      10.522 |            -0.28% |
|           120 |       11.874 |      11.860 |            -0.12% |
|           220 |       12.825 |      12.853 |            +0.21% |
|           512 |       14.277 |      14.489 |            +1.48% |
|          2048 |       16.198 |      16.372 |            +1.07% |
|          4096 |       15.824 |      15.761 |            -0.40% |

### Linux / 9950X / Clang 23.1.7

![Full exact-size CPU costs, Linux / 9950X / Clang 23.1.7](fambo_tuning_20261228/linux-clang-cpu.svg)

![Small-key CPU costs, Linux / 9950X / Clang 23.1.7](fambo_tuning_20261228/linux-clang-small.svg)

<details>
<summary>All 64 exact-size measurements, CPU ns/hash; negative change means less time</summary>

| Bytes | Before ns | After ns | Time change |
| ----: | --------: | -------: | ----------: |
|     1 |     1.236 |    1.235 |      -0.06% |
|     2 |     1.454 |    1.458 |      +0.26% |
|     3 |     1.798 |    1.797 |      -0.04% |
|     4 |     1.453 |    1.456 |      +0.17% |
|     5 |     1.451 |    1.452 |      +0.05% |
|     6 |     1.454 |    1.456 |      +0.18% |
|     7 |     1.452 |    1.452 |      -0.00% |
|     8 |     1.194 |    1.193 |      -0.08% |
|     9 |     1.163 |    1.164 |      +0.13% |
|    11 |     1.162 |    1.161 |      -0.14% |
|    12 |     1.162 |    1.163 |      +0.07% |
|    13 |     1.162 |    1.164 |      +0.21% |
|    15 |     1.162 |    1.162 |      +0.02% |
|    16 |     1.163 |    1.161 |      -0.17% |
|    18 |     1.414 |    1.415 |      +0.01% |
|    19 |     1.414 |    1.415 |      +0.05% |
|    22 |     1.414 |    1.414 |      -0.05% |
|    23 |     1.416 |    1.418 |      +0.14% |
|    24 |     1.415 |    1.417 |      +0.11% |
|    25 |     1.415 |    1.416 |      +0.11% |
|    27 |     1.415 |    1.422 |      +0.45% |
|    29 |     1.413 |    1.415 |      +0.17% |
|    31 |     1.416 |    1.417 |      +0.05% |
|    32 |     1.413 |    1.414 |      +0.07% |
|    38 |     1.693 |    1.692 |      -0.04% |
|    40 |     1.692 |    1.693 |      +0.03% |
|    46 |     1.692 |    1.693 |      +0.04% |
|    47 |     1.692 |    1.693 |      +0.04% |
|    48 |     1.690 |    1.692 |      +0.11% |
|    49 |     2.000 |    1.999 |      -0.05% |
|    55 |     2.002 |    2.000 |      -0.07% |
|    63 |     2.000 |    1.998 |      -0.10% |
|    64 |     2.477 |    1.999 |     -19.32% |
|    66 |     2.482 |    2.487 |      +0.21% |
|    72 |     2.480 |    2.482 |      +0.08% |
|    79 |     2.480 |    2.486 |      +0.25% |
|    80 |     2.483 |    2.483 |      +0.01% |
|    95 |     2.839 |    2.837 |      -0.07% |
|   107 |     3.264 |    3.261 |      -0.08% |
|   114 |     3.647 |    3.650 |      +0.07% |
|   127 |     3.648 |    3.652 |      +0.11% |
|   128 |     3.502 |    3.502 |      +0.00% |
|   137 |     3.517 |    3.520 |      +0.08% |
|   165 |     4.237 |    4.243 |      +0.15% |
|   198 |     4.634 |    4.633 |      -0.03% |
|   237 |     5.458 |    5.454 |      -0.06% |
|   256 |     5.528 |    5.528 |      -0.00% |
|   285 |     5.991 |    6.003 |      +0.20% |
|   342 |     7.013 |    7.013 |      +0.01% |
|   410 |     8.127 |    8.128 |      +0.01% |
|   492 |    10.152 |   10.149 |      -0.03% |
|   591 |    11.118 |   11.123 |      +0.05% |
|   709 |    13.198 |   13.197 |      -0.01% |
|   851 |    15.882 |   15.880 |      -0.01% |
|  1021 |    19.963 |   19.988 |      +0.12% |
|  1024 |    18.685 |   18.686 |      +0.00% |
|  1225 |    22.123 |   22.161 |      +0.17% |
|  1470 |    28.348 |   28.366 |      +0.06% |
|  1764 |    33.211 |   33.218 |      +0.02% |
|  2116 |    38.646 |   38.645 |      -0.00% |
|  2540 |    47.460 |   47.530 |      +0.15% |
|  3048 |    56.910 |   56.936 |      +0.05% |
|  3657 |    67.040 |   67.109 |      +0.10% |
|  4096 |    75.421 |   75.303 |      -0.16% |

</details>

<details>
<summary>Matched reference comparison at all 22 curated sizes, CPU ns/hash</summary>

| Bytes | Fambo before | Fambo after |   dumbo |   mumbo | rapidhash | tembo_3_4 | tembo_4_4 |    xxh3 |
| ----: | -----------: | ----------: | ------: | ------: | --------: | --------: | --------: | ------: |
|     1 |        1.236 |       1.235 |   1.290 |   1.191 |     1.327 |     1.219 |     1.280 |   1.549 |
|     3 |        1.798 |       1.797 |   1.291 |   1.376 |     1.327 |     1.369 |     1.430 |   1.551 |
|     5 |        1.451 |       1.452 |   0.953 |   1.135 |     1.261 |     1.281 |     1.243 |   1.457 |
|     7 |        1.452 |       1.452 |   0.955 |   1.138 |     1.262 |     1.282 |     1.243 |   1.456 |
|     8 |        1.194 |       1.193 |   0.955 |   1.127 |     1.261 |     1.165 |     1.228 |   1.456 |
|    11 |        1.162 |       1.161 |   8.877 |   1.089 |     1.260 |     1.130 |     1.205 |   1.337 |
|    15 |        1.162 |       1.162 |   1.504 |   1.088 |     1.259 |     1.132 |     1.204 |   1.336 |
|    16 |        1.163 |       1.161 |   1.504 |   1.087 |     1.261 |     1.133 |     1.207 |   1.337 |
|    19 |        1.414 |       1.415 |   2.163 |   1.583 |     1.498 |     1.376 |     1.445 |   1.739 |
|    22 |        1.414 |       1.414 |   1.837 |   1.583 |     1.501 |     1.368 |     1.445 |   1.737 |
|    27 |        1.415 |       1.422 |   2.541 |   1.583 |     1.501 |     1.369 |     1.444 |   1.737 |
|    32 |        1.413 |       1.414 |   2.270 |   1.582 |     1.499 |     1.369 |     1.443 |   1.736 |
|    38 |        1.693 |       1.692 |   2.682 |   1.947 |     1.774 |     1.615 |     1.792 |   2.597 |
|    47 |        1.692 |       1.693 |   3.338 |   1.944 |     1.773 |     1.616 |     1.791 |   2.597 |
|    48 |        1.690 |       1.692 |   3.336 |   1.942 |     1.772 |     2.288 |     1.795 |   2.593 |
|    63 |        2.000 |       1.998 |   4.191 |   2.336 |     2.102 |     2.303 |     2.142 |   2.602 |
|    64 |        2.477 |       1.999 |   4.191 |   2.309 |     2.080 |     2.286 |     2.499 |   2.593 |
|   127 |        3.648 |       3.652 |   8.419 |   4.139 |     3.332 |     3.447 |     3.649 |   4.370 |
|   128 |        3.502 |       3.502 |   8.410 |   5.149 |     3.331 |     3.448 |     3.459 |   4.372 |
|   256 |        5.528 |       5.528 |  19.774 |   8.548 |     5.648 |     5.632 |     5.520 |  28.263 |
|  1024 |       18.685 |      18.686 | 104.025 |  35.650 |    16.723 |    21.656 |    18.628 |  40.328 |
|  4096 |       75.421 |      75.303 | 470.667 | 159.108 |    63.843 |    94.671 |    75.045 | 122.041 |

</details>

#### Short bounded throughput

![Short throughput, Linux / 9950X / Clang 23.1.7](fambo_tuning_20261228/linux-clang-short.svg)

| Maximum bytes | Before GiB/s | After GiB/s | Throughput change |
| ------------: | -----------: | ----------: | ----------------: |
|             8 |        2.574 |       2.572 |            -0.07% |
|            12 |        4.844 |       4.845 |            +0.02% |
|            16 |        6.969 |       6.987 |            +0.26% |
|            23 |        8.655 |       8.648 |            -0.08% |
|            31 |       10.408 |      10.394 |            -0.13% |
|            38 |       10.237 |      10.237 |            -0.00% |
|            53 |       11.305 |      11.323 |            +0.16% |
|            80 |       11.285 |      11.261 |            -0.21% |
|           128 |       11.286 |      11.299 |            +0.11% |

#### Web bounded throughput

![Web throughput, Linux / 9950X / Clang 23.1.7](fambo_tuning_20261228/linux-clang-web.svg)

| Maximum bytes | Before GiB/s | After GiB/s | Throughput change |
| ------------: | -----------: | ----------: | ----------------: |
|            15 |        5.461 |       5.475 |            +0.26% |
|            28 |        9.503 |       9.493 |            -0.10% |
|            45 |       14.751 |      14.734 |            -0.12% |
|            75 |       18.186 |      18.210 |            +0.13% |
|           120 |       20.392 |      20.453 |            +0.30% |
|           220 |       22.192 |      22.259 |            +0.30% |
|           512 |       23.873 |      23.916 |            +0.18% |
|          2048 |       26.876 |      26.921 |            +0.17% |
|          4096 |       26.361 |      26.443 |            +0.31% |

### Linux / 9950X / GCC 15.2.0

![Full exact-size CPU costs, Linux / 9950X / GCC 15.2.0](fambo_tuning_20261228/linux-gcc-cpu.svg)

![Small-key CPU costs, Linux / 9950X / GCC 15.2.0](fambo_tuning_20261228/linux-gcc-small.svg)

<details>
<summary>All 64 exact-size measurements, CPU ns/hash; negative change means less time</summary>

| Bytes | Before ns | After ns | Time change |
| ----: | --------: | -------: | ----------: |
|     1 |     1.470 |    1.469 |      -0.03% |
|     2 |     1.488 |    1.486 |      -0.13% |
|     3 |     1.484 |    1.487 |      +0.19% |
|     4 |     1.434 |    1.435 |      +0.10% |
|     5 |     1.424 |    1.439 |      +1.04% |
|     6 |     1.424 |    1.426 |      +0.16% |
|     7 |     1.437 |    1.434 |      -0.20% |
|     8 |     1.384 |    1.383 |      -0.06% |
|     9 |     1.470 |    1.468 |      -0.14% |
|    11 |     1.472 |    1.471 |      -0.06% |
|    12 |     1.469 |    1.470 |      +0.09% |
|    13 |     1.472 |    1.470 |      -0.18% |
|    15 |     1.470 |    1.470 |      +0.02% |
|    16 |     1.471 |    1.473 |      +0.13% |
|    18 |     1.659 |    1.658 |      -0.05% |
|    19 |     1.658 |    1.659 |      +0.06% |
|    22 |     1.660 |    1.660 |      +0.00% |
|    23 |     1.659 |    1.657 |      -0.10% |
|    24 |     1.658 |    1.656 |      -0.13% |
|    25 |     1.671 |    1.669 |      -0.10% |
|    27 |     1.660 |    1.659 |      -0.06% |
|    29 |     1.670 |    1.668 |      -0.10% |
|    31 |     1.670 |    1.671 |      +0.08% |
|    32 |     1.660 |    1.659 |      -0.06% |
|    38 |     1.963 |    1.962 |      -0.01% |
|    40 |     1.964 |    1.963 |      -0.05% |
|    46 |     1.962 |    1.963 |      +0.03% |
|    47 |     1.964 |    1.962 |      -0.10% |
|    48 |     1.964 |    1.964 |      +0.00% |
|    49 |     2.269 |    2.270 |      +0.03% |
|    55 |     2.270 |    2.270 |      -0.00% |
|    63 |     2.271 |    2.270 |      -0.05% |
|    64 |     3.086 |    2.269 |     -26.46% |
|    66 |     3.086 |    3.082 |      -0.13% |
|    72 |     3.084 |    3.086 |      +0.07% |
|    79 |     3.085 |    3.085 |      -0.01% |
|    80 |     3.085 |    3.083 |      -0.07% |
|    95 |     3.464 |    3.460 |      -0.11% |
|   107 |     3.807 |    3.801 |      -0.16% |
|   114 |     4.212 |    4.216 |      +0.08% |
|   127 |     4.205 |    4.210 |      +0.10% |
|   128 |     4.082 |    4.081 |      -0.03% |
|   137 |     4.084 |    4.079 |      -0.12% |
|   165 |     4.942 |    4.935 |      -0.13% |
|   198 |     5.181 |    5.201 |      +0.39% |
|   237 |     6.062 |    6.049 |      -0.22% |
|   256 |     6.203 |    6.174 |      -0.47% |
|   285 |     6.695 |    6.704 |      +0.13% |
|   342 |     7.948 |    7.965 |      +0.21% |
|   410 |     9.287 |    9.289 |      +0.02% |
|   492 |    11.065 |   11.050 |      -0.14% |
|   591 |    12.448 |   12.164 |      -2.28% |
|   709 |    14.467 |   14.376 |      -0.63% |
|   851 |    18.352 |   17.345 |      -5.49% |
|  1021 |    22.576 |   21.702 |      -3.87% |
|  1024 |    20.522 |   20.379 |      -0.70% |
|  1225 |    26.073 |   26.040 |      -0.13% |
|  1470 |    31.590 |   31.067 |      -1.65% |
|  1764 |    38.749 |   37.237 |      -3.90% |
|  2116 |    48.792 |   46.492 |      -4.71% |
|  2540 |    53.682 |   51.351 |      -4.34% |
|  3048 |    61.613 |   63.193 |      +2.57% |
|  3657 |    71.411 |   71.427 |      +0.02% |
|  4096 |    81.516 |   81.684 |      +0.21% |

</details>

<details>
<summary>Matched reference comparison at all 22 curated sizes, CPU ns/hash</summary>

| Bytes | Fambo before | Fambo after |   dumbo |  mumbo | rapidhash | tembo_3_4 | tembo_4_4 |    xxh3 |
| ----: | -----------: | ----------: | ------: | -----: | --------: | --------: | --------: | ------: |
|     1 |        1.470 |       1.469 |   1.119 |  1.654 |     1.505 |     1.385 |     1.492 |   1.000 |
|     3 |        1.484 |       1.487 |   1.542 |  1.836 |     1.500 |     1.334 |     1.503 |   0.998 |
|     5 |        1.424 |       1.439 |   1.039 |  1.472 |     1.393 |     1.284 |     1.467 |   0.902 |
|     7 |        1.437 |       1.434 |   1.018 |  1.470 |     1.408 |     1.283 |     1.468 |   0.913 |
|     8 |        1.384 |       1.383 |   1.024 |  1.647 |     1.379 |     1.293 |     1.388 |   0.906 |
|    11 |        1.472 |       1.471 |   2.069 |  1.648 |     1.385 |     1.274 |     1.390 |   0.785 |
|    15 |        1.470 |       1.470 |   1.630 |  1.652 |     1.382 |     1.291 |     1.390 |   0.797 |
|    16 |        1.471 |       1.473 |   1.605 |  1.656 |     1.383 |     1.279 |     1.385 |   0.796 |
|    19 |        1.658 |       1.659 |   2.456 |  1.661 |     1.691 |     1.495 |     1.670 |   1.750 |
|    22 |        1.660 |       1.660 |   2.016 |  1.659 |     1.675 |     1.495 |     1.674 |   1.771 |
|    27 |        1.660 |       1.659 |   2.871 |  1.658 |     1.692 |     1.487 |     1.669 |   1.784 |
|    32 |        1.660 |       1.659 |   2.472 |  1.658 |     1.678 |     1.495 |     1.657 |   1.790 |
|    38 |        1.963 |       1.962 |   2.948 |  2.205 |     1.965 |     1.756 |     1.989 |   2.906 |
|    47 |        1.964 |       1.962 |   3.527 |  2.193 |     1.999 |     1.768 |     1.993 |   2.905 |
|    48 |        1.964 |       1.964 |   3.554 |  2.199 |     1.980 |     2.293 |     1.982 |   2.866 |
|    63 |        2.271 |       2.270 |   4.577 |  2.354 |     2.392 |     2.307 |     2.343 |   2.885 |
|    64 |        3.086 |       2.269 |   4.582 |  2.370 |     2.389 |     2.306 |     3.064 |   2.882 |
|   127 |        4.205 |       4.210 |   9.792 |  4.495 |     3.973 |     3.848 |     4.687 |   4.733 |
|   128 |        4.082 |       4.081 |   9.611 |  5.502 |     3.939 |     3.869 |     4.411 |   4.713 |
|   256 |        6.203 |       6.174 |  22.950 |  7.909 |     6.642 |     6.033 |     6.416 |  52.470 |
|  1024 |       20.522 |      20.379 | 119.473 | 22.668 |    20.038 |    22.324 |    21.101 |  97.989 |
|  4096 |       81.516 |      81.684 | 540.214 | 81.465 |    74.010 |    97.270 |    85.914 | 306.828 |

</details>

#### Short bounded throughput

![Short throughput, Linux / 9950X / GCC 15.2.0](fambo_tuning_20261228/linux-gcc-short.svg)

| Maximum bytes | Before GiB/s | After GiB/s | Throughput change |
| ------------: | -----------: | ----------: | ----------------: |
|             8 |        2.278 |       2.287 |            +0.43% |
|            12 |        3.960 |       3.927 |            -0.85% |
|            16 |        5.495 |       5.503 |            +0.14% |
|            23 |        6.954 |       6.928 |            -0.37% |
|            31 |        8.450 |       8.446 |            -0.04% |
|            38 |        8.178 |       8.234 |            +0.68% |
|            53 |        9.129 |       9.154 |            +0.27% |
|            80 |        9.040 |       9.066 |            +0.28% |
|           128 |        9.182 |       9.131 |            -0.55% |

#### Web bounded throughput

![Web throughput, Linux / 9950X / GCC 15.2.0](fambo_tuning_20261228/linux-gcc-web.svg)

| Maximum bytes | Before GiB/s | After GiB/s | Throughput change |
| ------------: | -----------: | ----------: | ----------------: |
|            15 |        4.481 |       4.512 |            +0.68% |
|            28 |        7.848 |       7.860 |            +0.15% |
|            45 |       12.317 |      12.320 |            +0.02% |
|            75 |       14.871 |      14.922 |            +0.35% |
|           120 |       16.529 |      16.641 |            +0.68% |
|           220 |       18.003 |      18.037 |            +0.19% |
|           512 |       19.547 |      19.639 |            +0.47% |
|          2048 |       22.468 |      22.505 |            +0.17% |
|          4096 |       22.254 |      22.275 |            +0.10% |

<!-- END FAMBO FULL RESULTS -->

## Tembo learnings

- Lane count affects short-key transitions, dependency depth, and register pressure.
  A larger lane count does not establish either better performance or better quality.
- The published clean Tembo configurations are `tembo_3_4` and `tembo_4_4`, both
  with secret loop initialization disabled. Other parameter choices need their
  own quality validation.
- Three lanes reduce work at some medium lengths but enter the bulk tier earlier.
  They lose long-input throughput on both measured CPUs.
- Eight lanes expose more parallelism on Apple M5 but increase register pressure
  on x86-64. An experimental eight-lane Fambo variant with four bulk constants and
  distinct initial states reduced 4 KiB time by 25.9% on M5, increased it by 44.3%
  with Linux Clang, and reduced it by 5.0% with Linux GCC. It was rejected before
  full quality testing.
  The Linux Clang disassembly keeps four extra lane states in SIMD registers,
  adding packing and scalar extraction around each iteration's scalar `mulx`
  instructions. The retained assembly shows this register-allocation cost.
- Moving the final pointer, preloading tail words, grouping multiplication results,
  and explicitly unrolling the loop did not produce a consistent cross-platform
  improvement. Some improved bulk measurements while slowing medium inputs.
- Independent medium-key mixes did not improve the repeated-call throughput
  benchmark sufficiently to justify changing their hash values.
- Bulk entry and bulk iteration bounds serve different purposes. Delaying entry
  until the input exceeds one window helps exactly 64 bytes. Also delaying the
  final iteration changes larger inputs and introduces regressions.

## Measurement method

Native systems: Apple M5 Pro/macOS arm64 and AMD Ryzen 9 9950X/Linux x86-64.
Prototype sweeps use provisioned LLVM 23.1.5 on macOS, provisioned LLVM 23.1.7
on Linux, and GCC 15.2.0 on Linux. Explicit architecture flags are `-mcpu=apple-m5`
and `-march=znver5`, respectively, with C++23 and `-O3`.

Each prototype sweep interleaves candidates in randomized order for nine
repetitions per length. The summary is the mean of the fastest three repetitions.
An optimizer barrier prevents folding away the input or result. These independent
calls measure throughput expressed as ns/hash, rather than dependency-chain
latency. Linux sweeps pin to CPU 0. Both hosts are shared and use frequency scaling.

Output-preserving candidates are checked against the baseline across every length
from 0 through 8,192, eight input alignments, and independently generated seeds:
65,544 cases per candidate. The selected change additionally tests every input
byte at the boundaries around 64, 128, and 256 bytes, all eight alignments, and
three seeds, plus compile-time/runtime agreement at those boundaries.

Final comparisons use `//mbo/hash:hash_benchmark`, retaining its exact-size cases
and its bounded Short and Web key distributions. The complete non-cryptographic
quality battery uses the existing pinned SMHasher3 build and the actual Fambo
header. The benchmark output and quality log provide separate performance and
distribution evidence.

Baseline and candidate executables alternate in randomized order over nine rounds.
Each round uses `--benchmark_repetitions=1 --benchmark_min_time=0.05s
--benchmark_min_warmup_time=0.01 --benchmark_enable_random_interleaving=true`.
Each case therefore has nine raw observations per executable. The published table
uses CPU time, with no aggregate rows taken from Google Benchmark. Baseline and
candidate use identical compiler, standard library, and architecture flags within
each comparison. The Clang Linux build uses the cached toolchains_llvm distribution
through the native compiler rule; it records libstdc++ 16. The GCC build records
libstdc++ 15. macOS records libc++ 22.1.6.

The 22 original exact-size cases and all 18 bounded-distribution cases are reused.
The additional 42 exact sizes use the same retained executable SHA-256 checksums
with `MBO_HASH_BENCHMARK_FULL=1`. The generator verifies artifact hashes, binary
identity, host, compiler, standard library, and complete size coverage before
combining these compatible campaigns. Every resulting before/after case has nine
observations. The independent GCC confirmation is kept as a separate campaign.

Mumbo, Dumbo, Tembo 3/4 and 4/4, rapidhash, and XXH3 reference curves use all 22
curated sizes and all Short/Web bounds. Matching macOS and GCC reference runs are
reused with their recorded 0.02s minimum time and 0.01s warmup. The additional
Linux Clang reference run uses 0.05s and 0.01s, respectively. All references use
the same baseline executable and compiler as their corresponding Fambo pair.

## Retained evidence and reproduction

- [macOS raw rounds and provenance](fambo_tuning_20261228/macos.json.xz).
- [Linux Clang raw rounds and provenance](fambo_tuning_20261228/linux-clang.json.xz).
- [Linux GCC raw rounds and provenance](fambo_tuning_20261228/linux-gcc.json.xz).
- Dense-size additions: [macOS](fambo_tuning_20261228/macos-full.json.xz),
  [Linux Clang](fambo_tuning_20261228/linux-clang-full.json.xz), and
  [Linux GCC](fambo_tuning_20261228/linux-gcc-full.json.xz).
- Reference observations: [macOS](fambo_tuning_20261228/macos-reference.json.xz),
  [Linux Clang](fambo_tuning_20261228/linux-clang-reference.json.xz), and
  [Linux GCC](fambo_tuning_20261228/linux-gcc-reference.json.xz).
- [Independent GCC confirmation](fambo_tuning_20261228/linux-gcc-confirmation.json.xz).
- [Complete per-case summary](fambo_tuning_20261228/summary.csv).
- [Short/Web throughput summary](fambo_tuning_20261228/throughput.csv),
  [reference summary](fambo_tuning_20261228/references.csv), and
  [confirmation summary](fambo_tuning_20261228/confirmation.csv).
- [Prototype kernels, sweep harnesses, CSVs, and paired runner](fambo_tuning_20261228/screening.tar.xz).
- [Full SMHasher3 log: PASS 188/188](fambo_tuning_20261228/quality.log.xz).
- [Little-endian verification](fambo_tuning_20261228/verify-pinned-le.log.xz) and
  [big-endian verification](fambo_tuning_20261228/verify-pinned-be.log.xz).

The compressed JSON retains every original Google Benchmark result with its
outer round index, plus executable and Fambo-header SHA-256 checksums, source
commits, commands, timestamps, compiler, and host context. The candidate executable
is built from `042fcfe31922bc202c66ec558531f04be11cb483`; subsequent changes add
measurement artifacts, report tests, and release-site documentation. Regenerate the CSV,
this report's embedded tables, all 13 SVG charts, and the analysis directly from those raw rounds:

```sh
python3 mbo/hash/measurements/fambo_tuning_20261228/generate.py
python3 -m unittest discover -s mbo/hash/measurements/fambo_tuning_20261228 -p '*_test.py'
```

To repeat the final comparison, build and retain the baseline and candidate
`//mbo/hash:hash_benchmark` executables separately with `-c opt`. Use
`--config=clang --config=opt_apple_m5` for macOS, `--config=opt_zen5` for Linux GCC,
or that architecture config with `--repo_env=CC=/path/to/clang
--repo_env=CXX=/path/to/clang++` for native Linux Clang. The archived `compare.py`
accepts `--baseline`, `--candidate`, and `--output` paths and runs the paired rounds.
Set `MBO_HASH_BENCHMARK_FULL=1` when running it for a fresh complete sweep. The
archived `fill_full_sizes.py` adds missing dense cases to an existing artifact
after verifying that the retained binary checksums match. It records the complete
registered size list and the additional cases. The archived `confirm_gcc.py` runs
the separate seven-size confirmation with a different run-order seed.
The archived `generate_variants.py` accepts a baseline checkout path and an output
directory to reproduce the prototype kernels; compile the retained sweep harness
against that checkout with the architecture flags above.

SMHasher3 source revision: `6ab4343396fbe0f7a1c7ac4f01d0eb9acffe4202`. The final
run compiles the committed plugin against the actual committed Fambo header with
GCC 15.2.0, reusing the existing GCC 13-built SMHasher3 test libraries. Both pinned
verification values pass: LE `0x21DDC79E`, BE `0xE761621E`. The complete battery
passes all 188 tests in 333 seconds. Use the repository's
`build_smhasher3.sh` and `hash_benchmark_report.py smhasher --algos fambo` for a
fresh build and run.

## Native test validation

Both full Bazel suites pass 210 tests and skip the configured
`//mbo/json:json_require_exceptions_test`. The retained
[macOS log](fambo_tuning_20261228/macos-tests.log.xz),
[Linux log](fambo_tuning_20261228/linux-tests.log.xz), and
[validation commands](fambo_tuning_20261228/validation.json) identify the tested
source and configurations. Linux uses GCC 15.2.0 and explicit local repository
overrides for the cached LLVM 23.1.7 and LLVM 22.1.8 distributions because the
host's disk quota blocked downloads. These distributions supply build-time tools;
CI verifies the checked-in toolchain configuration separately. The report test
also validates all retained rounds and the report's generated tables through Bazel.
