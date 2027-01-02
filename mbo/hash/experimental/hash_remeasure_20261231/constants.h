// SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
// SPDX-License-Identifier: Apache-2.0
#ifndef MBO_HASH_MEASUREMENTS_HASH_REMEASURE_20261231_CONSTANTS_H_
#define MBO_HASH_MEASUREMENTS_HASH_REMEASURE_20261231_CONSTANTS_H_
#include <array>
#include <cstddef>
#include <cstdint>
#include <string_view>
#include <utility>

#include "mbo/hash/measurements/fambo_tembo_layout_20261231/layout.h"
#if defined(__GNUC__) || defined(__clang__)
# define MBO_PRIVATE_CONSTANT_INLINE [[gnu::always_inline]]
#else
# define MBO_PRIVATE_CONSTANT_INLINE
#endif
namespace mbo::hash::measurements::hash_remeasure {
namespace constant_internal {
namespace source = ::mbo::hash::measurements::fambo_search::candidate_internal;
namespace prior = ::mbo::hash::measurements::fambo_tembo_layout;
using U64 = std::uint64_t;
extern const std::array<U64, 6> kRuntimeSecrets;
enum class Placement { kLiteral, kEntry, kTable, kTableEntry };

// These are natural source-level placements. The compiler remains free to
// fold, hoist, merge, or defer loads; the measured assembly records that choice.
template<Placement kPlacement, std::size_t kCount>
struct Secrets {
  std::array<U64, kCount> values{};

  MBO_PRIVATE_CONSTANT_INLINE constexpr Secrets() noexcept {
    if constexpr (kPlacement == Placement::kEntry || kPlacement == Placement::kTableEntry) {
      for (std::size_t index = 0; index < kCount; ++index) {
        if consteval {
          values.at(index) = source::kSecrets.at(index);
        } else {
          if constexpr (kPlacement == Placement::kTableEntry) {
            values.at(index) = kRuntimeSecrets.at(index);
          } else {
            values.at(index) = source::kSecrets.at(index);
          }
        }
      }
    }
  }

  template<std::size_t kIndex>
  MBO_PRIVATE_CONSTANT_INLINE constexpr U64 Get() const noexcept {
    static_assert(kIndex < kCount);
    if consteval {
      return source::kSecrets.at(kIndex);
    } else {
      if constexpr (kPlacement == Placement::kLiteral) {
        return source::kSecrets.at(kIndex);
      } else if constexpr (kPlacement == Placement::kTable) {
        return kRuntimeSecrets.at(kIndex);
      } else {
        return values.at(kIndex);
      }
    }
  }
};

template<Placement kPlacement>
struct FamboSix {
  using Constants = Secrets<kPlacement, 6>;
  static constexpr auto kBase = source::Options{.lanes = 6, .constants = 8, .unroll = 4};

  template<std::size_t kLane>
  MBO_PRIVATE_CONSTANT_INLINE static constexpr void Prefix(
      const char* data,
      std::size_t size,
      U64 seed,
      U64& first,
      const Constants& constants) noexcept {
    constexpr auto kIndices = std::to_array<std::size_t>({2, 3, 1});
    if (size > kLane * 16 + 16) {
      first ^= source::Mul128Fold64(
          source::Load64(data + kLane * 16) ^ constants.template Get<kIndices.at(kLane)>(),
          source::PrefixRight<kBase, kLane>(data, seed));
      if constexpr (kLane < 2) {
        Prefix<kLane + 1>(data, size, seed, first, constants);
      }
    }
  }

  template<std::size_t... kLane>
  MBO_PRIVATE_CONSTANT_INLINE static constexpr void Window(
      const char*& data,
      std::size_t& size,
      std::array<U64, 6>& states,
      const Constants& constants,
      std::index_sequence<kLane...>) noexcept {
    ((states.at(kLane) = source::Mul128Fold64(
          source::Load64(data + kLane * 16) ^ constants.template Get<kLane>(),
          source::Load64(data + kLane * 16 + 8) ^ states.at(kLane))),
     ...);
    data += 96;
    size -= 96;
  }

  template<std::size_t kLane = 0>
  MBO_PRIVATE_CONSTANT_INLINE static constexpr void Tail(
      const char* data,
      std::size_t size,
      U64& seed,
      const Constants& constants) noexcept {
    if (size > kLane * 16 + 16) {
      seed = source::Mul128Fold64(
          source::Load64(data + kLane * 16) ^ constants.template Get<kLane % 2 == 0 ? 2 : 1>(),
          source::Load64(data + kLane * 16 + 8) ^ seed);
      if constexpr (kLane < 4) {
        Tail<kLane + 1>(data, size, seed, constants);
      }
    }
  }

  MBO_PRIVATE_CONSTANT_INLINE static constexpr U64 Finish(
      const char* data,
      std::size_t size,
      std::size_t original,
      U64 seed,
      const Constants& constants) noexcept {
    const auto product = source::Mult128(
        source::Load64(data + size - 16) ^ constants.template Get<0>() ^ original,
        source::Load64(data + size - 8) ^ seed);
    return source::Mul128Fold64(
        product.h1 ^ constants.template Get<1>(), product.h2 ^ constants.template Get<2>() ^ size);
  }

  MBO_PRIVATE_CONSTANT_INLINE static constexpr U64 GetHash64(std::string_view key, U64 seed = 0) noexcept {
    const Constants constants;
    // Seed expansion and compile-time prefix seed salts retain their existing
    // folding. Only data-word XOR constants use the placement policy.
    seed = source::Prepare(seed);
    if (key.size() <= 16) {
      const auto input = source::LoadSmall(key.data(), key.size());
      const auto product = source::Mult128(input.a ^ constants.template Get<0>(), input.b ^ seed);
      return source::Mul128Fold64(product.h1 ^ constants.template Get<1>(), product.h2 ^ key.size());
    }
    if (key.size() <= 64) {
      U64 first = 0;
      Prefix<0>(key.data(), key.size(), seed, first, constants);
      return Finish(key.data(), key.size(), key.size(), first, constants);
    }
    const char* data = key.data();
    std::size_t size = key.size();
    constexpr auto kIndices = std::make_index_sequence<6>{};
    if (size > 96) {
      auto states = source::Initial<kBase>(seed, size, kIndices);
      while (size > 384) {
        Window(data, size, states, constants, kIndices);
        Window(data, size, states, constants, kIndices);
        Window(data, size, states, constants, kIndices);
        Window(data, size, states, constants, kIndices);
      }
      while (size > 96) {
        Window(data, size, states, constants, kIndices);
      }
      seed = source::Reduce(states, kIndices);
    }
    Tail(data, size, seed, constants);
    return Finish(data, size, key.size(), seed, constants);
  }
};

template<Placement kPlacement>
struct TemboFive {
  using Constants = Secrets<kPlacement, 4>;
  using Base = prior::Tembo5FlatUnroll1;

  template<std::size_t... kLane>
  MBO_PRIVATE_CONSTANT_INLINE static constexpr void Window(
      const char*& data,
      std::size_t& size,
      std::array<U64, 5>& states,
      const Constants& constants,
      std::index_sequence<kLane...>) noexcept {
    ((states.at(kLane) = source::Mul128Fold64(
          source::Load64(data + kLane * 16) ^ constants.template Get<kLane % 4>(),
          source::Load64(data + kLane * 16 + 8) ^ states.at(kLane))),
     ...);
    data += 80;
    size -= 80;
  }

  template<std::size_t kLane = 0>
  MBO_PRIVATE_CONSTANT_INLINE static constexpr void Tail(
      const char* data,
      std::size_t size,
      U64& seed,
      const Constants& constants) noexcept {
    constexpr auto kOffset = kLane == 0 ? 2 : kLane == 2 ? 0 : kLane;
    if (size > (kLane + 1) * 16) {
      seed = source::Mul128Fold64(
          source::Load64(data + kLane * 16) ^ constants.template Get<(5 + kOffset) % 4>(),
          source::Load64(data + kLane * 16 + 8) ^ seed);
      if constexpr (kLane < 3) {
        Tail<kLane + 1>(data, size, seed, constants);
      }
    }
  }

  MBO_PRIVATE_CONSTANT_INLINE static constexpr U64 GetHash64(std::string_view key, U64 seed = 0) noexcept {
    const Constants constants;
    seed = source::Prepare(seed);
    if (key.size() <= 16) {
      const auto input = source::LoadSmall(key.data(), key.size());
      const auto product = source::Mult128(input.a ^ constants.template Get<2>(), input.b ^ seed);
      return source::Mul128Fold64(product.h1 ^ constants.template Get<3>(), product.h2 ^ key.size());
    }
    const char* data = key.data();
    std::size_t size = key.size();
    constexpr auto kIndices = std::make_index_sequence<5>{};
    if (size >= 80) {
      auto states = Base::Initial(seed, size, kIndices);
      do {
        Window(data, size, states, constants, kIndices);
      } while (size >= 80);
      seed = Base::Reduce(states, kIndices);
    }
    Tail(data, size, seed, constants);
    const auto product = source::Mult128(
        source::Load64(data + size - 16) ^ constants.template Get<0>(), source::Load64(data + size - 8) ^ seed);
    return source::Mul128Fold64(
        product.h1 ^ constants.template Get<1>(), product.h2 ^ constants.template Get<2>() ^ size);
  }
};
}  // namespace constant_internal

using F6Literal = constant_internal::FamboSix<constant_internal::Placement::kLiteral>;
using F6Entry = constant_internal::FamboSix<constant_internal::Placement::kEntry>;
using F6Table = constant_internal::FamboSix<constant_internal::Placement::kTable>;
using F6TableEntry = constant_internal::FamboSix<constant_internal::Placement::kTableEntry>;
using T5Literal = constant_internal::TemboFive<constant_internal::Placement::kLiteral>;
using T5Entry = constant_internal::TemboFive<constant_internal::Placement::kEntry>;
using T5Table = constant_internal::TemboFive<constant_internal::Placement::kTable>;
using T5TableEntry = constant_internal::TemboFive<constant_internal::Placement::kTableEntry>;
}  // namespace mbo::hash::measurements::hash_remeasure

#undef MBO_PRIVATE_CONSTANT_INLINE
#endif
