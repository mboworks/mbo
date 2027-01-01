// SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
// SPDX-License-Identifier: Apache-2.0
#include "mbo/hash/measurements/fambo_finalists_20261230/fambo_finalist.h"

#include <array>
#include <cstddef>
#include <cstdint>
#include <string_view>

#include "gmock/gmock.h"
#include "gtest/gtest.h"
#include "mbo/hash/measurements/fambo_finalists_20261230/fambo_split.h"

namespace mbo::hash::measurements::fambo_finalists {
namespace {
using ::testing::Eq;
using ::testing::Message;
namespace search = ::mbo::hash::measurements::fambo_search;

struct FamboFinalistTest : ::testing::Test {
  using HashFn = std::uint64_t (*)(std::string_view, std::uint64_t) noexcept;
  static constexpr auto kLengths = std::to_array<std::size_t>({
      0, 1, 2, 3, 4, 8, 16, 17, 32, 33, 48, 49, 64, 65, 97, 113, 129, 193, 769, 4'096,
  });
  static constexpr auto kSeeds = std::to_array<std::uint64_t>({0, 5'381, ~std::uint64_t{0}, 0xc991a});
  static constexpr auto kPattern = [] {
    std::array<char, 4'112> data{};
    for (std::size_t index = 0; index < data.size(); ++index) {
      data.at(index) = static_cast<char>(((index * 71) + 29) % 256);
    }
    return data;
  }();

  template<HashFn kHash>
  static constexpr auto ConstantResults() {
    std::array<std::uint64_t, kLengths.size()> result{};
    for (std::size_t index = 0; index < kLengths.size(); ++index) {
      const std::string_view key(kPattern.data() + (index % 16), kLengths.at(index));
      result.at(index) = kHash(key, kSeeds.at(index % kSeeds.size()));
    }
    return result;
  }

  template<typename Reference, typename... Variants>
  static void CheckLayouts() {
    static constexpr auto kConstantResults = std::to_array({ConstantResults<Variants::GetHash64>()...});
    static constexpr auto kHashes = std::to_array<HashFn>({Variants::GetHash64...});
    static constexpr auto kReference = ConstantResults<Reference::GetHash64>();
    const auto pattern = kPattern;
    for (std::size_t index = 0; index < kLengths.size(); ++index) {
      SCOPED_TRACE(Message() << "length=" << kLengths.at(index) << " offset=" << (index % 16));
      const std::string_view key(pattern.data() + (index % 16), kLengths.at(index));
      const auto seed = kSeeds.at(index % kSeeds.size());
      for (std::size_t algorithm = 0; algorithm < kHashes.size(); ++algorithm) {
        EXPECT_THAT(kConstantResults.at(algorithm).at(index), Eq(kReference.at(index)));
        EXPECT_THAT(kHashes.at(algorithm)(key, seed), Eq(kReference.at(index)));
      }
      EXPECT_THAT(Reference::GetHash64(key, seed), Eq(kReference.at(index)));
    }
  }
};

TEST_F(FamboFinalistTest, SixLaneLayoutsPreserveValues) {
  CheckLayouts<search::FamboNext6, Fambo6Unroll1, Fambo6Unroll2, Fambo6Separate, Fambo6Dispatch, Fambo6Split>();
}

TEST_F(FamboFinalistTest, SevenLaneLayoutsPreserveValues) {
  CheckLayouts<search::FamboNext7, Fambo7Unroll1, Fambo7Unroll2, Fambo7Separate, Fambo7Dispatch, Fambo7Split>();
}

TEST_F(FamboFinalistTest, ProductionFacadePreservesValues) {
  static constexpr auto kExpected = ConstantResults<fambo::GetHash64>();
  static constexpr auto kActual = ConstantResults<fambo::Algorithm::GetHash64>();
  EXPECT_THAT(kActual, Eq(kExpected));
  const auto pattern = kPattern;
  for (std::size_t index = 0; index < kLengths.size(); ++index) {
    const std::string_view key(pattern.data() + (index % 16), kLengths.at(index));
    EXPECT_THAT(fambo::Algorithm::GetHash64(key, kSeeds.at(index % kSeeds.size())), Eq(kExpected.at(index)));
    EXPECT_THAT(fambo::Algorithm::GetHash64(key), Eq(fambo::GetHash64(key, 0)));
  }
}

TEST_F(FamboFinalistTest, BulkCandidatesAgreeAtCompileTimeAndRuntime) {
  // Fixed vectors pin the source used by the retained 188/188 full runs.
  static constexpr auto kExpected = std::to_array<std::array<std::uint64_t, 2>>({
      {0x45444a1ad624e4d8ULL, 0x45444a1ad624e4d8ULL}, {0xa08693cb1f2c7074ULL, 0xa08693cb1f2c7074ULL},
      {0x6211477386274516ULL, 0x6211477386274516ULL}, {0xa4c99f8842f6df77ULL, 0xa4c99f8842f6df77ULL},
      {0x5e4d7bd088edb10fULL, 0x5e4d7bd088edb10fULL}, {0x7a1d6c6bac12c099ULL, 0x7a1d6c6bac12c099ULL},
      {0x32fd7666de950cf6ULL, 0x32fd7666de950cf6ULL}, {0xa35bb9f90a724efeULL, 0xa35bb9f90a724efeULL},
      {0xc569f375b28ae0ffULL, 0xc569f375b28ae0ffULL}, {0x38c6f837847d2ea3ULL, 0x38c6f837847d2ea3ULL},
      {0x1ae1ac573e1e0d63ULL, 0x1ae1ac573e1e0d63ULL}, {0xf351a94caf089be0ULL, 0xf351a94caf089be0ULL},
      {0xd1ddb782c441e3bdULL, 0xd1ddb782c441e3bdULL}, {0xa4f387959626cf5dULL, 0xa4f387959626cf5dULL},
      {0x28be64bb21d597bdULL, 0x28be64bb21d597bdULL}, {0x0f8a29d34575ff29ULL, 0x0f8a29d34575ff29ULL},
      {0x3b9275d85481ccc9ULL, 0x11f756627c3ce259ULL}, {0xe61171a5f31fe00cULL, 0x48b99798f04d3e0aULL},
      {0xfc987a35be98f943ULL, 0xc0cadf5bc6814695ULL}, {0x053e11e3b749bb2aULL, 0x388fe1b01237f8fbULL},
  });
  static constexpr auto kConstant = std::to_array({
      ConstantResults<Fambo8Bulk::GetHash64>(),
      ConstantResults<Fambo12Bulk::GetHash64>(),
  });
  static constexpr auto kHashes = std::to_array<HashFn>({Fambo8Bulk::GetHash64, Fambo12Bulk::GetHash64});
  const auto pattern = kPattern;
  for (std::size_t index = 0; index < kLengths.size(); ++index) {
    SCOPED_TRACE(Message() << "length=" << kLengths.at(index) << " offset=" << (index % 16));
    const std::string_view key(pattern.data() + (index % 16), kLengths.at(index));
    for (std::size_t algorithm = 0; algorithm < kHashes.size(); ++algorithm) {
      EXPECT_THAT(kConstant.at(algorithm).at(index), Eq(kExpected.at(index).at(algorithm)));
      EXPECT_THAT(kHashes.at(algorithm)(key, kSeeds.at(index % kSeeds.size())), Eq(kExpected.at(index).at(algorithm)));
    }
  }
}

}  // namespace
}  // namespace mbo::hash::measurements::fambo_finalists
