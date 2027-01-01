// SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
// SPDX-License-Identifier: Apache-2.0
// Generated matched Next6/Next7 dense experiments; std::string conversions inside timed loops.
#include <concepts>
#include <cstdint>
#include <random>
#include <string>
#include <string_view>
#include <tuple>
#include <vector>

#include "benchmark/benchmark.h"
#include "mbo/hash/hash_extra.h"
#include "mbo/hash/hash_test_util.h"
#include "mbo/hash/measurements/fambo_dual_loop_20261231/bulk_loop.h"
#include "mbo/hash/measurements/fambo_dual_loop_20261231/prepared_loop.h"
#include "mbo/hash/measurements/fambo_dual_loop_20261231/split_fold.h"
#include "mbo/hash/measurements/fambo_fuse_20261231/fambo_fuse_domain.h"
#include "mbo/hash/measurements/fambo_fuse_20261231/fambo_fuse_lean.h"
#include "mbo/hash/measurements/fambo_search_20261230/fambo_candidate.h"
#include "mbo/hash/measurements/fambo_search_20261230/workloads.h"
#include "mbo/hash/measurements/tembo5_optimization_20261231/tembo5_layout.h"

namespace mbo::hash::measurements::fambo_search {
inline constexpr auto kExactSizes = std::to_array<std::size_t>(
    {1,       2,         3,        4,       5,       6,       7,       8,       9,       10,      11,      12,
     13,      14,        15,       16,      17,      18,      19,      20,      21,      22,      23,      24,
     25,      26,        27,       28,      29,      30,      31,      32,      33,      34,      35,      36,
     37,      38,        39,       40,      41,      42,      43,      44,      45,      46,      47,      48,
     49,      50,        51,       52,      53,      54,      55,      56,      57,      58,      59,      60,
     61,      62,        63,       64,      66,      67,      69,      72,      75,      77,      79,      80,
     83,      85,        87,       89,      91,      95,      96,      97,      99,      102,     104,     107,
     111,     112,       113,      114,     117,     120,     123,     127,     128,     132,     137,     143,
     146,     150,       153,      157,     161,     165,     171,     178,     184,     191,     192,     193,
     198,     204,       210,      216,     223,     224,     225,     231,     237,     246,     256,     263,
     270,     277,       285,      287,     288,     289,     300,     311,     323,     335,     336,     337,
     342,     352,       362,      372,     383,     384,     385,     397,     410,     428,     437,     447,
     448,     449,       464,      479,     480,     481,     492,     511,     512,     513,     524,     536,
     559,     560,       561,      575,     576,     577,     591,     615,     640,     655,     671,     672,
     673,     688,       704,      709,     737,     767,     768,     769,     783,     784,     785,     808,
     832,     851,       863,      864,     865,     895,     896,     897,     928,     960,     983,     1'007,
     1'008,   1'009,     1'021,    1'023,   1'024,   1'025,   1'056,   1'088,   1'119,   1'151,   1'152,   1'153,
     1'184,   1'216,     1'225,    1'252,   1'280,   1'311,   1'343,   1'344,   1'345,   1'376,   1'408,   1'470,
     1'472,   1'535,     1'536,    1'537,   1'600,   1'664,   1'728,   1'764,   1'791,   1'792,   1'793,   1'856,
     1'920,   1'984,     2'048,    2'112,   2'116,   2'176,   2'240,   2'304,   2'368,   2'432,   2'496,   2'540,
     2'560,   2'624,     2'688,    2'752,   2'816,   2'880,   2'944,   3'008,   3'048,   3'072,   3'136,   3'200,
     3'264,   3'328,     3'392,    3'456,   3'520,   3'584,   3'648,   3'657,   3'712,   3'776,   3'840,   3'904,
     3'968,   4'032,     4'096,    4'277,   4'371,   4'467,   4'565,   4'665,   4'871,   4'978,   5'087,   5'312,
     5'547,   5'669,     5'793,    6'049,   6'182,   6'317,   6'455,   6'597,   6'889,   7'194,   7'512,   7'677,
     7'845,   8'192,     8'554,    8'741,   8'933,   9'129,   9'329,   9'742,   10'173,  10'396,  10'624,  11'094,
     11'585,  11'839,    12'098,   12'363,  12'634,  13'193,  13'777,  14'079,  14'387,  14'702,  15'024,  15'689,
     16'033,  16'384,    17'109,   17'484,  17'867,  18'658,  19'484,  20'346,  20'792,  21'247,  21'712,  22'188,
     23'170,  23'677,    24'196,   25'267,  25'820,  26'386,  27'554,  28'157,  28'774,  29'404,  30'048,  30'706,
     31'379,  32'768,    33'486,   34'219,  34'968,  35'734,  37'316,  38'968,  40'693,  41'584,  42'495,  44'376,
     45'348,  46'341,    47'356,   48'393,  50'535,  52'772,  53'928,  55'109,  56'316,  57'549,  58'809,  60'097,
     61'413,  62'758,    65'536,   66'971,  68'438,  69'937,  71'468,  74'632,  77'936,  79'643,  81'387,  84'990,
     86'851,  88'753,    92'682,   96'785,  101'070, 103'283, 105'545, 107'856, 110'218, 112'632, 115'098, 117'618,
     120'194, 125'515,   131'072,  136'875, 139'872, 142'935, 149'263, 152'532, 155'872, 162'773, 166'337, 169'980,
     177'505, 181'392,   185'364,  189'423, 193'571, 202'141, 211'090, 215'712, 220'436, 230'195, 235'236, 240'387,
     245'651, 251'030,   262'144,  273'750, 279'744, 285'870, 292'130, 298'527, 305'064, 311'744, 325'546, 339'959,
     355'010, 362'784,   370'728,  378'846, 387'142, 404'282, 422'181, 440'872, 450'526, 460'391, 480'774, 491'302,
     502'060, 524'288,   547'500,  559'489, 571'740, 584'259, 597'053, 610'127, 623'487, 651'091, 679'917, 694'805,
     710'020, 741'455,   757'691,  774'282, 791'237, 808'563, 844'361, 862'850, 881'744, 901'052, 920'782, 940'945,
     961'549, 1'004'120, 1'048'576});
}  // namespace mbo::hash::measurements::fambo_search

namespace search = mbo::hash::measurements::fambo_search;
using search::benchmark_internal::Workload;

// These references forward directly to the existing kernels with identical values.
struct InlineRapidReference {
#if defined(__GNUC__) || defined(__clang__)
  [[gnu::always_inline, gnu::flatten]]
#endif
  static constexpr std::uint64_t GetHash64(std::string_view key, std::uint64_t seed) noexcept {
#if defined(__clang__)
    [[clang::always_inline]]
#endif
    return mbo::hash::rapidhash::GetHash64(key, seed);
  }
};

struct InlineFamboReference {
#if defined(__GNUC__) || defined(__clang__)
  [[gnu::always_inline, gnu::flatten]]
#endif
  static constexpr std::uint64_t GetHash64(std::string_view key, std::uint64_t seed) noexcept {
#if defined(__clang__)
    [[clang::always_inline]]
#endif
    return mbo::hash::fambo::GetHash64(key, seed);
  }
};

template<std::uint64_t kLanes, std::uint64_t kConstants, mbo::hash::tembo::LaneReduction kReduction>
struct InlineTemboReference {
#if defined(__GNUC__) || defined(__clang__)
  [[gnu::always_inline, gnu::flatten]]
#endif
  static constexpr std::uint64_t GetHash64(std::string_view key, std::uint64_t seed) noexcept {
#if defined(__clang__)
    [[clang::always_inline]]
#endif
    return mbo::hash::tembo::GetHash64<
        kLanes, kConstants, false, mbo::hash::tembo::Algorithm<kLanes, kConstants>::kSeedLengthMixing, kReduction>(
        key, seed);
  }
};

constexpr std::uint64_t kSeed = 5'381;

std::uint64_t RuntimeSeed() {
  std::uint64_t seed = kSeed;
  benchmark::DoNotOptimize(seed);
  return seed;
}
#ifdef MBO_FAMBO_RUNTIME_SEED
constexpr bool kRuntimeSeed = true;
#else
constexpr bool kRuntimeSeed = false;
#endif
template<typename Algo>
void BmHash64(benchmark::State& state) {
  const auto length = static_cast<std::size_t>(state.range(0));
  std::mt19937_64 rng(0x1234);
  std::string data = search::benchmark_internal::Bytes(rng, length);
  benchmark::DoNotOptimize(data);  // Escape input metadata before timing; apply equally to every algorithm.
  for (const auto _ : state) {
    if constexpr (kRuntimeSeed) {
      if constexpr (Algo::kBits == 128) {
        benchmark::DoNotOptimize(Algo::GetHash128(data, RuntimeSeed()));
      } else {
        benchmark::DoNotOptimize(Algo::GetHash64(data, RuntimeSeed()));
      }
    } else {
      if constexpr (Algo::kBits == 128) {
        benchmark::DoNotOptimize(Algo::GetHash128(data, kSeed));
      } else {
        benchmark::DoNotOptimize(Algo::GetHash64(data, kSeed));
      }
    }
  }
  state.SetBytesProcessed(state.iterations() * static_cast<std::int64_t>(length));
  state.SetLabel(std::string(Algo::Name()));
}

template<typename Algo>
void BmHash64Throughput(benchmark::State& state, const Workload& input) {
  const auto& keys = input.keys;
  std::int64_t total_bytes = 0;
  for (const std::string& key : keys) {
    total_bytes += static_cast<std::int64_t>(key.size());
  }
  std::size_t counter = 0;
  for (const auto _ : state) {
    const auto seed = [&] {
      if constexpr (kRuntimeSeed) {
        return RuntimeSeed();
      } else {
        return kSeed;
      }
    }();
    if constexpr (Algo::kBits == 128) {
      // NOLINTNEXTLINE(*-avoid-unchecked-container-access): the power-of-two mask bounds the timed lookup.
      benchmark::DoNotOptimize(Algo::GetHash128(keys[counter++ & 1'023], seed));
    } else {
      // NOLINTNEXTLINE(*-avoid-unchecked-container-access): the power-of-two mask bounds the timed lookup.
      benchmark::DoNotOptimize(Algo::GetHash64(keys[counter++ & 1'023], seed));
    }
  }
  state.SetItemsProcessed(state.iterations());
  state.SetBytesProcessed(state.iterations() * (total_bytes / 1'024));
  state.SetLabel(std::string(Algo::Name()));
}

template<typename Algo>
void Register(const std::vector<Workload>& workloads) {
  const auto name = std::string(Algo::Name());
  const auto prefix = "BmHash" + std::to_string(Algo::kBits);
  auto exact_name = prefix;
  exact_name.append("<").append(name).append(">");
  auto* exact = benchmark::RegisterBenchmark(exact_name, BmHash64<Algo>);
  for (const auto size : search::kExactSizes) {
    exact->Arg(static_cast<std::int64_t>(size));
  }
  for (const auto& workload : workloads) {
    if (workload.name == "exact") {
      continue;
    }
    const auto* input = &workload;
    auto label = prefix;
    label.append("Throughput<").append(name).append(">/");
    label.append(workload.name).append(":").append(std::to_string(workload.bound));
    benchmark::RegisterBenchmark(label, [input](benchmark::State& state) { BmHash64Throughput<Algo>(state, *input); });
  }
}

struct Desc0 : mbo::hash::rapidhash::Algorithm {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "rapidhash"; }
};

struct Desc1 : InlineRapidReference {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "rapid_inline"; }
};

struct Desc2 : mbo::hash::fambo::Algorithm {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "fambo"; }
};

struct Desc3 : InlineFamboReference {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "fambo_inline"; }
};

struct Desc4 : InlineTemboReference<4, 4, mbo::hash::tembo::LaneReduction::kXor> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "tembo4_inline"; }
};

struct Desc5 : InlineTemboReference<5, 4, mbo::hash::tembo::LaneReduction::kMultiply> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "tembo5_inline"; }
};

struct Desc6 : InlineTemboReference<7, 4, mbo::hash::tembo::LaneReduction::kXor> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "tembo7_inline"; }
};

struct Desc7 : ::mbo::hash::measurements::fambo_search::FamboNext6 {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "fambo_next6"; }
};

struct Desc8 : ::mbo::hash::measurements::fambo_search::FamboNext7 {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "fambo_next7"; }
};

struct Desc9 : ::mbo::hash::measurements::fambo_search::FamboNext7Add {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "fambo_next7_add"; }
};

struct Desc10 : ::mbo::hash::measurements::fambo_search::FamboNext7Scale {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "fambo_next7_scale"; }
};

struct Desc11 : std::tuple_element_t<0, mbo::hash::algo::AllAlgorithms> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "dumbo"; }
};

struct Desc12 : std::tuple_element_t<2, mbo::hash::algo::AllAlgorithms> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "mumbo"; }
};

struct Desc13 : std::tuple_element_t<2, mbo::hash::algo::AllAlgorithms> {
  static constexpr int kBits = 128;

  static constexpr std::string_view Name() { return "jumbo"; }
};

struct Desc14 : std::tuple_element_t<3, mbo::hash::algo::AllAlgorithms> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "fnv1a"; }
};

struct Desc15 : std::tuple_element_t<4, mbo::hash::algo::AllAlgorithms> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "xxh64"; }
};

struct Desc16 : std::tuple_element_t<5, mbo::hash::algo::AllAlgorithms> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "xxh3"; }
};

struct Desc17 : std::tuple_element_t<5, mbo::hash::algo::AllAlgorithms> {
  static constexpr int kBits = 128;

  static constexpr std::string_view Name() { return "xxh3_128"; }
};

struct Desc18 : std::tuple_element_t<7, mbo::hash::algo::AllAlgorithms> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "siphash24"; }
};

struct Desc19 : std::tuple_element_t<8, mbo::hash::algo::AllAlgorithms> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "murmur3"; }
};

struct Desc20 : std::tuple_element_t<8, mbo::hash::algo::AllAlgorithms> {
  static constexpr int kBits = 128;

  static constexpr std::string_view Name() { return "murmur3_128"; }
};

struct Desc21 : std::tuple_element_t<9, mbo::hash::algo::AllAlgorithms> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "tembo_3_4"; }
};

struct Desc22 : std::tuple_element_t<10, mbo::hash::algo::AllAlgorithms> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "tembo_4_4"; }
};

struct Desc23 : std::tuple_element_t<11, mbo::hash::algo::AllAlgorithms> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "tembo_5_4"; }
};

struct Desc24 : std::tuple_element_t<12, mbo::hash::algo::AllAlgorithms> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "tembo_6_4"; }
};

struct Desc25 : std::tuple_element_t<13, mbo::hash::algo::AllAlgorithms> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "tembo_7_4"; }
};

struct Desc26 : std::tuple_element_t<14, mbo::hash::algo::AllAlgorithms> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "tembo_8_4"; }
};

struct Desc27 : std::tuple_element_t<15, mbo::hash::algo::AllAlgorithms> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "tembo_12_4"; }
};

struct Desc28 : std::tuple_element_t<16, mbo::hash::algo::AllAlgorithms> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "tembo_16_4"; }
};

struct Desc29 : std::tuple_element_t<17, mbo::hash::algo::AllAlgorithms> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "tembo_8_8"; }
};

struct Desc30 : std::tuple_element_t<18, mbo::hash::algo::AllAlgorithms> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "tembo_12_8"; }
};

struct Desc31 : std::tuple_element_t<19, mbo::hash::algo::AllAlgorithms> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "tembo_16_8"; }
};

struct Desc32 : mbo::hash::algo::TemboXorHash<3, 4> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "tembo_3_4_X"; }
};

struct Desc33 : mbo::hash::algo::TemboXorHash<4, 4> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "tembo_4_4_X"; }
};

struct Desc34 : mbo::hash::algo::TemboXorHash<5, 4> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "tembo_5_4_X"; }
};

struct Desc35 : mbo::hash::algo::TemboXorHash<6, 4> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "tembo_6_4_X"; }
};

struct Desc36 : mbo::hash::algo::TemboXorHash<7, 4> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "tembo_7_4_X"; }
};

struct Desc37 : mbo::hash::algo::TemboXorHash<8, 4> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "tembo_8_4_X"; }
};

struct Desc38 : mbo::hash::algo::TemboXorHash<8, 8> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "tembo_8_8_X"; }
};

struct Desc39 : mbo::hash::algo::TemboXorHash<12, 4> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "tembo_12_4_X"; }
};

struct Desc40 : mbo::hash::algo::TemboXorHash<12, 8> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "tembo_12_8_X"; }
};

struct Desc41 : mbo::hash::algo::TemboXorHash<16, 4> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "tembo_16_4_X"; }
};

struct Desc42 : mbo::hash::algo::TemboXorHash<16, 8> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "tembo_16_8_X"; }
};

struct Desc43 : mbo::hash::algo::TemboHash<3, 4, false, mbo::hash::tembo::SeedLengthMixing::kEnabled> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "tembo_3_4_L"; }
};

struct Desc44 : mbo::hash::algo::TemboHash<4, 4, false, mbo::hash::tembo::SeedLengthMixing::kEnabled> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "tembo_4_4_L"; }
};

struct Desc45 : mbo::hash::algo::TemboHash<5, 4, false, mbo::hash::tembo::SeedLengthMixing::kEnabled> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "tembo_5_4_L"; }
};

struct Desc46 : mbo::hash::fambo::Algorithm {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "fambo_api"; }
};

struct Desc47 : mbo::hash::measurements::fambo_finalists::Fambo6Unroll1 {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "fambo6_u1"; }
};

struct Desc48 : mbo::hash::measurements::fambo_finalists::Fambo7Unroll1 {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "fambo7_u1"; }
};

struct Desc49 : mbo::hash::measurements::fambo_tembo_layout::FamboNext5Unroll1 {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "fambo_next5_u1"; }
};

struct Desc50 : mbo::hash::measurements::fambo_tembo_layout::FamboNext5Unroll4 {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "fambo_next5_u4"; }
};

struct Desc51 : mbo::hash::measurements::fambo_tembo_layout::Tembo5FlatUnroll1 {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "tembo5_flat_u1"; }
};

struct Desc52 : mbo::hash::measurements::tembo5_optimization::Tembo5LeanShort {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "tembo5_lean_short"; }
};

struct Desc53 : mbo::hash::measurements::tembo5_optimization::Tembo5EndBulk {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "tembo5_end_bulk"; }
};

struct Desc54 : mbo::hash::measurements::tembo5_optimization::Tembo5EndLarge {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "tembo5_end_large"; }
};

struct Desc55 : mbo::hash::measurements::tembo5_optimization::Tembo5PreloadFinal {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "tembo5_preload_final"; }
};

struct Desc56 : mbo::hash::measurements::tembo5_optimization::Tembo5OutlineBulk {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "tembo5_outline_bulk"; }
};

struct Desc57
    : mbo::hash::measurements::fambo_fuse::fuse_internal::DomainAlgorithm<
          mbo::hash::measurements::fambo_fuse::fuse_internal::DomainOptions{
              .mode = 6,
              .left_secret = 10,
              .right_secret = 11,
              .first_rotation = 13,
              .second_rotation = 37,
              .preserve_short = true}> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "fambo_fuse_d211s"; }
};

struct Desc58
    : mbo::hash::measurements::fambo_fuse::fuse_internal::LeanAlgorithm<
          mbo::hash::measurements::fambo_fuse::fuse_internal::LeanOptions{
              .pairs = 3,
              .right_secret = 40,
              .first_rotation = 23,
              .second_rotation = 41,
              .length_mode = 0}> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "fambo_fuse_l102"; }
};

struct Desc59
    : ::mbo::hash::measurements::fambo_dual_loop::bulk_internal::
          Algorithm<6, 2, ::mbo::hash::measurements::fambo_dual_loop::bulk_internal::LoopKind::kLength> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f6_loop_u2"; }
};

struct Desc60
    : ::mbo::hash::measurements::fambo_dual_loop::bulk_internal::
          Algorithm<6, 3, ::mbo::hash::measurements::fambo_dual_loop::bulk_internal::LoopKind::kLength> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f6_loop_u3"; }
};

struct Desc61
    : ::mbo::hash::measurements::fambo_dual_loop::bulk_internal::
          Algorithm<6, 4, ::mbo::hash::measurements::fambo_dual_loop::bulk_internal::LoopKind::kLength> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f6_loop_u4"; }
};

struct Desc62
    : ::mbo::hash::measurements::fambo_dual_loop::bulk_internal::
          Algorithm<6, 2, ::mbo::hash::measurements::fambo_dual_loop::bulk_internal::LoopKind::kPointer> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f6_ptr_u2"; }
};

struct Desc63
    : ::mbo::hash::measurements::fambo_dual_loop::bulk_internal::
          Algorithm<6, 3, ::mbo::hash::measurements::fambo_dual_loop::bulk_internal::LoopKind::kPointer> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f6_ptr_u3"; }
};

struct Desc64
    : ::mbo::hash::measurements::fambo_dual_loop::bulk_internal::
          Algorithm<6, 4, ::mbo::hash::measurements::fambo_dual_loop::bulk_internal::LoopKind::kPointer> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f6_ptr_u4"; }
};

struct Desc65
    : ::mbo::hash::measurements::fambo_dual_loop::bulk_internal::
          Algorithm<6, 2, ::mbo::hash::measurements::fambo_dual_loop::bulk_internal::LoopKind::kBiased> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f6_bias_u2"; }
};

struct Desc66
    : ::mbo::hash::measurements::fambo_dual_loop::bulk_internal::
          Algorithm<6, 3, ::mbo::hash::measurements::fambo_dual_loop::bulk_internal::LoopKind::kBiased> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f6_bias_u3"; }
};

struct Desc67
    : ::mbo::hash::measurements::fambo_dual_loop::bulk_internal::
          Algorithm<6, 4, ::mbo::hash::measurements::fambo_dual_loop::bulk_internal::LoopKind::kBiased> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f6_bias_u4"; }
};

struct Desc68
    : ::mbo::hash::measurements::fambo_dual_loop::bulk_internal::
          Algorithm<6, 2, ::mbo::hash::measurements::fambo_dual_loop::bulk_internal::LoopKind::kBorrow> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f6_borrow_u2"; }
};

struct Desc69
    : ::mbo::hash::measurements::fambo_dual_loop::bulk_internal::
          Algorithm<6, 3, ::mbo::hash::measurements::fambo_dual_loop::bulk_internal::LoopKind::kBorrow> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f6_borrow_u3"; }
};

struct Desc70
    : ::mbo::hash::measurements::fambo_dual_loop::bulk_internal::
          Algorithm<6, 4, ::mbo::hash::measurements::fambo_dual_loop::bulk_internal::LoopKind::kBorrow> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f6_borrow_u4"; }
};

struct Desc71 : ::mbo::hash::measurements::fambo_dual_loop::split_fold_internal::Algorithm<6, 32, false> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f6_split_c1"; }
};

struct Desc72 : ::mbo::hash::measurements::fambo_dual_loop::split_fold_internal::Algorithm<6, 48, false> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f6_split_c2"; }
};

struct Desc73 : ::mbo::hash::measurements::fambo_dual_loop::split_fold_internal::Algorithm<6, 56, false> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f6_split_c3"; }
};

struct Desc74 : ::mbo::hash::measurements::fambo_dual_loop::split_fold_internal::Algorithm<6, 63, false> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f6_split_c6"; }
};

struct Desc75 : ::mbo::hash::measurements::fambo_dual_loop::split_fold_internal::Algorithm<6, 32, true> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f6_split_e1"; }
};

struct Desc76 : ::mbo::hash::measurements::fambo_dual_loop::split_fold_internal::Algorithm<6, 48, true> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f6_split_e2"; }
};

struct Desc77 : ::mbo::hash::measurements::fambo_dual_loop::split_fold_internal::Algorithm<6, 56, true> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f6_split_e3"; }
};

struct Desc78 : ::mbo::hash::measurements::fambo_dual_loop::split_fold_internal::Algorithm<6, 63, true> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f6_split_e6"; }
};

struct Desc79 : ::mbo::hash::measurements::fambo_dual_loop::split_fold_internal::Algorithm<6, 63, true, true> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f6_split_e6_borrow"; }
};

struct Desc80 : ::mbo::hash::measurements::fambo_dual_loop::prepared_internal::Algorithm<6, 2, false> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f6_ready_c2"; }
};

struct Desc81 : ::mbo::hash::measurements::fambo_dual_loop::prepared_internal::Algorithm<6, 3, false> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f6_ready_c3"; }
};

struct Desc82 : ::mbo::hash::measurements::fambo_dual_loop::prepared_internal::Algorithm<6, 4, false> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f6_ready_c4"; }
};

struct Desc83 : ::mbo::hash::measurements::fambo_dual_loop::prepared_internal::Algorithm<6, 8, false> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f6_ready_c8"; }
};

struct Desc84 : ::mbo::hash::measurements::fambo_dual_loop::prepared_internal::Algorithm<6, 2, true> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f6_ready_e2"; }
};

struct Desc85 : ::mbo::hash::measurements::fambo_dual_loop::prepared_internal::Algorithm<6, 3, true> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f6_ready_e3"; }
};

struct Desc86 : ::mbo::hash::measurements::fambo_dual_loop::prepared_internal::Algorithm<6, 4, true> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f6_ready_e4"; }
};

struct Desc87 : ::mbo::hash::measurements::fambo_dual_loop::prepared_internal::Algorithm<6, 8, true> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f6_ready_e8"; }
};

struct Desc88 : ::mbo::hash::measurements::fambo_dual_loop::prepared_internal::Algorithm<6, 4, true, true> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f6_ready_e4_borrow"; }
};

struct Desc89
    : ::mbo::hash::measurements::fambo_dual_loop::bulk_internal::
          Algorithm<7, 2, ::mbo::hash::measurements::fambo_dual_loop::bulk_internal::LoopKind::kLength> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f7_loop_u2"; }
};

struct Desc90
    : ::mbo::hash::measurements::fambo_dual_loop::bulk_internal::
          Algorithm<7, 3, ::mbo::hash::measurements::fambo_dual_loop::bulk_internal::LoopKind::kLength> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f7_loop_u3"; }
};

struct Desc91
    : ::mbo::hash::measurements::fambo_dual_loop::bulk_internal::
          Algorithm<7, 4, ::mbo::hash::measurements::fambo_dual_loop::bulk_internal::LoopKind::kLength> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f7_loop_u4"; }
};

struct Desc92
    : ::mbo::hash::measurements::fambo_dual_loop::bulk_internal::
          Algorithm<7, 2, ::mbo::hash::measurements::fambo_dual_loop::bulk_internal::LoopKind::kPointer> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f7_ptr_u2"; }
};

struct Desc93
    : ::mbo::hash::measurements::fambo_dual_loop::bulk_internal::
          Algorithm<7, 3, ::mbo::hash::measurements::fambo_dual_loop::bulk_internal::LoopKind::kPointer> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f7_ptr_u3"; }
};

struct Desc94
    : ::mbo::hash::measurements::fambo_dual_loop::bulk_internal::
          Algorithm<7, 4, ::mbo::hash::measurements::fambo_dual_loop::bulk_internal::LoopKind::kPointer> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f7_ptr_u4"; }
};

struct Desc95
    : ::mbo::hash::measurements::fambo_dual_loop::bulk_internal::
          Algorithm<7, 2, ::mbo::hash::measurements::fambo_dual_loop::bulk_internal::LoopKind::kBiased> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f7_bias_u2"; }
};

struct Desc96
    : ::mbo::hash::measurements::fambo_dual_loop::bulk_internal::
          Algorithm<7, 3, ::mbo::hash::measurements::fambo_dual_loop::bulk_internal::LoopKind::kBiased> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f7_bias_u3"; }
};

struct Desc97
    : ::mbo::hash::measurements::fambo_dual_loop::bulk_internal::
          Algorithm<7, 4, ::mbo::hash::measurements::fambo_dual_loop::bulk_internal::LoopKind::kBiased> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f7_bias_u4"; }
};

struct Desc98
    : ::mbo::hash::measurements::fambo_dual_loop::bulk_internal::
          Algorithm<7, 2, ::mbo::hash::measurements::fambo_dual_loop::bulk_internal::LoopKind::kBorrow> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f7_borrow_u2"; }
};

struct Desc99
    : ::mbo::hash::measurements::fambo_dual_loop::bulk_internal::
          Algorithm<7, 3, ::mbo::hash::measurements::fambo_dual_loop::bulk_internal::LoopKind::kBorrow> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f7_borrow_u3"; }
};

struct Desc100
    : ::mbo::hash::measurements::fambo_dual_loop::bulk_internal::
          Algorithm<7, 4, ::mbo::hash::measurements::fambo_dual_loop::bulk_internal::LoopKind::kBorrow> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f7_borrow_u4"; }
};

struct Desc101 : ::mbo::hash::measurements::fambo_dual_loop::split_fold_internal::Algorithm<7, 64, false> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f7_split_c1"; }
};

struct Desc102 : ::mbo::hash::measurements::fambo_dual_loop::split_fold_internal::Algorithm<7, 96, false> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f7_split_c2"; }
};

struct Desc103 : ::mbo::hash::measurements::fambo_dual_loop::split_fold_internal::Algorithm<7, 112, false> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f7_split_c3"; }
};

struct Desc104 : ::mbo::hash::measurements::fambo_dual_loop::split_fold_internal::Algorithm<7, 127, false> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f7_split_c7"; }
};

struct Desc105 : ::mbo::hash::measurements::fambo_dual_loop::split_fold_internal::Algorithm<7, 64, true> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f7_split_e1"; }
};

struct Desc106 : ::mbo::hash::measurements::fambo_dual_loop::split_fold_internal::Algorithm<7, 96, true> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f7_split_e2"; }
};

struct Desc107 : ::mbo::hash::measurements::fambo_dual_loop::split_fold_internal::Algorithm<7, 112, true> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f7_split_e3"; }
};

struct Desc108 : ::mbo::hash::measurements::fambo_dual_loop::split_fold_internal::Algorithm<7, 127, true> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f7_split_e7"; }
};

struct Desc109 : ::mbo::hash::measurements::fambo_dual_loop::split_fold_internal::Algorithm<7, 127, true, true> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f7_split_e7_borrow"; }
};

struct Desc110 : ::mbo::hash::measurements::fambo_dual_loop::prepared_internal::Algorithm<7, 2, false> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f7_ready_c2"; }
};

struct Desc111 : ::mbo::hash::measurements::fambo_dual_loop::prepared_internal::Algorithm<7, 3, false> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f7_ready_c3"; }
};

struct Desc112 : ::mbo::hash::measurements::fambo_dual_loop::prepared_internal::Algorithm<7, 4, false> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f7_ready_c4"; }
};

struct Desc113 : ::mbo::hash::measurements::fambo_dual_loop::prepared_internal::Algorithm<7, 8, false> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f7_ready_c8"; }
};

struct Desc114 : ::mbo::hash::measurements::fambo_dual_loop::prepared_internal::Algorithm<7, 2, true> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f7_ready_e2"; }
};

struct Desc115 : ::mbo::hash::measurements::fambo_dual_loop::prepared_internal::Algorithm<7, 3, true> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f7_ready_e3"; }
};

struct Desc116 : ::mbo::hash::measurements::fambo_dual_loop::prepared_internal::Algorithm<7, 4, true> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f7_ready_e4"; }
};

struct Desc117 : ::mbo::hash::measurements::fambo_dual_loop::prepared_internal::Algorithm<7, 8, true> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f7_ready_e8"; }
};

struct Desc118 : ::mbo::hash::measurements::fambo_dual_loop::prepared_internal::Algorithm<7, 4, true, true> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f7_ready_e4_borrow"; }
};

int main(int argc, char** argv) {
  const auto workloads = search::benchmark_internal::Workloads(search::kExactSizes);
  Register<Desc0>(workloads);
  Register<Desc1>(workloads);
  Register<Desc2>(workloads);
  Register<Desc3>(workloads);
  Register<Desc4>(workloads);
  Register<Desc5>(workloads);
  Register<Desc6>(workloads);
  Register<Desc7>(workloads);
  Register<Desc8>(workloads);
  Register<Desc9>(workloads);
  Register<Desc10>(workloads);
  Register<Desc11>(workloads);
  Register<Desc12>(workloads);
  Register<Desc13>(workloads);
  Register<Desc14>(workloads);
  Register<Desc15>(workloads);
  Register<Desc16>(workloads);
  Register<Desc17>(workloads);
  Register<Desc18>(workloads);
  Register<Desc19>(workloads);
  Register<Desc20>(workloads);
  Register<Desc21>(workloads);
  Register<Desc22>(workloads);
  Register<Desc23>(workloads);
  Register<Desc24>(workloads);
  Register<Desc25>(workloads);
  Register<Desc26>(workloads);
  Register<Desc27>(workloads);
  Register<Desc28>(workloads);
  Register<Desc29>(workloads);
  Register<Desc30>(workloads);
  Register<Desc31>(workloads);
  Register<Desc32>(workloads);
  Register<Desc33>(workloads);
  Register<Desc34>(workloads);
  Register<Desc35>(workloads);
  Register<Desc36>(workloads);
  Register<Desc37>(workloads);
  Register<Desc38>(workloads);
  Register<Desc39>(workloads);
  Register<Desc40>(workloads);
  Register<Desc41>(workloads);
  Register<Desc42>(workloads);
  Register<Desc43>(workloads);
  Register<Desc44>(workloads);
  Register<Desc45>(workloads);
  Register<Desc46>(workloads);
  Register<Desc47>(workloads);
  Register<Desc48>(workloads);
  Register<Desc49>(workloads);
  Register<Desc50>(workloads);
  Register<Desc51>(workloads);
  Register<Desc52>(workloads);
  Register<Desc53>(workloads);
  Register<Desc54>(workloads);
  Register<Desc55>(workloads);
  Register<Desc56>(workloads);
  Register<Desc57>(workloads);
  Register<Desc58>(workloads);
  Register<Desc59>(workloads);
  Register<Desc60>(workloads);
  Register<Desc61>(workloads);
  Register<Desc62>(workloads);
  Register<Desc63>(workloads);
  Register<Desc64>(workloads);
  Register<Desc65>(workloads);
  Register<Desc66>(workloads);
  Register<Desc67>(workloads);
  Register<Desc68>(workloads);
  Register<Desc69>(workloads);
  Register<Desc70>(workloads);
  Register<Desc71>(workloads);
  Register<Desc72>(workloads);
  Register<Desc73>(workloads);
  Register<Desc74>(workloads);
  Register<Desc75>(workloads);
  Register<Desc76>(workloads);
  Register<Desc77>(workloads);
  Register<Desc78>(workloads);
  Register<Desc79>(workloads);
  Register<Desc80>(workloads);
  Register<Desc81>(workloads);
  Register<Desc82>(workloads);
  Register<Desc83>(workloads);
  Register<Desc84>(workloads);
  Register<Desc85>(workloads);
  Register<Desc86>(workloads);
  Register<Desc87>(workloads);
  Register<Desc88>(workloads);
  Register<Desc89>(workloads);
  Register<Desc90>(workloads);
  Register<Desc91>(workloads);
  Register<Desc92>(workloads);
  Register<Desc93>(workloads);
  Register<Desc94>(workloads);
  Register<Desc95>(workloads);
  Register<Desc96>(workloads);
  Register<Desc97>(workloads);
  Register<Desc98>(workloads);
  Register<Desc99>(workloads);
  Register<Desc100>(workloads);
  Register<Desc101>(workloads);
  Register<Desc102>(workloads);
  Register<Desc103>(workloads);
  Register<Desc104>(workloads);
  Register<Desc105>(workloads);
  Register<Desc106>(workloads);
  Register<Desc107>(workloads);
  Register<Desc108>(workloads);
  Register<Desc109>(workloads);
  Register<Desc110>(workloads);
  Register<Desc111>(workloads);
  Register<Desc112>(workloads);
  Register<Desc113>(workloads);
  Register<Desc114>(workloads);
  Register<Desc115>(workloads);
  Register<Desc116>(workloads);
  Register<Desc117>(workloads);
  Register<Desc118>(workloads);
  benchmark::Initialize(&argc, argv);
  benchmark::RunSpecifiedBenchmarks();
  benchmark::Shutdown();
  return 0;
}
