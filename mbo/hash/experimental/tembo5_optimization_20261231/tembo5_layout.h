// SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
// SPDX-License-Identifier: Apache-2.0
#ifndef MBO_HASH_MEASUREMENTS_TEMBO5_OPTIMIZATION_20261231_TEMBO5_LAYOUT_H_
#define MBO_HASH_MEASUREMENTS_TEMBO5_OPTIMIZATION_20261231_TEMBO5_LAYOUT_H_

#include <array>
#include <cstddef>
#include <cstdint>
#include <string_view>
#include <utility>

#include "mbo/hash/measurements/fambo_tembo_layout_20261231/layout.h"

#if defined(__GNUC__) || defined(__clang__)
# define MBO_PRIVATE_TEMBO5_INLINE [[gnu::always_inline]]
# define MBO_PRIVATE_TEMBO5_NOINLINE [[gnu::noinline]]
#else
# define MBO_PRIVATE_TEMBO5_INLINE
# define MBO_PRIVATE_TEMBO5_NOINLINE
#endif

namespace mbo::hash::measurements::tembo5_optimization {
namespace opt_internal {
using U64 = std::uint64_t;
namespace prior = ::mbo::hash::measurements::fambo_tembo_layout;
namespace secrets = ::mbo::hash::tembo::tembo_internal;
using Base = prior::Tembo5FlatUnroll1;
static_assert(secrets::DefaultSeedLengthMixing(5, 4, false) == tembo::SeedLengthMixing::kDisabled);

struct Options {
  bool lean_small = false;
  bool end_bulk = false;
  bool end_large = false;
  bool preload_final = false;
  bool outline_bulk = false;
};

template<Options kOptions>
struct Algorithm {
  template<std::size_t... kLane>
  MBO_PRIVATE_TEMBO5_INLINE static constexpr void PointerWindow(
      const char*& data,
      std::array<U64, 5>& states,
      std::index_sequence<kLane...>) noexcept {
    ((states.at(kLane) = hash_internal::Mul128Fold64(
          hash_internal::Load64(data + (kLane * 16)) ^ secrets::kSecretCodes.at(kLane % 4),
          hash_internal::Load64(data + (kLane * 16) + 8) ^ states.at(kLane))),
     ...);
    data += 80;
  }

  MBO_PRIVATE_TEMBO5_NOINLINE static constexpr U64 OutlinedLong(std::string_view key, U64 seed) noexcept {
    return Base::Long(key, seed);
  }

  MBO_PRIVATE_TEMBO5_INLINE static constexpr U64 Long(std::string_view key, U64 seed) noexcept {
    if constexpr (kOptions.outline_bulk) {
      if (key.size() >= 80) {
        return OutlinedLong(key, seed);
      }
      return Base::Long(key, seed);
    } else if constexpr (kOptions.end_large) {
      if (key.size() < 1'280) {
        return Base::Long(key, seed);
      }
    }
    if constexpr (!kOptions.end_bulk && !kOptions.end_large && !kOptions.preload_final) {
      return Base::Long(key, seed);
    } else {
      const char* data = key.data();
      std::size_t size = key.size();
      constexpr auto kIndices = std::make_index_sequence<5>{};
      U64 final_left = 0;
      U64 final_right = 0;
      if constexpr (kOptions.preload_final) {
        final_left = hash_internal::Load64(data + size - 16) ^ secrets::kSecretCodes.at(0);
        final_right = hash_internal::Load64(data + size - 8);
      }
      if (size >= 80) {
        auto states = Base::Initial(seed, size, kIndices);
        if constexpr (kOptions.end_bulk || kOptions.end_large) {
          const auto remaining = size % 80;
          const char* const end = data + size - remaining;
          // NOLINTNEXTLINE(cppcoreguidelines-avoid-do-while): mirror the established bulk loop.
          do {
            PointerWindow(data, states, kIndices);
          } while (data < end);
          size = remaining;
        } else {
          // NOLINTNEXTLINE(cppcoreguidelines-avoid-do-while): mirror the established bulk loop.
          do {
            Base::Window(data, size, states, kIndices);
          } while (size >= 80);
        }
        seed = Base::Reduce(states, kIndices);
      }
      Base::Tail(data, size, seed);
      if constexpr (kOptions.preload_final) {
        const auto product = hash_internal::Mult128(final_left, final_right ^ seed);
        return hash_internal::Mul128Fold64(
            product.h1 ^ secrets::kSecretCodes.at(1), product.h2 ^ secrets::kSecretCodes.at(2) ^ size);
      } else {
        return Base::Finish(data, size, seed);
      }
    }
  }

  MBO_PRIVATE_TEMBO5_INLINE static constexpr U64 GetHash64(std::string_view key, U64 seed = 0) noexcept {
    seed = prior::layout_internal::fambo_source::Prepare(seed);
    if (key.size() <= 16) {
      const auto input = [&] {
        if constexpr (kOptions.lean_small) {
          return prior::layout_internal::fambo_source::LoadSmall(key.data(), key.size());
        } else {
          return hash_internal::LoadSmall(key.data(), key.size());
        }
      }();
      const auto product = hash_internal::Mult128(input.a ^ secrets::kSecretCodes.at(2), input.b ^ seed);
      return hash_internal::Mul128Fold64(product.h1 ^ secrets::kSecretCodes.at(3), product.h2 ^ key.size());
    }
    return Long(key, seed);
  }
};
}  // namespace opt_internal

using Tembo5Baseline = ::mbo::hash::tembo::Algorithm<5, 4, false>;
using Tembo5LeanShort = opt_internal::Algorithm<opt_internal::Options{.lean_small = true}>;
using Tembo5EndBulk = opt_internal::Algorithm<opt_internal::Options{.end_bulk = true}>;
using Tembo5EndLarge = opt_internal::Algorithm<opt_internal::Options{.end_large = true}>;
using Tembo5PreloadFinal = opt_internal::Algorithm<opt_internal::Options{.preload_final = true}>;
using Tembo5OutlineBulk = opt_internal::Algorithm<opt_internal::Options{.outline_bulk = true}>;

}  // namespace mbo::hash::measurements::tembo5_optimization

#undef MBO_PRIVATE_TEMBO5_INLINE
#undef MBO_PRIVATE_TEMBO5_NOINLINE
#endif  // MBO_HASH_MEASUREMENTS_TEMBO5_OPTIMIZATION_20261231_TEMBO5_LAYOUT_H_
