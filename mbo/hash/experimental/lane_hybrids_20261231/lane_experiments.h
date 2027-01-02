// SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
// SPDX-License-Identifier: Apache-2.0
#ifndef MBO_HASH_MEASUREMENTS_LANE_HYBRIDS_20261231_LANE_EXPERIMENTS_H_
#define MBO_HASH_MEASUREMENTS_LANE_HYBRIDS_20261231_LANE_EXPERIMENTS_H_

#include <array>
#include <bit>
#include <cstddef>
#include <cstdint>
#include <string_view>
#include <utility>

#include "mbo/hash/measurements/hash_remeasure_20261231/constants.h"
#include "mbo/hash/measurements/tembo5_optimization_20261231/tembo5_layout.h"

#if defined(__GNUC__) || defined(__clang__)
# define MBO_PRIVATE_LANE_INLINE [[gnu::always_inline]]
#else
# define MBO_PRIVATE_LANE_INLINE
#endif

namespace mbo::hash::measurements::lane_hybrids {
namespace lane_internal {
namespace source = ::mbo::hash::measurements::fambo_search::candidate_internal;
namespace constants = ::mbo::hash::measurements::hash_remeasure;
namespace prior = ::mbo::hash::measurements::fambo_tembo_layout;
using U64 = std::uint64_t;

struct LaneOptions {
  std::size_t lanes = 6;
  std::uint32_t table_lanes = 0;
  std::uint32_t arx_lanes = 0;
  std::size_t recipe = 0;
  int rotation_a = 23;
  int rotation_b = 41;
};

template<LaneOptions kOptions>
struct Algorithm {
  static_assert(kOptions.lanes == 5 || kOptions.lanes == 6);
  static_assert(kOptions.recipe <= 2);
  static_assert((kOptions.table_lanes >> kOptions.lanes) == 0);
  static_assert((kOptions.arx_lanes >> kOptions.lanes) == 0);
  static constexpr auto kFamboBase = source::Options{.lanes = 6, .constants = 8, .unroll = 4};
  static constexpr std::size_t kWindow = kOptions.lanes * 16;
  using FamboBase = constants::F6Literal;
  using TemboBase = prior::Tembo5FlatUnroll1;

  template<std::size_t kLane>
  MBO_PRIVATE_LANE_INLINE static constexpr U64 Secret() noexcept {
    constexpr std::size_t kIndex = kOptions.lanes == 6 ? kLane : kLane % 4;
    if consteval {
      return source::kSecrets.at(kIndex);
    } else {
      if constexpr ((kOptions.table_lanes & (std::uint32_t{1} << kLane)) != 0) {
        return constants::constant_internal::kRuntimeSecrets.at(kIndex);
      } else {
        return source::kSecrets.at(kIndex);
      }
    }
  }

  template<std::size_t kLane>
  MBO_PRIVATE_LANE_INLINE static constexpr U64 Update(U64 left, U64 right, U64 state) noexcept {
    if constexpr ((kOptions.arx_lanes & (std::uint32_t{1} << kLane)) == 0) {
      return source::Mul128Fold64(left, right ^ state);
    } else {
      // Different selected lanes retain different rotation pairs. The lane
      // index is a compile-time constant; it introduces no runtime product.
      constexpr int kRotationA = (kOptions.rotation_a + static_cast<int>(kLane * 6)) % 64;
      constexpr int kRotationB = (kOptions.rotation_b + static_cast<int>(kLane * 4)) % 64;
      if constexpr (kOptions.recipe == 0) {
        return std::rotl(left + state, kRotationA) ^ right;
      } else if constexpr (kOptions.recipe == 1) {
        return std::rotl(left ^ state, kRotationA) + std::rotl(right + state, kRotationB);
      } else {
        U64 first = left + state;
        const U64 second = right ^ std::rotl(state, kRotationB);
        first = std::rotl(first, kRotationA) + second;
        return first ^ std::rotl(second, 17);
      }
    }
  }

  template<std::size_t... kLane>
  MBO_PRIVATE_LANE_INLINE static constexpr void Window(
      const char*& data,
      std::size_t& size,
      std::array<U64, sizeof...(kLane)>& states,
      std::index_sequence<kLane...> /*indices*/) noexcept {
    ((states.at(kLane) = Update<kLane>(
          source::Load64(data + kLane * 16) ^ Secret<kLane>(), source::Load64(data + kLane * 16 + 8),
          states.at(kLane))),
     ...);
    data += kWindow;
    size -= kWindow;
  }

  MBO_PRIVATE_LANE_INLINE static constexpr U64 GetHash64(std::string_view key, U64 seed = 0) noexcept {
    if constexpr (kOptions.lanes == 6) {
      if (key.size() <= 64) {
        return FamboBase::GetHash64(key, seed);
      }
      seed = source::Prepare(seed);
      const char* data = key.data();
      std::size_t size = key.size();
      constexpr auto kIndices = std::make_index_sequence<6>{};
      if (size > 96) {
        auto states = source::Initial<kFamboBase>(seed, size, kIndices);
        while (size > 384) {
          Window(data, size, states, kIndices);
          Window(data, size, states, kIndices);
          Window(data, size, states, kIndices);
          Window(data, size, states, kIndices);
        }
        while (size > 96) {
          Window(data, size, states, kIndices);
        }
        seed = source::Reduce(states, kIndices);
      }
      const constants::constant_internal::Secrets<constants::constant_internal::Placement::kLiteral, 6> literals;
      FamboBase::Tail(data, size, seed, literals);
      return FamboBase::Finish(data, size, key.size(), seed, literals);
    } else {
      if (key.size() <= 16) {
        return ::mbo::hash::measurements::tembo5_optimization::Tembo5LeanShort::GetHash64(key, seed);
      }
      seed = source::Prepare(seed);
      const char* data = key.data();
      std::size_t size = key.size();
      constexpr auto kIndices = std::make_index_sequence<5>{};
      if (size >= 80) {
        auto states = TemboBase::Initial(seed, size, kIndices);
        do {
          Window(data, size, states, kIndices);
        } while (size >= 80);
        seed = TemboBase::Reduce(states, kIndices);
      }
      TemboBase::Tail(data, size, seed);
      const auto product = source::Mult128(
          source::Load64(data + size - 16) ^ source::kSecrets.at(0), source::Load64(data + size - 8) ^ seed);
      return source::Mul128Fold64(product.h1 ^ source::kSecrets.at(1), product.h2 ^ source::kSecrets.at(2) ^ size);
    }
  }
};
}  // namespace lane_internal

using FamboLaneControl = lane_internal::Algorithm<lane_internal::LaneOptions{}>;
using TemboLaneControl = lane_internal::Algorithm<lane_internal::LaneOptions{.lanes = 5}>;

}  // namespace mbo::hash::measurements::lane_hybrids

#undef MBO_PRIVATE_LANE_INLINE
#endif  // MBO_HASH_MEASUREMENTS_LANE_HYBRIDS_20261231_LANE_EXPERIMENTS_H_
