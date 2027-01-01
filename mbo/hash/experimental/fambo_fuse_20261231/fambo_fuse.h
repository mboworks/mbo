// SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
// SPDX-License-Identifier: Apache-2.0
#ifndef MBO_HASH_MEASUREMENTS_FAMBO_FUSE_20261231_FAMBO_FUSE_H_
#define MBO_HASH_MEASUREMENTS_FAMBO_FUSE_20261231_FAMBO_FUSE_H_

#include <bit>
#include <cstddef>
#include <cstdint>
#include <string_view>
#include <utility>

#include "mbo/hash/measurements/fambo_search_20261230/fambo_candidate.h"

#if defined(__GNUC__) || defined(__clang__)
# define MBO_PRIVATE_FUSE_INLINE [[gnu::always_inline]]
#else
# define MBO_PRIVATE_FUSE_INLINE
#endif

namespace mbo::hash::measurements::fambo_fuse {
namespace fuse_internal {
namespace source = ::mbo::hash::measurements::fambo_search::candidate_internal;
using U64 = std::uint64_t;

enum class Mixing : std::uint8_t { kOriginal, kBare, kXorRotate, kAddRotate };

struct Options {
  Mixing mixing = Mixing::kXorRotate;
  std::size_t unroll = 4;
  int first_rotation = 17;
  int second_rotation = 29;
  bool post_shift = false;
  bool preserve_short = false;
};

template<Options kOptions>
struct Algorithm {
  static_assert(kOptions.unroll == 1 || kOptions.unroll == 4);
  static_assert(kOptions.first_rotation > 0 && kOptions.first_rotation < 64);
  static_assert(kOptions.second_rotation > 0 && kOptions.second_rotation < 64);
  static constexpr auto kBase = source::Options{.lanes = 6, .constants = 8, .unroll = kOptions.unroll};

  template<bool kShort>
  MBO_PRIVATE_FUSE_INLINE static constexpr U64 Finish(U64 left, U64 right, std::size_t length) noexcept {
    constexpr U64 kRightTag = kShort ? 0 : source::kSecrets.at(2);
    if constexpr (kOptions.mixing == Mixing::kOriginal) {
      const auto product = source::Mult128(left, right);
      return source::Mul128Fold64(product.h1 ^ source::kSecrets.at(1), product.h2 ^ kRightTag ^ length);
    } else {
      left ^= source::kSecrets.at(1);
      right ^= kRightTag ^ length;
      if constexpr (kOptions.mixing == Mixing::kXorRotate) {
        left ^= std::rotl(right, kOptions.first_rotation);
        right ^= std::rotl(left, kOptions.second_rotation);
      } else if constexpr (kOptions.mixing == Mixing::kAddRotate) {
        left += std::rotl(right, kOptions.first_rotation);
        right ^= std::rotl(left, kOptions.second_rotation);
      }
      const auto result = source::Mul128Fold64(left, right);
      if constexpr (kOptions.post_shift) {
        return result ^ (result >> 32U);
      } else {
        return result;
      }
    }
  }

  MBO_PRIVATE_FUSE_INLINE static constexpr U64 Small(std::string_view key, U64 seed) noexcept {
    if constexpr (kOptions.preserve_short) {
      return source::Small(key, seed);
    } else {
      const auto input = source::LoadSmall(key.data(), key.size());
      return Finish<true>(input.a ^ source::kSecrets.at(0), input.b ^ source::Prepare(seed), key.size());
    }
  }

  MBO_PRIVATE_FUSE_INLINE static constexpr U64 Medium(std::string_view key, U64 seed) noexcept {
    U64 first = 0;
    source::Prefix<kBase, 0>(key.data(), key.size(), seed, first);
    return Finish<false>(
        source::Load64(key.data() + key.size() - 16) ^ source::kSecrets.at(0) ^ key.size(),
        source::Load64(key.data() + key.size() - 8) ^ first, key.size());
  }

  MBO_PRIVATE_FUSE_INLINE static constexpr U64 Long(std::string_view key, U64 seed) noexcept {
    const char* data = key.data();
    std::size_t size = key.size();
    constexpr auto kIndices = std::make_index_sequence<kBase.lanes>{};
    constexpr auto kWindow = kBase.lanes * 16;
    if (size > kWindow) {
      auto states = source::Initial<kBase>(seed, size, kIndices);
      while (size > kWindow * kOptions.unroll) {
        source::Window<kBase>(data, size, states, kIndices);
        if constexpr (kOptions.unroll == 4) {
          source::Window<kBase>(data, size, states, kIndices);
          source::Window<kBase>(data, size, states, kIndices);
          source::Window<kBase>(data, size, states, kIndices);
        }
      }
      while (size > kWindow) {
        source::Window<kBase>(data, size, states, kIndices);
      }
      seed = source::Reduce(states, kIndices);
    }
    source::Tail<kBase, 0>(data, size, seed);
    return Finish<false>(
        source::Load64(data + size - 16) ^ source::kSecrets.at(0) ^ key.size(), source::Load64(data + size - 8) ^ seed,
        size);
  }

  MBO_PRIVATE_FUSE_INLINE static constexpr U64 GetHash64(std::string_view key, U64 seed = 0) noexcept {
    if (key.size() <= 16) {
      return Small(key, seed);
    }
    seed = source::Prepare(seed);
    if (key.size() <= 64) {
      return Medium(key, seed);
    }
    return Long(key, seed);
  }
};

}  // namespace fuse_internal

using FamboFuse = fuse_internal::Algorithm<fuse_internal::Options{}>;
using FamboFuseUnroll1 = fuse_internal::Algorithm<fuse_internal::Options{.unroll = 1}>;
using FamboFuseOriginal = fuse_internal::Algorithm<fuse_internal::Options{.mixing = fuse_internal::Mixing::kOriginal}>;
using FamboFuseBare = fuse_internal::Algorithm<fuse_internal::Options{.mixing = fuse_internal::Mixing::kBare}>;
using FamboFuseArx = fuse_internal::Algorithm<fuse_internal::Options{.mixing = fuse_internal::Mixing::kAddRotate}>;
using FamboFuseRotate23 = fuse_internal::Algorithm<fuse_internal::Options{.first_rotation = 23, .second_rotation = 41}>;
using FamboFuseShift = fuse_internal::Algorithm<fuse_internal::Options{.post_shift = true}>;
using FamboFuseKeepShort = fuse_internal::Algorithm<fuse_internal::Options{.preserve_short = true}>;
using FamboFuseArxKeepShort = fuse_internal::Algorithm<
    fuse_internal::Options{.mixing = fuse_internal::Mixing::kAddRotate, .preserve_short = true}>;

}  // namespace mbo::hash::measurements::fambo_fuse

#undef MBO_PRIVATE_FUSE_INLINE

#endif  // MBO_HASH_MEASUREMENTS_FAMBO_FUSE_20261231_FAMBO_FUSE_H_
