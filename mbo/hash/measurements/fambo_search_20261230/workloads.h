// SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
// SPDX-License-Identifier: Apache-2.0
#ifndef MBO_HASH_MEASUREMENTS_FAMBO_SEARCH_20261230_WORKLOADS_H_
#define MBO_HASH_MEASUREMENTS_FAMBO_SEARCH_20261230_WORKLOADS_H_

#include <array>
#include <cmath>
#include <cstdint>
#include <random>
#include <span>
#include <string>
#include <utility>
#include <vector>

namespace mbo::hash::measurements::fambo_search::benchmark_internal {

struct Distribution {
  const char* name;
  std::array<std::pair<double, std::size_t>, 9> points;
};

inline constexpr auto kDistributions = std::to_array<Distribution>({
    {.name = "Short",
     .points =
         {{{0.10, 8},
           {0.25, 12},
           {0.50, 16},
           {0.75, 23},
           {0.90, 31},
           {0.95, 38},
           {0.99, 53},
           {0.999, 80},
           {1.0, 128}}}},
    {.name = "Web",
     .points =
         {{{0.10, 15},
           {0.25, 28},
           {0.50, 45},
           {0.75, 75},
           {0.90, 120},
           {0.95, 220},
           {0.99, 512},
           {0.999, 2'048},
           {1.0, 4'096}}}},
});

inline std::string Bytes(std::mt19937_64& random, std::size_t size) {
  std::string result(size, '\0');
  std::uniform_int_distribution<int> byte(0, 255);
  for (char& value : result) {
    value = static_cast<char>(byte(random));
  }
  return result;
}

inline std::size_t Sample(const Distribution& distribution, double percentile) {
  double previous_probability = 0;
  double previous_length = 1;
  for (const auto& [probability, length] : distribution.points) {
    if (percentile < probability) {
      const double fraction = (percentile - previous_probability) / (probability - previous_probability);
      const double interpolated = previous_length + (fraction * (static_cast<double>(length) - previous_length));
      return static_cast<std::size_t>(std::lround(interpolated));
    }
    previous_probability = probability;
    previous_length = static_cast<double>(length);
  }
  return distribution.points.back().second;
}

struct Workload {
  std::string name;
  std::size_t bound;
  std::vector<std::string> keys;
  double average_bytes;
};

inline std::vector<Workload> Workloads(std::span<const std::size_t> sizes) {
  std::vector<Workload> result;
  for (const std::size_t length : sizes) {
    std::mt19937_64 random(0x1234);
    result.push_back(
        {.name = "exact",
         .bound = length,
         .keys = {Bytes(random, length)},
         .average_bytes = static_cast<double>(length)});
  }
  for (const auto& distribution : kDistributions) {
    for (const auto& [upper, bound] : distribution.points) {
      std::mt19937_64 random(0x1a7e9c1);
      std::vector<std::string> keys;
      std::uint64_t total = 0;
      for (std::size_t index = 0; index < 1'023; ++index) {
        const auto draw = static_cast<double>(random()) / (static_cast<double>(UINT64_MAX) + 1.0);
        keys.push_back(Bytes(random, Sample(distribution, draw * upper)));
        total += keys.back().size();
      }
      keys.push_back(Bytes(random, bound));
      total += bound;
      result.push_back(
          {.name = distribution.name,
           .bound = bound,
           .keys = std::move(keys),
           .average_bytes = static_cast<double>(total) / 1'024});
    }
  }
  return result;
}

}  // namespace mbo::hash::measurements::fambo_search::benchmark_internal
#endif  // MBO_HASH_MEASUREMENTS_FAMBO_SEARCH_20261230_WORKLOADS_H_
