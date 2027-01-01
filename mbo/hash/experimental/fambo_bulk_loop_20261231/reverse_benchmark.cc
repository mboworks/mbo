// SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
// SPDX-License-Identifier: Apache-2.0
// Generated dense bulk-loop confirmation; std::string conversions inside timed loops.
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
#include "mbo/hash/measurements/fambo_bulk_loop_20261231/bulk_loop.h"
#include "mbo/hash/measurements/fambo_bulk_loop_20261231/split_fold.h"
#include "mbo/hash/measurements/fambo_fuse_20261231/fambo_fuse_domain.h"
#include "mbo/hash/measurements/fambo_fuse_20261231/fambo_fuse_lean.h"
#include "mbo/hash/measurements/fambo_search_20261230/fambo_candidate.h"
#include "mbo/hash/measurements/fambo_search_20261230/workloads.h"
#include "mbo/hash/measurements/tembo5_optimization_20261231/tembo5_layout.h"

namespace mbo::hash::measurements::fambo_search {
inline constexpr auto kExactSizes = std::to_array<std::size_t>(
    {1,     2,     3,     4,     5,     6,     7,      8,      9,      11,      12,      13,      15,       16,
     18,    19,    22,    23,    24,    25,    27,     29,     31,     32,      38,      40,      46,       47,
     48,    49,    55,    63,    64,    66,    72,     79,     80,     95,      96,      97,      107,      114,
     127,   128,   137,   165,   191,   192,   193,    198,    237,    256,     285,     287,     288,      289,
     342,   383,   384,   385,   410,   492,   511,    512,    513,    575,     576,     577,     591,      640,
     704,   709,   767,   768,   769,   832,   851,    863,    864,    865,     896,     960,     1'021,    1'023,
     1'024, 1'025, 1'088, 1'151, 1'152, 1'153, 1'216,  1'225,  1'280,  1'344,   1'408,   1'470,   1'472,    1'535,
     1'536, 1'537, 1'600, 1'664, 1'728, 1'764, 1'792,  1'856,  1'920,  1'984,   2'048,   2'112,   2'116,    2'176,
     2'240, 2'304, 2'368, 2'432, 2'496, 2'540, 2'560,  2'624,  2'688,  2'752,   2'816,   2'880,   2'944,    3'008,
     3'048, 3'072, 3'136, 3'200, 3'264, 3'328, 3'392,  3'456,  3'520,  3'584,   3'648,   3'657,   3'712,    3'776,
     3'840, 3'904, 3'968, 4'032, 4'096, 8'192, 16'384, 32'768, 65'536, 131'072, 262'144, 524'288, 1'048'576});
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

struct Desc0
    : ::mbo::hash::measurements::fambo_bulk_loop::bulk_internal::
          Algorithm<4, ::mbo::hash::measurements::fambo_bulk_loop::bulk_internal::LoopKind::kBorrow> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f6_borrow_u4"; }
};

struct Desc1 : ::mbo::hash::measurements::fambo_bulk_loop::split_fold_internal::Algorithm<63, true> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f6_split_e6"; }
};

struct Desc2 : ::mbo::hash::measurements::fambo_bulk_loop::split_fold_internal::Algorithm<63, false> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f6_split_c6"; }
};

struct Desc3 : InlineRapidReference {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "rapid_inline"; }
};

struct Desc4 : search::FamboNext7 {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "fambo_next7"; }
};

struct Desc5 : search::FamboNext6 {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "fambo_next6"; }
};

int main(int argc, char** argv) {
  const auto workloads = search::benchmark_internal::Workloads(search::kExactSizes);
  Register<Desc0>(workloads);
  Register<Desc1>(workloads);
  Register<Desc2>(workloads);
  Register<Desc3>(workloads);
  Register<Desc4>(workloads);
  Register<Desc5>(workloads);
  benchmark::Initialize(&argc, argv);
  benchmark::RunSpecifiedBenchmarks();
  benchmark::Shutdown();
  return 0;
}
