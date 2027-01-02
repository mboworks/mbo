// SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
// SPDX-License-Identifier: Apache-2.0
#ifndef MBO_HASH_MEASUREMENTS_FAMBO_FUSE_20261231_FAMBO_FUSE_TUNE_H_
#define MBO_HASH_MEASUREMENTS_FAMBO_FUSE_20261231_FAMBO_FUSE_TUNE_H_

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
struct TuneOptions {
  int mode = 0;
  std::size_t left_secret = 0;
  std::size_t right_secret = 1;
  int first_rotation = 17;
  int second_rotation = 29;
  std::size_t unroll = 4;
  bool preserve_short = false;
};

template<TuneOptions kOptions>
struct TuneAlgorithm {
  static_assert(kOptions.mode >= 0 && kOptions.mode <= 8);
  static_assert(kOptions.left_secret < source::kSecrets.size());
  static_assert(kOptions.right_secret < source::kSecrets.size());
  static_assert(kOptions.unroll == 1 || kOptions.unroll == 4);
  static_assert(kOptions.first_rotation > 0 && kOptions.first_rotation < 64);
  static_assert(kOptions.second_rotation > 0 && kOptions.second_rotation < 64);
  static constexpr auto kBase = source::Options{.lanes = 6, .constants = 8, .unroll = kOptions.unroll};

  template<bool kShort>
  MBO_PRIVATE_FUSE_INLINE static constexpr U64 Finish(U64 left, U64 right, std::size_t length) noexcept {
    if constexpr (kOptions.mode == 8) {
      return ::mbo::hash::measurements::fambo_fuse::FamboFuseOriginal::Finish<kShort>(left, right, length);
    } else {
      constexpr U64 kLeft = source::kSecrets.at(kOptions.left_secret);
      constexpr U64 kRight = source::kSecrets.at(kOptions.right_secret);
      // Replace the original left secret; XORing two odd table entries would
      // otherwise make its zero-input constant even.
      left ^= source::kSecrets.at(0) ^ kLeft;
      right ^= kRight ^ length;
      if constexpr (kOptions.mode == 0) {
        left ^= std::rotl(right, kOptions.first_rotation);
        right += std::rotl(left, kOptions.second_rotation);
        return source::Mul128Fold64(left, right);
      } else if constexpr (kOptions.mode == 1) {
        left += std::rotl(right, kOptions.first_rotation);
        right += std::rotl(left, kOptions.second_rotation);
        return source::Mul128Fold64(left, right);
      } else if constexpr (kOptions.mode == 2) {
        left ^= std::rotl(right + kLeft, kOptions.first_rotation);
        right ^= std::rotl(left + kRight, kOptions.second_rotation);
        return source::Mul128Fold64(left, right);
      } else if constexpr (kOptions.mode == 3) {
        left += std::rotl(right, kOptions.first_rotation);
        const auto product = source::Mult128(left, right);
        return product.h1 ^ std::rotl(product.h2, kOptions.second_rotation);
      } else if constexpr (kOptions.mode == 4) {
        const auto product = source::Mult128(left, right);
        return (product.h1 + std::rotl(product.h2, kOptions.first_rotation))
               ^ std::rotl(product.h1, kOptions.second_rotation);
      } else if constexpr (kOptions.mode == 5) {
        const auto product = source::Mult128(left, right);
        const auto first = product.h1 ^ std::rotl(product.h2, kOptions.first_rotation);
        const auto second = product.h2 + std::rotl(first, kOptions.second_rotation);
        return first ^ second;
      } else if constexpr (kOptions.mode == 6) {
        const auto product = source::Mult128(left, right);
        const auto first = product.h1 + std::rotl(product.h2, kOptions.first_rotation);
        return first ^ (first >> kOptions.second_rotation);
      } else {
        return source::Mul128Fold64(
            left ^ std::rotl(right, kOptions.first_rotation), left + std::rotl(right, kOptions.second_rotation));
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

using FamboFuseTuneOriginal = fuse_internal::TuneAlgorithm<fuse_internal::TuneOptions{.mode = 8}>;
}  // namespace mbo::hash::measurements::fambo_fuse

#undef MBO_PRIVATE_FUSE_INLINE
#endif  // MBO_HASH_MEASUREMENTS_FAMBO_FUSE_20261231_FAMBO_FUSE_TUNE_H_
