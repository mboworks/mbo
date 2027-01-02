// SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
// SPDX-License-Identifier: Apache-2.0
#ifndef MBO_HASH_MEASUREMENTS_FAMBO_DUAL_LOOP_20261231_SPLIT_FOLD_H_
#define MBO_HASH_MEASUREMENTS_FAMBO_DUAL_LOOP_20261231_SPLIT_FOLD_H_

#include <array>
#include <cstddef>
#include <cstdint>
#include <string_view>
#include <utility>

#include "mbo/hash/measurements/fambo_search_20261230/fambo_candidate.h"

#if defined(__GNUC__) || defined(__clang__)
# define MBO_PRIVATE_SPLIT_FOLD_INLINE [[gnu::always_inline]]
#else
# define MBO_PRIVATE_SPLIT_FOLD_INLINE
#endif

namespace mbo::hash::measurements::fambo_dual_loop {
namespace split_fold_internal {
namespace source = ::mbo::hash::measurements::fambo_search::candidate_internal;
using U64 = std::uint64_t;
using Pair = ::mbo::hash::Hash128;

template<std::size_t kLanes, std::size_t kMask, bool kForceOrder, bool kBorrow = false>
struct Algorithm {
  static_assert(kLanes == 6 || kLanes == 7);
  static_assert(kMask > 0 && kMask < (std::size_t{1} << kLanes));
  static constexpr std::size_t kWindow = 16 * kLanes;
  static constexpr std::size_t kBatch = 4 * kWindow;
  static constexpr auto kOptions = source::Options{.lanes = kLanes, .constants = 8, .unroll = 4};
  static constexpr auto kIndices = std::make_index_sequence<kLanes>{};

  MBO_PRIVATE_SPLIT_FOLD_INLINE static constexpr U64 Inject(U64 word, U64 lower, U64 upper) noexcept {
    if consteval {
      return (word ^ lower) ^ upper;
    } else {
#if defined(__aarch64__) && (defined(__GNUC__) || defined(__clang__))
      if constexpr (kForceOrder) {
        U64 first = 0;
        __asm__("eor %0, %1, %2" : "=r"(first) : "r"(word), "r"(lower));
        return first ^ upper;
      }
#endif
      return (word ^ lower) ^ upper;
    }
  }

  template<std::size_t kLane>
  MBO_PRIVATE_SPLIT_FOLD_INLINE static constexpr void Lane(const char* data, Pair& state) noexcept {
    const U64 left = source::Load64(data + kLane * 16) ^ source::kSecrets.at(kLane);
    const U64 word = source::Load64(data + kLane * 16 + 8);
    if constexpr ((kMask & (std::size_t{1} << kLane)) != 0) {
      state = source::Mult128(left, Inject(word, state.h1, state.h2));
    } else {
      state.h1 = source::Mul128Fold64(left, word ^ state.h1);
    }
  }

  template<std::size_t... kLane>
  MBO_PRIVATE_SPLIT_FOLD_INLINE static constexpr void Window(
      const char* data,
      std::array<Pair, kLanes>& states,
      std::index_sequence<kLane...>) noexcept {
    (Lane<kLane>(data, states.at(kLane)), ...);
  }

  MBO_PRIVATE_SPLIT_FOLD_INLINE static constexpr void Batch(
      const char*& data,
      std::array<Pair, kLanes>& states) noexcept {
    Window(data, states, kIndices);
    Window(data + kWindow, states, kIndices);
    Window(data + 2 * kWindow, states, kIndices);
    Window(data + 3 * kWindow, states, kIndices);
    data += kBatch;
  }

  template<std::size_t... kLane>
  MBO_PRIVATE_SPLIT_FOLD_INLINE static constexpr auto Split(
      const std::array<U64, kLanes>& states,
      std::index_sequence<kLane...>) noexcept {
    return std::array<Pair, kLanes>{Pair{.h1 = states.at(kLane), .h2 = 0}...};
  }

  template<std::size_t... kLane>
  MBO_PRIVATE_SPLIT_FOLD_INLINE static constexpr void Fold(
      std::array<U64, kLanes>& output,
      const std::array<Pair, kLanes>& states,
      std::index_sequence<kLane...>) noexcept {
    ((output.at(kLane) = states.at(kLane).h1 ^ states.at(kLane).h2), ...);
  }

  MBO_PRIVATE_SPLIT_FOLD_INLINE static constexpr U64 GetHash64(std::string_view key, U64 seed = 0) noexcept {
    if (key.size() <= 16) {
      return source::Small(key, seed);
    }
    seed = source::Prepare(seed);
    if (key.size() <= 64) {
      return source::Medium<kOptions>(key, seed);
    }
    const char* data = key.data();
    std::size_t size = key.size();
    if (size > kWindow) {
      auto states = source::Initial<kOptions>(seed, size, kIndices);
      if (size > kBatch) {
        auto pairs = Split(states, kIndices);
        if constexpr (kBorrow) {
          std::size_t counter = size - (kBatch + 1);
          for (;;) {
            Batch(data, pairs);
#if defined(__GNUC__) || defined(__clang__)
            if (__builtin_sub_overflow(counter, kBatch, &counter)) {
              break;
            }
#else
            const std::size_t previous = counter;
            counter -= kBatch;
            if (previous < kBatch) {
              break;
            }
#endif
          }
          size = counter + (kBatch + 1);
        } else {
          // NOLINTNEXTLINE(cppcoreguidelines-avoid-do-while): match the measured bulk loop shape.
          do {
            Batch(data, pairs);
            size -= kBatch;
          } while (size > kBatch);
        }
        Fold(states, pairs, kIndices);
      }
      while (size > kWindow) {
        source::Window<kOptions>(data, size, states, kIndices);
      }
      seed = source::Reduce(states, kIndices);
    }
    source::Tail<kOptions, 0>(data, size, seed);
    const auto product = source::Mult128(
        source::Load64(data + size - 16) ^ source::kSecrets.at(0) ^ key.size(), source::Load64(data + size - 8) ^ seed);
    return source::Mul128Fold64(product.h1 ^ source::kSecrets.at(1), product.h2 ^ source::kSecrets.at(2) ^ size);
  }
};
}  // namespace split_fold_internal
}  // namespace mbo::hash::measurements::fambo_dual_loop

#undef MBO_PRIVATE_SPLIT_FOLD_INLINE

#endif  // MBO_HASH_MEASUREMENTS_FAMBO_DUAL_LOOP_20261231_SPLIT_FOLD_H_
