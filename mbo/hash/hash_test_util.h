// SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
// SPDX-License-Identifier: Apache-2.0
//
// Licensed under the Apache License, Version 2.0 (the "License");
// you may not use this file except in compliance with the License.
// You may obtain a copy of the License at
//
//      http://www.apache.org/licenses/LICENSE-2.0
//
// Unless required by applicable law or agreed to in writing, software
// distributed under the License is distributed on an "AS IS" BASIS,
// WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
// See the License for the specific language governing permissions and
// limitations under the License.

#ifndef MBO_HASH_HASH_TEST_UTIL_H_
#define MBO_HASH_HASH_TEST_UTIL_H_

// Test/benchmark support -- NOT part of the public API.
//
// Each descriptor extends a public algorithm struct (see `IsHashAlgorithm` in
// hash.h) with test metadata:
//   static constexpr std::string_view Name();
//   static constexpr bool kStrongAvalanche;  // whether it targets ~50% avalanche
//   static constexpr bool kSeeded;           // whether the seed parameter is used
// The public concepts (`HasGetHash64` / `HasGetHash128`) detect whether an
// algorithm is 64- or 128-bit based. Shared by hash_test.cc and hash_benchmark.cc.

#include <algorithm>
#include <array>
#include <cstddef>
#include <random>
#include <string>
#include <string_view>
#include <tuple>

#include "mbo/hash/hash_extra.h"

namespace mbo::hash::algo {

// The current default hash (`mbo::hash::mh`, exposed via `mbo::hash::GetHash*`).
struct MumboHash : ::mbo::hash::mumbo::Algorithm {
  static constexpr bool kStrongAvalanche = true;
  static constexpr bool kSeeded = true;

  static constexpr std::string_view Name() { return "mumbo"; }
};

struct FamboHash : ::mbo::hash::fambo::Algorithm {
  static constexpr bool kStrongAvalanche = true;
  static constexpr bool kSeeded = true;

  static constexpr std::string_view Name() { return "fambo"; }
};

// The compact single-lane MUM "dumbo" implementation (64-bit).
struct DumboHash : ::mbo::hash::dumbo::Algorithm {
  static constexpr bool kStrongAvalanche = true;
  static constexpr bool kSeeded = true;

  static constexpr std::string_view Name() { return "dumbo"; }
};

// FNV-1a 64 (canonical values; byte-at-a-time, weak final diffusion).
struct Fnv1aHash : ::mbo::hash::fnv1a::Algorithm {
  static constexpr bool kStrongAvalanche = false;
  static constexpr bool kSeeded = true;

  static constexpr std::string_view Name() { return "fnv1a"; }
};

// XXH64 (canonical xxHash 64-bit values).
struct Xxh64Hash : ::mbo::hash::xxh64::Algorithm {
  static constexpr bool kStrongAvalanche = true;
  static constexpr bool kSeeded = true;

  static constexpr std::string_view Name() { return "xxh64"; }
};

// XXH3 64-bit (canonical values; modern xxHash generation, scalar).
struct Xxh3Hash : ::mbo::hash::xxh3::Algorithm {
  static constexpr bool kStrongAvalanche = true;
  static constexpr bool kSeeded = true;

  static constexpr std::string_view Name() { return "xxh3"; }
};

// rapidhash V3 (canonical values; wyhash family).
struct RapidHash : ::mbo::hash::rapidhash::Algorithm {
  static constexpr bool kStrongAvalanche = true;
  static constexpr bool kSeeded = true;

  static constexpr std::string_view Name() { return "rapidhash"; }
};

// SipHash-2-4 (canonical values; keyed PRF, key derived from the seed).
struct SipHash24Hash : ::mbo::hash::siphash::Algorithm {
  static constexpr bool kStrongAvalanche = true;
  static constexpr bool kSeeded = true;

  static constexpr std::string_view Name() { return "siphash24"; }
};

// MurmurHash3 x64 128 (canonical values; 128-bit based, GetHash64 == h1).
struct Murmur3Hash : ::mbo::hash::murmur3::Algorithm {
  static constexpr bool kStrongAvalanche = true;
  static constexpr bool kSeeded = true;

  static constexpr std::string_view Name() { return "murmur3"; }
};

template<
    uint64_t kNumLanes,
    uint64_t kNumConsts,
    bool kSecretLoopInit = false,
    tembo::SeedLengthMixing kLengthMixing =
        tembo::tembo_internal::DefaultSeedLengthMixing(kNumLanes, kNumConsts, kSecretLoopInit),
    tembo::LaneReduction kReduction = tembo::LaneReduction::kMultiply>
struct TemboHash : ::mbo::hash::tembo::Algorithm<kNumLanes, kNumConsts, kSecretLoopInit, kLengthMixing, kReduction> {
  static constexpr bool kStrongAvalanche = true;
  static constexpr bool kSeeded = true;

 private:
  static constexpr std::string ToStr(std::size_t num) {
    std::string str;
    do {                                                // NOLINT(*-avoid-do-while)
      str.push_back('0' + static_cast<int>(num % 10));  // NOLINT(*-magic-numbers,*-narrowing-conversions)
      num /= 10;                                        // NOLINT(*-magic-numbers)
    } while (num > 0);
    std::ranges::reverse(str);
    return str;
  }

  static constexpr std::string GetName() {
    std::string name = "tembo_";
    name += ToStr(kNumLanes) + "_" + ToStr(kNumConsts);
    if (kSecretLoopInit) {
      name += "_I";
    }
    if constexpr (
        kLengthMixing != tembo::tembo_internal::DefaultSeedLengthMixing(kNumLanes, kNumConsts, kSecretLoopInit)) {
      name += kLengthMixing == tembo::SeedLengthMixing::kEnabled ? "_L" : "_NL";
    }
    if constexpr (kReduction == tembo::LaneReduction::kXor) {
      name += "_X";
    }
    return name;
  }

  // Fixed storage also supports option names longer than a standard library's
  // small-string buffer during constant evaluation.
  static constexpr auto kNameStorage = [] {
    std::array<char, 32> storage{};
    const std::string name = GetName();
    std::ranges::copy(name, storage.begin());
    return storage;
  }();

 public:
  static constexpr std::string_view kName{kNameStorage.data()};

  static constexpr std::string_view Name() { return kName; }
};

template<uint64_t kNumLanes, uint64_t kNumConsts>
using TemboXorHash = TemboHash<
    kNumLanes,
    kNumConsts,
    false,
    tembo::Algorithm<kNumLanes, kNumConsts>::kSeedLengthMixing,
    tembo::LaneReduction::kXor>;

using TemboXorAlgorithms = std::tuple<
    TemboXorHash<3, 4>,
    TemboXorHash<4, 4>,
    TemboXorHash<5, 4>,
    TemboXorHash<6, 4>,
    TemboXorHash<7, 4>,
    TemboXorHash<8, 4>,
    TemboXorHash<8, 8>,
    TemboXorHash<12, 4>,
    TemboXorHash<12, 8>,
    TemboXorHash<16, 4>,
    TemboXorHash<16, 8>>;

// All registered algorithm descriptors. The typed tests and the benchmark both
// derive their coverage from this single list, so adding a descriptor here is
// sufficient to test AND benchmark a new algorithm.
using AllAlgorithms = std::tuple<
    DumboHash,
    FamboHash,
    MumboHash,
    Fnv1aHash,
    Xxh64Hash,
    Xxh3Hash,
    RapidHash,
    SipHash24Hash,
    Murmur3Hash,
    // NOLINTBEGIN(*-magic-numbers)
    TemboHash<3, 4>,
    TemboHash<4, 4>,
    TemboHash<5, 4>,
    TemboHash<6, 4>,
    TemboHash<7, 4>,
    TemboHash<8, 4>,
    TemboHash<12, 4>,
    TemboHash<16, 4>,
    TemboHash<8, 8>,
    TemboHash<12, 8>,
    TemboHash<16, 8>
    // NOLINTEND(*-magic-numbers)
    >;

// The bit width the algorithm is based on: 128 if it exposes a 128-bit variant.
template<typename Algo>
inline constexpr int kHashBits = HasGetHash128<Algo> ? 128 : 64;

// Pseudo-random byte string of `length` bytes (shared by tests and benchmarks).
inline std::string RandomString(std::mt19937_64& rng, std::size_t length) {
  static constexpr int kMaxByte = 255;
  std::string result(length, '\0');
  std::uniform_int_distribution<int> dist(0, kMaxByte);
  for (std::size_t i = 0; i < length; ++i) {
    result.at(i) = static_cast<char>(dist(rng));
  }
  return result;
}

template<std::size_t algo>
requires(algo < std::tuple_size_v<AllAlgorithms>)
inline constexpr void FillAlgoName(std::array<std::string_view, std::tuple_size_v<AllAlgorithms>>& names) {
  std::get<algo>(names) = std::tuple_element_t<algo, AllAlgorithms>::Name();
  if constexpr (algo > 0) {
    FillAlgoName<algo - 1>(names);
  }
}

inline constexpr std::array<std::string_view, std::tuple_size_v<AllAlgorithms>> GetAlgoNames() {
  std::array<std::string_view, std::tuple_size_v<AllAlgorithms>> result;
  FillAlgoName<std::tuple_size_v<AllAlgorithms> - 1>(result);
  return result;
}

}  // namespace mbo::hash::algo

#endif  // MBO_HASH_HASH_TEST_UTIL_H_
