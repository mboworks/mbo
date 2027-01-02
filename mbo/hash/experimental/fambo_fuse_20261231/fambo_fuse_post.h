// SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
// SPDX-License-Identifier: Apache-2.0
#ifndef MBO_HASH_MEASUREMENTS_FAMBO_FUSE_20261231_FAMBO_FUSE_POST_H_
#define MBO_HASH_MEASUREMENTS_FAMBO_FUSE_20261231_FAMBO_FUSE_POST_H_

#include <bit>
#include <cstddef>
#include <cstdint>
#include <string_view>
#include <utility>

#include "mbo/hash/measurements/fambo_fuse_20261231/fambo_fuse.h"

#if defined(__GNUC__) || defined(__clang__)
# define MBO_PRIVATE_FUSE_INLINE [[gnu::always_inline]]
#else
# define MBO_PRIVATE_FUSE_INLINE
#endif

namespace mbo::hash::measurements::fambo_fuse {
namespace fuse_internal {
struct PostOptions {
  std::size_t pairs = 1;
  bool xor_only = false;
  std::size_t unroll = 4;
  bool preserve_short = false;
};

template<PostOptions kOptions>
struct PostAlgorithm {
  static_assert(kOptions.pairs == 1 || kOptions.pairs == 2);
  static_assert(kOptions.unroll == 1 || kOptions.unroll == 4);
  static constexpr auto kBase = source::Options{.lanes = 6, .constants = 8, .unroll = kOptions.unroll};

  template<bool kShort>
  MBO_PRIVATE_FUSE_INLINE static constexpr U64 Finish(U64 left, U64 right, std::size_t length) noexcept {
    const auto product = source::Mult128(left, right);
    left = product.h1 ^ source::kSecrets.at(1);
    right = product.h2 ^ (kShort ? 0 : source::kSecrets.at(2)) ^ length;
    if constexpr (kOptions.xor_only) {
      left ^= std::rotl(right, 17);
    } else {
      left += std::rotl(right, 17);
    }
    right ^= std::rotl(left, 29);
    if constexpr (kOptions.pairs == 2) {
      left += std::rotl(right, 41);
      right ^= std::rotl(left, 23);
    }
    return left ^ right;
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

using FamboFusePostXor = fuse_internal::PostAlgorithm<fuse_internal::PostOptions{.xor_only = true}>;
using FamboFusePostArx2 = fuse_internal::PostAlgorithm<fuse_internal::PostOptions{}>;
using FamboFusePostArx4 = fuse_internal::PostAlgorithm<fuse_internal::PostOptions{.pairs = 2}>;
}  // namespace mbo::hash::measurements::fambo_fuse

#undef MBO_PRIVATE_FUSE_INLINE
#endif  // MBO_HASH_MEASUREMENTS_FAMBO_FUSE_20261231_FAMBO_FUSE_POST_H_
