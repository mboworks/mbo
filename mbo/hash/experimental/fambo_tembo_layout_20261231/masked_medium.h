// SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
// SPDX-License-Identifier: Apache-2.0
#ifndef MBO_HASH_MEASUREMENTS_FAMBO_TEMBO_LAYOUT_20261231_MASKED_MEDIUM_H_
#define MBO_HASH_MEASUREMENTS_FAMBO_TEMBO_LAYOUT_20261231_MASKED_MEDIUM_H_

#include <cstddef>
#include <cstdint>
#include <string_view>

#include "mbo/hash/measurements/fambo_tembo_layout_20261231/layout.h"

#if defined(__GNUC__) || defined(__clang__)
# define MBO_PRIVATE_MASKED_INLINE [[gnu::always_inline]]
#else
# define MBO_PRIVATE_MASKED_INLINE
#endif

namespace mbo::hash::measurements::fambo_tembo_layout {
namespace layout_internal {

// Evaluate a fixed number of products with valid clamped reads. Masks discard
// absent prefixes; this deliberately trades arithmetic for conditional work.
template<std::size_t kLanes, std::size_t kUnroll>
struct FamboMasked {
  template<std::size_t kLane>
  MBO_PRIVATE_MASKED_INLINE static constexpr U64 Prefix(const char* data, std::size_t size, U64 seed) noexcept {
    constexpr auto kSecretIndices = std::to_array<std::size_t>({2, 3, 1});
    const U64 mask = U64{0} - static_cast<U64>(size > (kLane + 1) * 16);
    const auto offset = (kLane * 16) & mask;
    return Mul128Fold64(
               Load64(data + offset) ^ fambo_source::kSecrets.at(kSecretIndices.at(kLane)),
               Load64(data + offset + 8) ^ seed ^ fambo_source::PrefixSalt<kLane>())
           & mask;
  }

  MBO_PRIVATE_MASKED_INLINE static constexpr U64 GetHash64(std::string_view key, U64 seed = 0) noexcept {
    if (key.size() <= 16) {
      return fambo_source::Small(key, seed);
    }
    seed = fambo_source::Prepare(seed);
    if (key.size() > 64) {
      return fambo_source::LongCore<finalists::Options(kLanes, kUnroll, false)>(key, seed);
    }
    const char* const data = key.data();
    const auto first =
        Prefix<0>(data, key.size(), seed) ^ Prefix<1>(data, key.size(), seed) ^ Prefix<2>(data, key.size(), seed);
    const auto product = Mult128(
        Load64(data + key.size() - 16) ^ fambo_source::kSecrets.at(0) ^ key.size(),
        Load64(data + key.size() - 8) ^ first);
    return Mul128Fold64(
        product.h1 ^ fambo_source::kSecrets.at(1), product.h2 ^ fambo_source::kSecrets.at(2) ^ key.size());
  }
};

template<std::size_t kUnroll>
struct Tembo5Masked {
  using Base = TemboLayout<Tembo5Options(kUnroll)>;

  template<std::size_t kLane>
  MBO_PRIVATE_MASKED_INLINE static constexpr U64 Step(const char* data, std::size_t size, U64 seed) noexcept {
    constexpr std::size_t kSecretOffset = kLane == 0 ? 2 : kLane == 2 ? 0 : kLane;
    const U64 mask = U64{0} - static_cast<U64>(size > (kLane + 1) * 16);
    const auto offset = (kLane * 16) & mask;
    const auto mixed = Mul128Fold64(
        Load64(data + offset) ^ tembo_source::kSecretCodes.at((5 + kSecretOffset) % 4),
        Load64(data + offset + 8) ^ seed);
    return seed ^ ((seed ^ mixed) & mask);
  }

  MBO_PRIVATE_MASKED_INLINE static constexpr U64 GetHash64(std::string_view key, U64 seed = 0) noexcept {
    if (key.size() <= 16) {
      return Base::GetHash64(key, seed);
    }
    seed = fambo_source::Prepare(seed);
    if (key.size() >= Base::kWindow) {
      return Base::Long(key, seed);
    }
    seed = Step<0>(key.data(), key.size(), seed);
    seed = Step<1>(key.data(), key.size(), seed);
    seed = Step<2>(key.data(), key.size(), seed);
    seed = Step<3>(key.data(), key.size(), seed);
    return Base::Finish(key.data(), key.size(), seed);
  }
};

}  // namespace layout_internal

using Fambo5MaskedUnroll1 = layout_internal::FamboMasked<5, 1>;
using Fambo5MaskedUnroll4 = layout_internal::FamboMasked<5, 4>;
using Fambo6MaskedUnroll1 = layout_internal::FamboMasked<6, 1>;
using Fambo6MaskedUnroll4 = layout_internal::FamboMasked<6, 4>;
using Fambo7MaskedUnroll4 = layout_internal::FamboMasked<7, 4>;
using Tembo5MaskedUnroll1 = layout_internal::Tembo5Masked<1>;
using Tembo5MaskedUnroll4 = layout_internal::Tembo5Masked<4>;

}  // namespace mbo::hash::measurements::fambo_tembo_layout

#undef MBO_PRIVATE_MASKED_INLINE

#endif  // MBO_HASH_MEASUREMENTS_FAMBO_TEMBO_LAYOUT_20261231_MASKED_MEDIUM_H_
