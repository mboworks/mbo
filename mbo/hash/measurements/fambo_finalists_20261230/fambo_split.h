// SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
// SPDX-License-Identifier: Apache-2.0
#ifndef MBO_HASH_MEASUREMENTS_FAMBO_FINALISTS_20261230_FAMBO_SPLIT_H_
#define MBO_HASH_MEASUREMENTS_FAMBO_FINALISTS_20261230_FAMBO_SPLIT_H_

#include <cstddef>
#include <cstdint>
#include <string_view>

#include "mbo/hash/measurements/fambo_finalists_20261230/fambo_finalist.h"

namespace mbo::hash::measurements::fambo_finalists {
namespace finalist_internal {
template<std::size_t kLanes>
struct Split {
#if defined(__GNUC__) || defined(__clang__)
  [[gnu::always_inline]]
#endif
  static constexpr std::uint64_t GetHash64(std::string_view key, std::uint64_t seed = 0) noexcept {
    if (key.size() <= 16) {
      return source::Small(key, seed);
    }
    seed = source::Prepare(seed);
    constexpr auto kOptions = Options(kLanes, 4, false);
    if (key.size() <= 64) {
      return source::Medium<kOptions>(key, seed);
    }
    if (key.size() <= 512) {
      return source::LongCore<kOptions>(key, seed);
    }
    return source::LongSeparate<kOptions>(key, seed);
  }
};
}  // namespace finalist_internal

using Fambo6Split = finalist_internal::Split<6>;
using Fambo7Split = finalist_internal::Split<7>;
using Fambo8Bulk = finalist_internal::Layout<8, 4, false>;
using Fambo12Bulk = finalist_internal::Layout<12, 4, false>;
}  // namespace mbo::hash::measurements::fambo_finalists

#endif  // MBO_HASH_MEASUREMENTS_FAMBO_FINALISTS_20261230_FAMBO_SPLIT_H_
