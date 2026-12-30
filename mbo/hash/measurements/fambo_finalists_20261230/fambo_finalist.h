// SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
// SPDX-License-Identifier: Apache-2.0
#ifndef MBO_HASH_MEASUREMENTS_FAMBO_FINALISTS_20261230_FAMBO_FINALIST_H_
#define MBO_HASH_MEASUREMENTS_FAMBO_FINALISTS_20261230_FAMBO_FINALIST_H_

#include <cstddef>
#include <cstdint>
#include <string_view>
#include <utility>

#include "mbo/hash/measurements/fambo_search_20261230/fambo_candidate.h"

namespace mbo::hash::measurements::fambo_finalists {
namespace finalist_internal {
namespace source = ::mbo::hash::measurements::fambo_search::candidate_internal;

consteval auto Options(std::size_t lanes, std::size_t unroll, bool separate) {
  return source::Options{.lanes = lanes, .unroll = unroll, .outline = separate};
}

template<std::size_t kLanes, std::size_t kUnroll, bool kSeparate>
using Layout = source::Algorithm<Options(kLanes, kUnroll, kSeparate)>;

// Fixed prefix counts expose each medium-size case independently. They retain
// the existing six/seven-lane algorithms' exact operands and finalization.
template<std::size_t... kLane>
#if defined(__GNUC__) || defined(__clang__)
[[gnu::always_inline]] constexpr std::uint64_t Medium(
#else
constexpr std::uint64_t Medium(
#endif
    std::string_view key,
    std::uint64_t seed,
    std::index_sequence<kLane...> /*indices*/) {
  constexpr auto kOptions = Options(6, 2, false);
  // The prefix helpers consume fixed-width binary words, not C strings.
  const char* const data = key.data();
  const auto first =
      (source::Mul128Fold64(source::PrefixLeft<kOptions, kLane>(data), source::PrefixRight<kOptions, kLane>(data, seed))
       ^ ...);
  const auto product = source::Mult128(
      source::Load64(data + key.size() - 16) ^ source::kSecrets.at(0) ^ key.size(),
      source::Load64(data + key.size() - 8) ^ first);
  return source::Mul128Fold64(product.h1 ^ source::kSecrets.at(1), product.h2 ^ source::kSecrets.at(2) ^ key.size());
}

template<std::size_t kLanes>
struct Dispatch {
#if defined(__GNUC__) || defined(__clang__)
  [[gnu::always_inline]]
#endif
  static constexpr std::uint64_t GetHash64(std::string_view key, std::uint64_t seed = 0) noexcept {
    if (key.size() <= 16) {
      return source::Small(key, seed);
    }
    seed = source::Prepare(seed);
    if (key.size() <= 32) {
      return Medium(key, seed, std::make_index_sequence<1>{});
    }
    if (key.size() <= 48) {
      return Medium(key, seed, std::make_index_sequence<2>{});
    }
    if (key.size() <= 64) {
      return Medium(key, seed, std::make_index_sequence<3>{});
    }
    return source::LongCore<Options(kLanes, 2, false)>(key, seed);
  }
};
}  // namespace finalist_internal

using Fambo6Unroll1 = finalist_internal::Layout<6, 1, false>;
using Fambo6Unroll2 = finalist_internal::Layout<6, 2, false>;
using Fambo6Separate = finalist_internal::Layout<6, 4, true>;
using Fambo6Dispatch = finalist_internal::Dispatch<6>;
using Fambo7Unroll1 = finalist_internal::Layout<7, 1, false>;
using Fambo7Unroll2 = finalist_internal::Layout<7, 2, false>;
using Fambo7Separate = finalist_internal::Layout<7, 4, true>;
using Fambo7Dispatch = finalist_internal::Dispatch<7>;

}  // namespace mbo::hash::measurements::fambo_finalists

#endif  // MBO_HASH_MEASUREMENTS_FAMBO_FINALISTS_20261230_FAMBO_FINALIST_H_
