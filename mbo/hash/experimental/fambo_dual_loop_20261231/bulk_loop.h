// SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
// SPDX-License-Identifier: Apache-2.0
#ifndef MBO_HASH_MEASUREMENTS_FAMBO_DUAL_LOOP_20261231_BULK_LOOP_H_
#define MBO_HASH_MEASUREMENTS_FAMBO_DUAL_LOOP_20261231_BULK_LOOP_H_

#include <array>
#include <cstddef>
#include <cstdint>
#include <string_view>
#include <utility>

#include "mbo/hash/measurements/fambo_search_20261230/fambo_candidate.h"

#if defined(__GNUC__) || defined(__clang__)
# define MBO_PRIVATE_BULK_INLINE [[gnu::always_inline]]
#else
# define MBO_PRIVATE_BULK_INLINE
#endif

namespace mbo::hash::measurements::fambo_dual_loop {
namespace bulk_internal {
namespace source = ::mbo::hash::measurements::fambo_search::candidate_internal;
using U64 = std::uint64_t;

enum class LoopKind { kLength, kPointer, kBiased, kBorrow };

template<std::size_t kLanes, std::size_t kUnroll, LoopKind kKind>
struct Algorithm {
  static_assert(kLanes == 6 || kLanes == 7);
  static_assert(kUnroll >= 1 && kUnroll <= 8);
  static constexpr auto kOptions = source::Options{.lanes = kLanes, .constants = 8, .unroll = 4};
  static constexpr std::size_t kWindow = 16 * kLanes;
  static constexpr std::size_t kBatch = kUnroll * kWindow;
  static constexpr auto kIndices = std::make_index_sequence<kLanes>{};

  template<std::size_t... kLane>
  MBO_PRIVATE_BULK_INLINE static constexpr void Window(
      const char* data,
      std::array<U64, kLanes>& states,
      std::index_sequence<kLane...>) noexcept {
    ((states.at(kLane) = source::Mul128Fold64(
          source::Load64(data + kLane * 16) ^ source::kSecrets.at(kLane),
          source::Load64(data + kLane * 16 + 8) ^ states.at(kLane))),
     ...);
  }

  template<std::size_t... kBlock>
  MBO_PRIVATE_BULK_INLINE static constexpr void Batch(
      const char*& data,
      std::array<U64, kLanes>& states,
      std::index_sequence<kBlock...>) noexcept {
    (Window(data + kBlock * kWindow, states, kIndices), ...);
    data += kBatch;
  }

  MBO_PRIVATE_BULK_INLINE static constexpr U64 GetHash64(std::string_view key, U64 seed = 0) noexcept {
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
      if constexpr (kKind == LoopKind::kLength) {
        while (size > kBatch) {
          Batch(data, states, std::make_index_sequence<kUnroll>{});
          size -= kBatch;
        }
      } else if constexpr (kKind == LoopKind::kPointer) {
        if (size > kBatch) {
          const char* const end = data + size;
          const char* const stop = end - kBatch;
          // NOLINTNEXTLINE(cppcoreguidelines-avoid-do-while): preserve the measured pointer-loop control.
          do {
            Batch(data, states, std::make_index_sequence<kUnroll>{});
          } while (data < stop);
          size = static_cast<std::size_t>(end - data);
        }
      } else if constexpr (kKind == LoopKind::kBiased) {
        if (size > kBatch) {
          // Test the pre-subtraction value so AArch64 can reuse SUBS flags.
          // Unsigned wrap is intentional; adding the bias restores the remainder.
          std::size_t counter = size - kBatch;
          for (;;) {
            Batch(data, states, std::make_index_sequence<kUnroll>{});
            const std::size_t previous = counter;
            counter -= kBatch;
            if (previous <= kBatch) {
              break;
            }
          }
          size = counter + kBatch;
        }
      } else {
        if (size > kBatch) {
          std::size_t counter = size - kBatch - 1;
          for (;;) {
            Batch(data, states, std::make_index_sequence<kUnroll>{});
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
          size = counter + kBatch + 1;
        }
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
}  // namespace bulk_internal
}  // namespace mbo::hash::measurements::fambo_dual_loop

#undef MBO_PRIVATE_BULK_INLINE

#endif  // MBO_HASH_MEASUREMENTS_FAMBO_DUAL_LOOP_20261231_BULK_LOOP_H_
