// SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
// SPDX-License-Identifier: Apache-2.0
#ifndef MBO_HASH_MEASUREMENTS_FAMBO_FUSE_20261231_FAMBO_FUSE_LEAN_H_
#define MBO_HASH_MEASUREMENTS_FAMBO_FUSE_20261231_FAMBO_FUSE_LEAN_H_

#include <bit>
#include <cstddef>
#include <cstdint>
#include <string_view>
#include <utility>

#include "mbo/hash/measurements/fambo_fuse_20261231/fambo_fuse.h"
#include "mbo/hash/measurements/fambo_fuse_20261231/fambo_fuse_rounds.h"

#if defined(__GNUC__) || defined(__clang__)
# define MBO_PRIVATE_FUSE_INLINE [[gnu::always_inline]]
#else
# define MBO_PRIVATE_FUSE_INLINE
#endif
namespace mbo::hash::measurements::fambo_fuse {
namespace fuse_internal {
struct LeanOptions {
  int pairs = 2;
  std::size_t right_secret = source::kSecrets.size();
  int first_rotation = 13;
  int second_rotation = 37;
  int length_mode = 0;
};

template<LeanOptions kOptions>
struct LeanAlgorithm {
  static_assert(kOptions.pairs >= 1 && kOptions.pairs <= 3);
  static_assert(kOptions.right_secret <= source::kSecrets.size());
  static_assert(kOptions.first_rotation > 0 && kOptions.first_rotation < 64);
  static_assert(kOptions.second_rotation > 0 && kOptions.second_rotation < 64);
  static_assert(kOptions.length_mode >= 0 && kOptions.length_mode <= 3);
  static constexpr auto kBase = source::Options{.lanes = 6, .constants = 8, .unroll = 4};

  template<bool kShort>
  MBO_PRIVATE_FUSE_INLINE static constexpr U64 Finish(U64 left, U64 right, std::size_t length) noexcept {
    static_assert(!kShort, "the established short-input path is retained");
    // The left word already carries table entry zero from the shared kernel.
    // Extra right-side tagging is an explicit experimental control.
    if constexpr (kOptions.right_secret < source::kSecrets.size()) {
      right ^= source::kSecrets.at(kOptions.right_secret);
    }
    if constexpr (kOptions.length_mode == 0) {
      right += std::rotl(static_cast<U64>(length), 17);
    } else if constexpr (kOptions.length_mode == 1) {
      right ^= std::rotl(static_cast<U64>(length), 17);
    } else if constexpr (kOptions.length_mode == 2) {
      right += length;
    } else {
      right ^= length;
    }
    const auto product = source::Mult128(left, right);
    U64 first = product.h1 ^ left;
    U64 second = product.h2 ^ right;
    const auto round = [](U64& a, U64& b, int r1, int r2) constexpr {
      a += std::rotl(b, r1);
      b ^= std::rotl(a, r2);
    };
    round(first, second, kOptions.first_rotation, kOptions.second_rotation);
    if constexpr (kOptions.pairs >= 2) {
      round(first, second, 41, 23);
    }
    if constexpr (kOptions.pairs == 3) {
      round(first, second, 31, 43);
    }
    return first ^ second;
  }

  MBO_PRIVATE_FUSE_INLINE static constexpr U64 Small(std::string_view key, U64 seed) noexcept {
    return source::Small(key, seed);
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
      while (size > kWindow * kBase.unroll) {
        source::Window<kBase>(data, size, states, kIndices);
        if constexpr (kBase.unroll == 4) {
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

using FamboFuseLean = fuse_internal::LeanAlgorithm<fuse_internal::LeanOptions{}>;
}  // namespace mbo::hash::measurements::fambo_fuse

#undef MBO_PRIVATE_FUSE_INLINE
#endif  // MBO_HASH_MEASUREMENTS_FAMBO_FUSE_20261231_FAMBO_FUSE_LEAN_H_
