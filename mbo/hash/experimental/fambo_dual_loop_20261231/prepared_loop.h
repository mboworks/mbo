// SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
// SPDX-License-Identifier: Apache-2.0
#ifndef MBO_HASH_MEASUREMENTS_FAMBO_DUAL_LOOP_20261231_PREPARED_LOOP_H_
#define MBO_HASH_MEASUREMENTS_FAMBO_DUAL_LOOP_20261231_PREPARED_LOOP_H_

#include <array>
#include <cstddef>
#include <cstdint>
#include <string_view>
#include <utility>

#include "mbo/hash/measurements/fambo_dual_loop_20261231/split_fold.h"

#if defined(__GNUC__) || defined(__clang__)
# define MBO_PRIVATE_PREPARED_INLINE [[gnu::always_inline]]
#else
# define MBO_PRIVATE_PREPARED_INLINE
#endif

namespace mbo::hash::measurements::fambo_dual_loop {
namespace prepared_internal {
namespace source = ::mbo::hash::measurements::fambo_search::candidate_internal;
using U64 = std::uint64_t;
using Pair = ::mbo::hash::Hash128;

template<std::size_t kLanes, std::size_t kUnroll, bool kForceOrder, bool kBorrow = false>
struct Algorithm {
  static_assert(kLanes == 6 || kLanes == 7);
  static_assert(kUnroll >= 1 && kUnroll <= 8);
  static constexpr std::size_t kWindow = 16 * kLanes;
  static constexpr auto kOptions = source::Options{.lanes = kLanes, .constants = 8, .unroll = 4};
  static constexpr std::size_t kBatch = kWindow * kUnroll;
  static constexpr std::size_t kThreshold = kBatch + kWindow;
  static constexpr auto kIndices = std::make_index_sequence<kLanes>{};
  using Injection = split_fold_internal::Algorithm<kLanes, (std::size_t{1} << kLanes) - 1, kForceOrder>;

  template<std::size_t... kLane>
  MBO_PRIVATE_PREPARED_INLINE static constexpr auto Prepare(
      const char* data,
      U64 seed,
      std::index_sequence<kLane...>) noexcept {
    return std::array<Pair, kLanes>{Pair{
        .h1 = source::Load64(data + kLane * 16) ^ source::kSecrets.at(kLane),
        .h2 = source::Load64(data + kLane * 16 + 8) ^ seed}...};
  }

  template<std::size_t kLane>
  MBO_PRIVATE_PREPARED_INLINE static constexpr void NextLane(const char* next, Pair& prepared) noexcept {
    const U64 word = source::Load64(next + kLane * 16 + 8);
    const U64 left = source::Load64(next + kLane * 16) ^ source::kSecrets.at(kLane);
    const auto product = source::Mult128(prepared.h1, prepared.h2);
    prepared = {.h1 = left, .h2 = Injection::Inject(word, product.h1, product.h2)};
  }

  template<std::size_t... kLane>
  MBO_PRIVATE_PREPARED_INLINE static constexpr void NextWindow(
      const char* next,
      std::array<Pair, kLanes>& prepared,
      std::index_sequence<kLane...>) noexcept {
    (NextLane<kLane>(next, prepared.at(kLane)), ...);
  }

  template<std::size_t... kBlock>
  MBO_PRIVATE_PREPARED_INLINE static constexpr void Batch(
      const char*& data,
      std::array<Pair, kLanes>& prepared,
      std::index_sequence<kBlock...>) noexcept {
    (NextWindow(data + (kBlock + 1) * kWindow, prepared, kIndices), ...);
    data += kBatch;
  }

  template<std::size_t... kLane>
  MBO_PRIVATE_PREPARED_INLINE static constexpr auto FinishWindow(
      const std::array<Pair, kLanes>& prepared,
      std::index_sequence<kLane...>) noexcept {
    return std::array<U64, kLanes>{source::Mul128Fold64(prepared.at(kLane).h1, prepared.at(kLane).h2)...};
  }

  MBO_PRIVATE_PREPARED_INLINE static constexpr U64 GetHash64(std::string_view key, U64 seed = 0) noexcept {
    if (key.size() <= 16) {
      return source::Small(key, seed);
    }
    seed = source::Prepare(seed);
    if (key.size() <= 64) {
      return source::Medium<kOptions>(key, seed);
    }
    if (key.size() <= kThreshold) {
      return source::LongCore<kOptions>(key, seed);
    }
    const char* data = key.data();
    std::size_t size = key.size();
    auto prepared = Prepare(data, seed, kIndices);
    if constexpr (kBorrow) {
      std::size_t counter = size - kThreshold - 1;
      for (;;) {
        Batch(data, prepared, std::make_index_sequence<kUnroll>{});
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
      size = counter + kThreshold + 1;
    } else {
      // NOLINTNEXTLINE(cppcoreguidelines-avoid-do-while): retain a bounded software-pipelined loop.
      do {
        Batch(data, prepared, std::make_index_sequence<kUnroll>{});
        size -= kBatch;
      } while (size > kThreshold);
    }
    // Every lookahead window is complete and is consumed before the tail.
    auto states = FinishWindow(prepared, kIndices);
    data += kWindow;
    size -= kWindow;
    while (size > kWindow) {
      source::Window<kOptions>(data, size, states, kIndices);
    }
    seed = source::Reduce(states, kIndices);
    source::Tail<kOptions, 0>(data, size, seed);
    const auto product = source::Mult128(
        source::Load64(data + size - 16) ^ source::kSecrets.at(0) ^ key.size(), source::Load64(data + size - 8) ^ seed);
    return source::Mul128Fold64(product.h1 ^ source::kSecrets.at(1), product.h2 ^ source::kSecrets.at(2) ^ size);
  }
};
}  // namespace prepared_internal
}  // namespace mbo::hash::measurements::fambo_dual_loop

#undef MBO_PRIVATE_PREPARED_INLINE

#endif  // MBO_HASH_MEASUREMENTS_FAMBO_DUAL_LOOP_20261231_PREPARED_LOOP_H_
