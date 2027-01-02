// SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
// SPDX-License-Identifier: Apache-2.0
#ifndef MBO_HASH_MEASUREMENTS_FAMBO_SEARCH_20261230_FAMBO_CANDIDATE_H_
#define MBO_HASH_MEASUREMENTS_FAMBO_SEARCH_20261230_FAMBO_CANDIDATE_H_
#include <array>
#include <bit>
#include <cstddef>
#include <cstdint>
#include <string_view>
#include <utility>

#include "mbo/hash/hash.h"
// Development-only candidates; these types and outputs are not a released API.
#if defined(__GNUC__) || defined(__clang__)
# define MBO_PRIVATE_FAMBO_INLINE [[gnu::always_inline]]
# define MBO_PRIVATE_FAMBO_NOINLINE [[gnu::noinline]]
#else
# define MBO_PRIVATE_FAMBO_INLINE
# define MBO_PRIVATE_FAMBO_NOINLINE
#endif

namespace mbo::hash::measurements::fambo_search {
// The compile-time lane count and checked key length bound every subscript.
// NOLINTBEGIN(*-avoid-unchecked-container-access,*-array-index)
namespace candidate_internal {
using U64 = std::uint64_t;
using hash_internal::Load64;
using hash_internal::Mul128Fold64;
using hash_internal::Mult128;
inline constexpr const auto& kSecrets = tembo::tembo_internal::kSecretCodes;

struct Options {
  std::size_t lanes = 7;
  std::size_t constants = 8;
  std::size_t unroll = 4;
  std::size_t medium_mode = 0;
  std::size_t medium_limit = 64;
  std::size_t length_mode = 2;
  std::size_t init_mode = 3;
  bool final_length = true;
  bool outline = false;
};

MBO_PRIVATE_FAMBO_INLINE constexpr U64 Prepare(U64 seed) {
  return seed ^ Mul128Fold64(seed ^ kSecrets[0], kSecrets[1]);
}

MBO_PRIVATE_FAMBO_INLINE constexpr auto LoadSmall(const char* data, std::size_t size) {
  if (size >= 8) {
    return hash_internal::SmallInput{.a = Load64(data), .b = Load64(data + size - 8)};
  }
  if (size >= 4) {
    return hash_internal::SmallInput{.a = hash_internal::Load32(data), .b = hash_internal::Load32(data + size - 4)};
  }
  if (size == 0) {
    return hash_internal::SmallInput{};
  }
  const auto byte = [](char value) constexpr { return static_cast<U64>(static_cast<unsigned char>(value)); };
  U64 packed = (byte(data[0]) << 45U) | byte(data[size == 2 ? 0 : size - 1]);
  if (size != 1) {
    packed |= byte(data[size / 2]) << 8U;
  }
  return hash_internal::SmallInput{.a = packed, .b = packed};
}

MBO_PRIVATE_FAMBO_INLINE constexpr U64 Small(std::string_view key, U64 seed) {
  const auto input = LoadSmall(key.data(), key.size());
  const auto product = Mult128(input.a ^ kSecrets[0], input.b ^ Prepare(seed));
  return Mul128Fold64(product.h1 ^ kSecrets[1], product.h2 ^ key.size());
}

template<Options kOptions, std::size_t kLane>
MBO_PRIVATE_FAMBO_INLINE constexpr U64 PrefixLeft(const char* data) {
  constexpr auto kSecretIndices = std::to_array<std::size_t>({2, 3, 1, 0});
  const U64 left = Load64(data + (kLane * 16)) ^ kSecrets[kSecretIndices[kLane % 4]];
  if constexpr ((kOptions.medium_mode > 0 && kOptions.medium_mode < 4) || kOptions.medium_mode == 6) {
    return left + (kLane * 2);
  } else {
    return left;
  }
}

template<std::size_t kLane>
MBO_PRIVATE_FAMBO_INLINE constexpr U64 PrefixSalt() {
  if constexpr (kLane < 4) {
    constexpr auto kSalts = std::to_array<U64>({0, kSecrets[0], kSecrets[3], kSecrets[2]});
    return kSalts[kLane];
  } else {
    return kSecrets[(kLane + 1) % 4] * ((2 * kLane) + 1);
  }
}

template<Options kOptions, std::size_t kLane>
MBO_PRIVATE_FAMBO_INLINE constexpr U64 PrefixRight(const char* data, U64 seed) {
  const U64 loaded = Load64(data + (kLane * 16) + 8);
  if constexpr (kOptions.medium_mode == 0) {
    return loaded ^ seed ^ PrefixSalt<kLane>();
  } else {
    const U64 right = [&] {
      if constexpr (kOptions.medium_mode == 2) {
        return std::rotl(loaded, static_cast<int>((kLane * 13) % 64));
      } else {
        return loaded;
      }
    }();
    const U64 seeded = [&] {
      if constexpr (kOptions.medium_mode == 3) {
        return right + seed;
      } else {
        return right ^ seed;
      }
    }();
    if constexpr (kOptions.medium_mode == 4) {
      return seeded * ((2 * kLane) + 1);
    } else if constexpr (kOptions.medium_mode == 5) {
      return (seeded * ((2 * kLane) + 1)) + kLane;
    } else if constexpr (kOptions.medium_mode == 7) {
      return seeded + kLane;
    } else {
      return seeded;
    }
  }
}

template<Options kOptions, std::size_t kLane>
MBO_PRIVATE_FAMBO_INLINE constexpr void Prefix(const char* data, std::size_t size, U64 seed, U64& value) {
  if (size > (kLane * 16) + 16) {
    const U64 mixed = Mul128Fold64(PrefixLeft<kOptions, kLane>(data), PrefixRight<kOptions, kLane>(data, seed));
    if constexpr (kOptions.medium_mode == 6) {
      value += mixed;
    } else {
      value ^= mixed;
    }
    if constexpr (kLane + 1 < (kOptions.medium_limit - 1) / 16) {
      Prefix<kOptions, kLane + 1>(data, size, seed, value);
    }
  }
}

template<Options kOptions>
MBO_PRIVATE_FAMBO_INLINE constexpr U64 Medium(std::string_view key, U64 seed) {
  const char* data = key.data();
  const std::size_t size = key.size();
  if constexpr (kOptions.length_mode == 0) {
    seed += size;
  }
  if constexpr (kOptions.length_mode == 1) {
    seed ^= size;
  }
  U64 first = 0;
  Prefix<kOptions, 0>(data, size, seed, first);
  if constexpr (kOptions.length_mode == 3) {
    first ^= size;
  }
  U64 left = Load64(data + size - 16) ^ kSecrets[0];
  if constexpr (kOptions.length_mode == 2) {
    left ^= size;
  }
  const auto product = Mult128(left, Load64(data + size - 8) ^ first);
  return Mul128Fold64(product.h1 ^ kSecrets[1], product.h2 ^ kSecrets[2] ^ size);
}

template<Options kOptions, std::size_t kLane>
MBO_PRIVATE_FAMBO_INLINE constexpr U64 InitialLane(U64 seed, std::size_t size) {
  if constexpr (kOptions.init_mode == 1 || kOptions.init_mode == 4) {
    return seed ^ kSecrets[8 + kLane];
  } else {
    if constexpr ((kOptions.init_mode == 0 || kOptions.init_mode == 2) && kLane == 0) {
      seed ^= size;
    }
    if constexpr (kLane >= kOptions.constants) {
      seed ^= kSecrets[kLane % kOptions.constants] * ((2 * kLane) + 1);
    }
    return seed;
  }
}

template<Options kOptions, std::size_t... kLane>
MBO_PRIVATE_FAMBO_INLINE constexpr auto Initial(U64 seed, std::size_t size, std::index_sequence<kLane...> /*indices*/) {
  return std::array<U64, sizeof...(kLane)>{InitialLane<kOptions, kLane>(seed, size)...};
}

template<Options kOptions, std::size_t... kLane>
MBO_PRIVATE_FAMBO_INLINE constexpr void Window(
    const char*& data,
    std::size_t& size,
    std::array<U64, sizeof...(kLane)>& states,
    std::index_sequence<kLane...> /*indices*/) {
  ((states[kLane] = Mul128Fold64(
        Load64(data + (kLane * 16)) ^ kSecrets[kLane % kOptions.constants],
        Load64(data + (kLane * 16) + 8) ^ states[kLane])),
   ...);
  data += kOptions.lanes * 16;
  size -= kOptions.lanes * 16;
}

template<std::size_t... kLane>
MBO_PRIVATE_FAMBO_INLINE constexpr U64 Reduce(
    const std::array<U64, sizeof...(kLane)>& states,
    std::index_sequence<kLane...> /*indices*/) {
  return (states[kLane] ^ ...);
}

template<Options kOptions, std::size_t kLane>
MBO_PRIVATE_FAMBO_INLINE constexpr void Tail(const char* data, std::size_t size, U64& seed) {
  if (size > (kLane * 16) + 16) {
    seed = Mul128Fold64(
        Load64(data + (kLane * 16)) ^ kSecrets[kLane % 2 == 0 ? 2 : 1], Load64(data + (kLane * 16) + 8) ^ seed);
    if constexpr (kLane + 1 < kOptions.lanes - 1) {
      Tail<kOptions, kLane + 1>(data, size, seed);
    }
  }
}

template<Options kOptions>
MBO_PRIVATE_FAMBO_INLINE constexpr U64 LongCore(std::string_view key, U64 seed) {
  const char* data = key.data();
  std::size_t size = key.size();
  constexpr auto kIndices = std::make_index_sequence<kOptions.lanes>{};
  constexpr auto kWindow = kOptions.lanes * 16;
  if constexpr (kOptions.init_mode == 0 || kOptions.init_mode == 4) {
    seed += size;
  }
  if (size > kWindow) {
    auto states = Initial<kOptions>(seed, size, kIndices);
    while (size > kWindow * kOptions.unroll) {
      Window<kOptions>(data, size, states, kIndices);
      if constexpr (kOptions.unroll >= 2) {
        Window<kOptions>(data, size, states, kIndices);
      }
      if constexpr (kOptions.unroll == 4) {
        Window<kOptions>(data, size, states, kIndices);
        Window<kOptions>(data, size, states, kIndices);
      }
    }
    while (size > kWindow) {
      Window<kOptions>(data, size, states, kIndices);
    }
    seed = Reduce(states, kIndices);
  }
  Tail<kOptions, 0>(data, size, seed);
  U64 left = Load64(data + size - 16) ^ kSecrets[0];
  if constexpr (kOptions.final_length) {
    left ^= key.size();
  }
  const auto product = Mult128(left, Load64(data + size - 8) ^ seed);
  return Mul128Fold64(product.h1 ^ kSecrets[1], product.h2 ^ kSecrets[2] ^ size);
}

template<Options kOptions>
MBO_PRIVATE_FAMBO_NOINLINE constexpr U64 LongSeparate(std::string_view key, U64 seed) {
  return LongCore<kOptions>(key, seed);
}

template<Options kOptions>
struct Algorithm {
  MBO_PRIVATE_FAMBO_INLINE static constexpr U64 GetHash64(std::string_view key, U64 seed = 0) noexcept {
    if (key.size() <= 16) {
      return Small(key, seed);
    }
    seed = Prepare(seed);
    if (key.size() <= kOptions.medium_limit) {
      return Medium<kOptions>(key, seed);
    }
    if constexpr (kOptions.outline) {
      return LongSeparate<kOptions>(key, seed);
    } else {
      return LongCore<kOptions>(key, seed);
    }
  }
};
}  // namespace candidate_internal

// NOLINTEND(*-avoid-unchecked-container-access,*-array-index)

// Qualified choices. Each alias selects one fixed algorithm on every machine;
// compiler inlining changes scheduling without changing hash values.
using FamboNext6 = candidate_internal::Algorithm<candidate_internal::Options{
    .lanes = 6,
    .constants = 8,
    .unroll = 4,
    .medium_mode = 0,
    .length_mode = 2,
    .init_mode = 3,
    .final_length = true}>;
using FamboNext7 = candidate_internal::Algorithm<candidate_internal::Options{
    .lanes = 7,
    .constants = 8,
    .unroll = 4,
    .medium_mode = 0,
    .length_mode = 2,
    .init_mode = 3,
    .final_length = true}>;
using FamboNext7Add = candidate_internal::Algorithm<candidate_internal::Options{
    .lanes = 7,
    .constants = 8,
    .unroll = 4,
    .medium_mode = 6,
    .length_mode = 2,
    .init_mode = 3,
    .final_length = true}>;
using FamboNext7Scale = candidate_internal::Algorithm<candidate_internal::Options{
    .lanes = 7,
    .constants = 8,
    .unroll = 4,
    .medium_mode = 4,
    .length_mode = 2,
    .init_mode = 3,
    .final_length = true}>;

}  // namespace mbo::hash::measurements::fambo_search

#undef MBO_PRIVATE_FAMBO_INLINE
#undef MBO_PRIVATE_FAMBO_NOINLINE
#endif  // MBO_HASH_MEASUREMENTS_FAMBO_SEARCH_20261230_FAMBO_CANDIDATE_H_
