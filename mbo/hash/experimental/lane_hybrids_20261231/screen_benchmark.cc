// SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
// SPDX-License-Identifier: Apache-2.0
// Generated lane experiment: std::string conversion inside timed loops.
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
#include "mbo/hash/measurements/fambo_fuse_20261231/fambo_fuse_domain.h"
#include "mbo/hash/measurements/fambo_fuse_20261231/fambo_fuse_lean.h"
#include "mbo/hash/measurements/fambo_search_20261230/fambo_candidate.h"
#include "mbo/hash/measurements/fambo_search_20261230/workloads.h"
#include "mbo/hash/measurements/lane_hybrids_20261231/lane_experiments.h"
#include "mbo/hash/measurements/tembo5_optimization_20261231/tembo5_layout.h"

namespace mbo::hash::measurements::fambo_search {
inline constexpr auto kExactSizes = std::to_array<std::size_t>(
    {1,     2,     3,     4,     5,     6,      7,      8,      9,       11,      12,      13,
     15,    16,    18,    19,    22,    23,     24,     25,     27,      29,      31,      32,
     38,    40,    46,    47,    48,    49,     55,     63,     64,      66,      72,      79,
     80,    95,    107,   114,   127,   128,    137,    165,    198,     237,     256,     285,
     342,   410,   492,   591,   709,   851,    1'021,  1'024,  1'225,   1'470,   1'764,   2'116,
     2'540, 3'048, 3'657, 4'096, 8'192, 16'384, 32'768, 65'536, 131'072, 262'144, 524'288, 1'048'576});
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

struct Desc0 : ::mbo::hash::rapidhash::Algorithm {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "rapidhash"; }
};

struct Desc1 : InlineRapidReference {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "rapid_inline"; }
};

struct Desc2 : ::mbo::hash::fambo::Algorithm {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "fambo_api"; }
};

struct Desc3 : search::FamboNext6 {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "fambo_next6"; }
};

struct Desc4 : search::FamboNext7 {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "fambo_next7"; }
};

struct Desc5 : InlineTemboReference<5, 4, mbo::hash::tembo::LaneReduction::kMultiply> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "tembo5_inline"; }
};

struct Desc6 : ::mbo::hash::measurements::tembo5_optimization::Tembo5LeanShort {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "tembo5_lean_short"; }
};

struct Desc7 : ::mbo::hash::measurements::lane_hybrids::FamboLaneControl {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f6_lane_control"; }
};

struct Desc8 : ::mbo::hash::measurements::lane_hybrids::TemboLaneControl {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "t5_lane_control"; }
};

struct Desc9
    : ::mbo::hash::measurements::lane_hybrids::lane_internal::Algorithm<
          ::mbo::hash::measurements::lane_hybrids::lane_internal::LaneOptions{.lanes = 6, .table_lanes = 32}> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f6_load_last1"; }
};

struct Desc10
    : ::mbo::hash::measurements::lane_hybrids::lane_internal::Algorithm<
          ::mbo::hash::measurements::lane_hybrids::lane_internal::LaneOptions{.lanes = 6, .table_lanes = 48}> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f6_load_last2"; }
};

struct Desc11
    : ::mbo::hash::measurements::lane_hybrids::lane_internal::Algorithm<
          ::mbo::hash::measurements::lane_hybrids::lane_internal::LaneOptions{.lanes = 6, .table_lanes = 56}> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f6_load_last3"; }
};

struct Desc12
    : ::mbo::hash::measurements::lane_hybrids::lane_internal::Algorithm<
          ::mbo::hash::measurements::lane_hybrids::lane_internal::LaneOptions{.lanes = 6, .table_lanes = 63}> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f6_load_last6"; }
};

struct Desc13
    : ::mbo::hash::measurements::lane_hybrids::lane_internal::Algorithm<
          ::mbo::hash::measurements::lane_hybrids::lane_internal::LaneOptions{.lanes = 5, .table_lanes = 16}> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "t5_load_last1"; }
};

struct Desc14
    : ::mbo::hash::measurements::lane_hybrids::lane_internal::Algorithm<
          ::mbo::hash::measurements::lane_hybrids::lane_internal::LaneOptions{.lanes = 5, .table_lanes = 24}> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "t5_load_last2"; }
};

struct Desc15
    : ::mbo::hash::measurements::lane_hybrids::lane_internal::Algorithm<
          ::mbo::hash::measurements::lane_hybrids::lane_internal::LaneOptions{.lanes = 5, .table_lanes = 28}> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "t5_load_last3"; }
};

struct Desc16
    : ::mbo::hash::measurements::lane_hybrids::lane_internal::Algorithm<
          ::mbo::hash::measurements::lane_hybrids::lane_internal::LaneOptions{.lanes = 5, .table_lanes = 31}> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "t5_load_last5"; }
};

struct Desc17
    : ::mbo::hash::measurements::lane_hybrids::lane_internal::Algorithm<
          ::mbo::hash::measurements::lane_hybrids::lane_internal::
              LaneOptions{.lanes = 6, .arx_lanes = 32, .recipe = 0}> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f6_arx_a1"; }
};

struct Desc18
    : ::mbo::hash::measurements::lane_hybrids::lane_internal::Algorithm<
          ::mbo::hash::measurements::lane_hybrids::lane_internal::
              LaneOptions{.lanes = 6, .arx_lanes = 48, .recipe = 0}> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f6_arx_a2"; }
};

struct Desc19
    : ::mbo::hash::measurements::lane_hybrids::lane_internal::Algorithm<
          ::mbo::hash::measurements::lane_hybrids::lane_internal::
              LaneOptions{.lanes = 6, .arx_lanes = 32, .recipe = 1}> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f6_arx_b1"; }
};

struct Desc20
    : ::mbo::hash::measurements::lane_hybrids::lane_internal::Algorithm<
          ::mbo::hash::measurements::lane_hybrids::lane_internal::
              LaneOptions{.lanes = 6, .arx_lanes = 48, .recipe = 1}> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f6_arx_b2"; }
};

struct Desc21
    : ::mbo::hash::measurements::lane_hybrids::lane_internal::Algorithm<
          ::mbo::hash::measurements::lane_hybrids::lane_internal::
              LaneOptions{.lanes = 6, .arx_lanes = 32, .recipe = 2}> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f6_arx_c1"; }
};

struct Desc22
    : ::mbo::hash::measurements::lane_hybrids::lane_internal::Algorithm<
          ::mbo::hash::measurements::lane_hybrids::lane_internal::
              LaneOptions{.lanes = 6, .arx_lanes = 48, .recipe = 2}> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "f6_arx_c2"; }
};

struct Desc23
    : ::mbo::hash::measurements::lane_hybrids::lane_internal::Algorithm<
          ::mbo::hash::measurements::lane_hybrids::lane_internal::
              LaneOptions{.lanes = 5, .arx_lanes = 16, .recipe = 0}> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "t5_arx_a1"; }
};

struct Desc24
    : ::mbo::hash::measurements::lane_hybrids::lane_internal::Algorithm<
          ::mbo::hash::measurements::lane_hybrids::lane_internal::
              LaneOptions{.lanes = 5, .arx_lanes = 24, .recipe = 0}> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "t5_arx_a2"; }
};

struct Desc25
    : ::mbo::hash::measurements::lane_hybrids::lane_internal::Algorithm<
          ::mbo::hash::measurements::lane_hybrids::lane_internal::
              LaneOptions{.lanes = 5, .arx_lanes = 16, .recipe = 1}> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "t5_arx_b1"; }
};

struct Desc26
    : ::mbo::hash::measurements::lane_hybrids::lane_internal::Algorithm<
          ::mbo::hash::measurements::lane_hybrids::lane_internal::
              LaneOptions{.lanes = 5, .arx_lanes = 24, .recipe = 1}> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "t5_arx_b2"; }
};

struct Desc27
    : ::mbo::hash::measurements::lane_hybrids::lane_internal::Algorithm<
          ::mbo::hash::measurements::lane_hybrids::lane_internal::
              LaneOptions{.lanes = 5, .arx_lanes = 16, .recipe = 2}> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "t5_arx_c1"; }
};

struct Desc28
    : ::mbo::hash::measurements::lane_hybrids::lane_internal::Algorithm<
          ::mbo::hash::measurements::lane_hybrids::lane_internal::
              LaneOptions{.lanes = 5, .arx_lanes = 24, .recipe = 2}> {
  static constexpr int kBits = 64;

  static constexpr std::string_view Name() { return "t5_arx_c2"; }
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
  benchmark::Initialize(&argc, argv);
  benchmark::RunSpecifiedBenchmarks();
  benchmark::Shutdown();
  return 0;
}
