// SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
// SPDX-License-Identifier: Apache-2.0
#ifndef MBO_HASH_MEASUREMENTS_FAMBO_TEMBO_LAYOUT_20261231_LAYOUT_H_
#define MBO_HASH_MEASUREMENTS_FAMBO_TEMBO_LAYOUT_20261231_LAYOUT_H_

#include <array>
#include <cstddef>
#include <cstdint>
#include <string_view>
#include <utility>

#include "mbo/hash/hash.h"
#include "mbo/hash/measurements/fambo_finalists_20261230/fambo_finalist.h"
#include "mbo/hash/measurements/fambo_search_20261230/fambo_candidate.h"

#if defined(__GNUC__) || defined(__clang__)
# define MBO_PRIVATE_LAYOUT_INLINE [[gnu::always_inline]]
#else
# define MBO_PRIVATE_LAYOUT_INLINE
#endif

namespace mbo::hash::measurements::fambo_tembo_layout {
namespace layout_internal {
namespace fambo_source = ::mbo::hash::measurements::fambo_search::candidate_internal;
namespace finalists = ::mbo::hash::measurements::fambo_finalists::finalist_internal;
namespace tembo_source = ::mbo::hash::tembo::tembo_internal;
using U64 = std::uint64_t;
using hash_internal::Load64;
using hash_internal::Mul128Fold64;
using hash_internal::Mult128;

template<std::size_t kLanes, std::size_t kUnroll>
struct FamboDispatch {
  MBO_PRIVATE_LAYOUT_INLINE static constexpr U64 GetHash64(std::string_view key, U64 seed = 0) noexcept {
    if (key.size() <= 16) {
      return fambo_source::Small(key, seed);
    }
    seed = fambo_source::Prepare(seed);
    if (key.size() <= 32) {
      return finalists::Medium(key, seed, std::make_index_sequence<1>{});
    }
    if (key.size() <= 48) {
      return finalists::Medium(key, seed, std::make_index_sequence<2>{});
    }
    if (key.size() <= 64) {
      return finalists::Medium(key, seed, std::make_index_sequence<3>{});
    }
    return fambo_source::LongCore<finalists::Options(kLanes, kUnroll, false)>(key, seed);
  }
};

struct TemboOptions {
  std::size_t lanes = 5;
  std::size_t constants = 4;
  std::size_t unroll = 1;
  bool secret_init = false;
  bool dispatch_medium = false;
  bool lean_loader = false;
  tembo::SeedLengthMixing length_mixing = tembo::SeedLengthMixing::kDisabled;
  tembo::LaneReduction reduction = tembo::LaneReduction::kMultiply;
};

consteval TemboOptions Tembo5Options(std::size_t unroll, bool dispatch = false, bool lean = false) {
  return {.unroll = unroll, .dispatch_medium = dispatch, .lean_loader = lean};
}

template<TemboOptions kOptions>
struct TemboLayout {
  static_assert(kOptions.lanes >= 2 && kOptions.lanes <= 16);
  static_assert(kOptions.constants >= 3 && kOptions.constants <= tembo_source::kSecretCodes.size());
  static_assert(kOptions.unroll == 1 || kOptions.unroll == 2 || kOptions.unroll == 4);
  static constexpr std::size_t kWindow = kOptions.lanes * 16;
  static constexpr auto kIndices = std::make_index_sequence<kOptions.lanes>{};

  template<std::size_t kLane>
  MBO_PRIVATE_LAYOUT_INLINE static constexpr U64 InitialLane(U64 seed, std::size_t size) noexcept {
    const U64 state = seed ^ (kLane == 0 ? size : 0);
    if constexpr (kOptions.secret_init) {
      return state ^ tembo_source::kSecretCodes.at(((2 * kOptions.lanes) + kLane) % kOptions.constants);
    } else if constexpr (kLane >= kOptions.constants) {
      return state ^ (tembo_source::kSecretCodes.at(kLane % kOptions.constants) * ((2 * kLane) + 1));
    } else {
      return state;
    }
  }

  template<std::size_t... kLane>
  MBO_PRIVATE_LAYOUT_INLINE static constexpr auto Initial(
      U64 seed,
      std::size_t size,
      std::index_sequence<kLane...> /*indices*/) noexcept {
    return std::array<U64, sizeof...(kLane)>{InitialLane<kLane>(seed, size)...};
  }

  template<std::size_t... kLane>
  MBO_PRIVATE_LAYOUT_INLINE static constexpr void Window(
      const char*& data,
      std::size_t& size,
      std::array<U64, sizeof...(kLane)>& states,
      std::index_sequence<kLane...> /*indices*/) noexcept {
    ((states.at(kLane) = Mul128Fold64(
          Load64(data + (kLane * 16)) ^ tembo_source::kSecretCodes.at(kLane % kOptions.constants),
          Load64(data + (kLane * 16) + 8) ^ states.at(kLane))),
     ...);
    data += kWindow;
    size -= kWindow;
  }

  template<std::size_t... kLane>
  MBO_PRIVATE_LAYOUT_INLINE static constexpr U64 Reduce(
      const std::array<U64, sizeof...(kLane)>& states,
      std::index_sequence<kLane...> /*indices*/) noexcept {
    if constexpr (kOptions.reduction == tembo::LaneReduction::kXor) {
      return (states.at(kLane) ^ ...);
    } else if constexpr (kOptions.lanes == 2) {
      return tembo_source::MUM2(states.at(kLane)...);
    } else if constexpr (kOptions.lanes == 3) {
      return tembo_source::MUM3(states.at(kLane)...);
    } else if constexpr (kOptions.lanes == 4) {
      return tembo_source::MUM4(states.at(kLane)...);
    } else if constexpr (kOptions.lanes == 5) {
      return tembo_source::MUM5(states.at(kLane)...);
    } else if constexpr (kOptions.lanes == 6) {
      return tembo_source::MUM6(states.at(kLane)...);
    } else if constexpr (kOptions.lanes == 7) {
      return tembo_source::MUM7(states.at(kLane)...);
    } else if constexpr (kOptions.lanes == 8) {
      return tembo_source::MUM9(states.at(kLane)..., tembo_source::kSecretCodes.at(3));
    } else if constexpr (kOptions.lanes == 9) {
      return tembo_source::MUM9(states.at(kLane)...);
    } else if constexpr (kOptions.lanes == 10) {
      return tembo_source::MUM10(states.at(kLane)...);
    } else if constexpr (kOptions.lanes == 11) {
      return tembo_source::MUM11(states.at(kLane)...);
    } else if constexpr (kOptions.lanes == 12) {
      return tembo_source::MUM13(states.at(kLane)..., tembo_source::kSecretCodes.at(2));
    } else if constexpr (kOptions.lanes == 13) {
      return tembo_source::MUM13(states.at(kLane)...);
    } else if constexpr (kOptions.lanes == 14) {
      return tembo_source::MUM14(states.at(kLane)...);
    } else if constexpr (kOptions.lanes == 15) {
      return tembo_source::MUM15(states.at(kLane)...);
    } else {
      return tembo_source::MUM17(states.at(kLane)..., tembo_source::kSecretCodes.at(1));
    }
  }

  template<std::size_t kLane>
  MBO_PRIVATE_LAYOUT_INLINE static constexpr U64 TailStep(const char* data, U64 seed) noexcept {
    constexpr std::size_t kOffset = kLane == 0 ? 2 : kLane == 2 ? 0 : kLane;
    return Mul128Fold64(
        Load64(data + (kLane * 16)) ^ tembo_source::kSecretCodes.at((kOptions.lanes + kOffset) % kOptions.constants),
        Load64(data + (kLane * 16) + 8) ^ seed);
  }

  template<std::size_t kLane = 0>
  MBO_PRIVATE_LAYOUT_INLINE static constexpr void Tail(const char* data, std::size_t size, U64& seed) noexcept {
    if (size > (kLane + 1) * 16) {
      seed = TailStep<kLane>(data, seed);
      if constexpr (kLane + 2 < kOptions.lanes) {
        Tail<kLane + 1>(data, size, seed);
      }
    }
  }

  MBO_PRIVATE_LAYOUT_INLINE static constexpr U64 Finish(const char* data, std::size_t size, U64 seed) noexcept {
    // A complete bulk window leaves size zero. Keep subtraction on the pointer,
    // rather than subtracting from the unsigned remaining length first.
    const auto product =
        Mult128(Load64(data + size - 16) ^ tembo_source::kSecretCodes.at(0), Load64(data + size - 8) ^ seed);
    return Mul128Fold64(
        product.h1 ^ tembo_source::kSecretCodes.at(1), product.h2 ^ tembo_source::kSecretCodes.at(2) ^ size);
  }

  template<std::size_t... kLane>
  MBO_PRIVATE_LAYOUT_INLINE static constexpr U64 FixedMedium(
      const char* data,
      std::size_t size,
      U64 seed,
      std::index_sequence<kLane...> /*indices*/) noexcept {
    ((seed = TailStep<kLane>(data, seed)), ...);
    return Finish(data, size, seed);
  }

  template<std::size_t kCount = 1>
  MBO_PRIVATE_LAYOUT_INLINE static constexpr U64 DispatchMedium(const char* data, std::size_t size, U64 seed) noexcept {
    if constexpr (kCount + 1 == kOptions.lanes) {
      return FixedMedium(data, size, seed, std::make_index_sequence<kCount>{});
    } else {
      if (size <= (kCount + 1) * 16) {
        return FixedMedium(data, size, seed, std::make_index_sequence<kCount>{});
      }
      return DispatchMedium<kCount + 1>(data, size, seed);
    }
  }

  MBO_PRIVATE_LAYOUT_INLINE static constexpr U64 Long(std::string_view key, U64 seed) noexcept {
    const char* data = key.data();
    std::size_t size = key.size();
    if (size >= kWindow) {
      auto states = Initial(seed, size, kIndices);
      if constexpr (kOptions.unroll == 1) {
        // NOLINTNEXTLINE(cppcoreguidelines-avoid-do-while): retain the established loop shape as a control.
        do {
          Window(data, size, states, kIndices);
        } while (size >= kWindow);
      } else {
        while (size >= kWindow * kOptions.unroll) {
          Window(data, size, states, kIndices);
          Window(data, size, states, kIndices);
          if constexpr (kOptions.unroll == 4) {
            Window(data, size, states, kIndices);
            Window(data, size, states, kIndices);
          }
        }
        while (size >= kWindow) {
          Window(data, size, states, kIndices);
        }
      }
      seed = Reduce(states, kIndices);
    }
    Tail(data, size, seed);
    return Finish(data, size, seed);
  }

  MBO_PRIVATE_LAYOUT_INLINE static constexpr U64 GetHash64(std::string_view key, U64 seed = 0) noexcept {
    const char* const data = key.data();
    const std::size_t size = key.size();
    seed = fambo_source::Prepare(seed);
    if (size <= 16) {
      const auto input = [&] {
        if constexpr (kOptions.lean_loader) {
          return fambo_source::LoadSmall(data, size);
        } else {
          return hash_internal::LoadSmall(data, size);
        }
      }();
      const auto product = Mult128(input.a ^ tembo_source::kSecretCodes.at(2), input.b ^ seed);
      return Mul128Fold64(product.h1 ^ tembo_source::kSecretCodes.at(3 % kOptions.constants), product.h2 ^ size);
    }
    if constexpr (kOptions.length_mixing == tembo::SeedLengthMixing::kEnabled) {
      seed += size;
    }
    if constexpr (kOptions.dispatch_medium) {
      if (size < kWindow) {
        return DispatchMedium(data, size, seed);
      }
    }
    return Long(key, seed);
  }
};
}  // namespace layout_internal

using Fambo6DispatchUnroll1 = layout_internal::FamboDispatch<6, 1>;
using Fambo6DispatchUnroll4 = layout_internal::FamboDispatch<6, 4>;
using Fambo7DispatchUnroll4 = layout_internal::FamboDispatch<7, 4>;
using Tembo5FlatUnroll1 = layout_internal::TemboLayout<layout_internal::Tembo5Options(1)>;
using Tembo5FlatUnroll2 = layout_internal::TemboLayout<layout_internal::Tembo5Options(2)>;
using Tembo5FlatUnroll4 = layout_internal::TemboLayout<layout_internal::Tembo5Options(4)>;
using Tembo5DispatchUnroll1 = layout_internal::TemboLayout<layout_internal::Tembo5Options(1, true)>;
using Tembo5DispatchUnroll4 = layout_internal::TemboLayout<layout_internal::Tembo5Options(4, true)>;
using Tembo5LeanUnroll4 = layout_internal::TemboLayout<layout_internal::Tembo5Options(4, false, true)>;
using FamboNext5Unroll1 = layout_internal::fambo_source::Algorithm<
    layout_internal::fambo_source::Options{.lanes = 5, .constants = 8, .unroll = 1}>;
using FamboNext5Unroll4 = layout_internal::fambo_source::Algorithm<
    layout_internal::fambo_source::Options{.lanes = 5, .constants = 8, .unroll = 4}>;

}  // namespace mbo::hash::measurements::fambo_tembo_layout

#undef MBO_PRIVATE_LAYOUT_INLINE

#endif  // MBO_HASH_MEASUREMENTS_FAMBO_TEMBO_LAYOUT_20261231_LAYOUT_H_
