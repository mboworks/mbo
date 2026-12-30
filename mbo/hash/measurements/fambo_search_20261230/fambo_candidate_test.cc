// SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
// SPDX-License-Identifier: Apache-2.0
#include "mbo/hash/measurements/fambo_search_20261230/fambo_candidate.h"

#include <array>
#include <cstddef>
#include <cstdint>
#include <string_view>

#include "gmock/gmock.h"
#include "gtest/gtest.h"

namespace mbo::hash::measurements::fambo_search {
namespace {
using ::testing::Eq;
using ::testing::Message;

struct FamboCandidateTest : ::testing::Test {
  using HashFn = std::uint64_t (*)(std::string_view, std::uint64_t) noexcept;
  static_assert(IsHashAlgorithm<FamboNext6>);
  static_assert(IsHashAlgorithm<FamboNext7>);
  static_assert(IsHashAlgorithm<FamboNext7Add>);
  static_assert(IsHashAlgorithm<FamboNext7Scale>);
  static constexpr auto kHashes = std::to_array<HashFn>({
      FamboNext6::GetHash64,
      FamboNext7::GetHash64,
      FamboNext7Add::GetHash64,
      FamboNext7Scale::GetHash64,
  });

  struct Case {
    std::size_t length;
    std::uint64_t seed;
    std::size_t offset;
    std::array<std::uint64_t, 4> expected;
  };

  // Twenty representative inputs cover tiny packing, medium dispatch, bulk and
  // unroll boundaries, nonempty back-reads, seed values, and unaligned loads.
  // Expected values come from the source qualified in the retained full runs.
  static constexpr auto kCases = std::to_array<Case>({
      {.length = 0,
       .seed = 0x0000000000000000ULL,
       .offset = 0,
       .expected =
           {
               0x45444a1ad624e4d8ULL,
               0x45444a1ad624e4d8ULL,
               0x45444a1ad624e4d8ULL,
               0x45444a1ad624e4d8ULL,
           }},
      {.length = 1,
       .seed = 0x0000000000001505ULL,
       .offset = 1,
       .expected =
           {
               0xa08693cb1f2c7074ULL,
               0xa08693cb1f2c7074ULL,
               0xa08693cb1f2c7074ULL,
               0xa08693cb1f2c7074ULL,
           }},
      {.length = 2,
       .seed = 0xffffffffffffffffULL,
       .offset = 2,
       .expected =
           {
               0x6211477386274516ULL,
               0x6211477386274516ULL,
               0x6211477386274516ULL,
               0x6211477386274516ULL,
           }},
      {.length = 3,
       .seed = 0x00000000000c991aULL,
       .offset = 3,
       .expected =
           {
               0xa4c99f8842f6df77ULL,
               0xa4c99f8842f6df77ULL,
               0xa4c99f8842f6df77ULL,
               0xa4c99f8842f6df77ULL,
           }},
      {.length = 4,
       .seed = 0x0000000000000000ULL,
       .offset = 4,
       .expected =
           {
               0x5e4d7bd088edb10fULL,
               0x5e4d7bd088edb10fULL,
               0x5e4d7bd088edb10fULL,
               0x5e4d7bd088edb10fULL,
           }},
      {.length = 8,
       .seed = 0x0000000000001505ULL,
       .offset = 5,
       .expected =
           {
               0x7a1d6c6bac12c099ULL,
               0x7a1d6c6bac12c099ULL,
               0x7a1d6c6bac12c099ULL,
               0x7a1d6c6bac12c099ULL,
           }},
      {.length = 16,
       .seed = 0xffffffffffffffffULL,
       .offset = 6,
       .expected =
           {
               0x32fd7666de950cf6ULL,
               0x32fd7666de950cf6ULL,
               0x32fd7666de950cf6ULL,
               0x32fd7666de950cf6ULL,
           }},
      {.length = 17,
       .seed = 0x00000000000c991aULL,
       .offset = 7,
       .expected =
           {
               0xa35bb9f90a724efeULL,
               0xa35bb9f90a724efeULL,
               0xa35bb9f90a724efeULL,
               0xa35bb9f90a724efeULL,
           }},
      {.length = 33,
       .seed = 0x0000000000000000ULL,
       .offset = 8,
       .expected =
           {
               0x59d3b7020f3cc71dULL,
               0x59d3b7020f3cc71dULL,
               0x4571967e5396e5b4ULL,
               0x71ce83b84597b9a6ULL,
           }},
      {.length = 49,
       .seed = 0x0000000000001505ULL,
       .offset = 9,
       .expected =
           {
               0xe748a971b5c278deULL,
               0xe748a971b5c278deULL,
               0xab59cb13eb4b4deaULL,
               0x6da6fa9333535636ULL,
           }},
      {.length = 64,
       .seed = 0xffffffffffffffffULL,
       .offset = 10,
       .expected =
           {
               0x82ad85f355c98d48ULL,
               0x82ad85f355c98d48ULL,
               0x2ac87bd92996f47aULL,
               0xf5fda9f46d94bda0ULL,
           }},
      {.length = 65,
       .seed = 0x00000000000c991aULL,
       .offset = 11,
       .expected =
           {
               0x71ebc8384b499b1dULL,
               0x71ebc8384b499b1dULL,
               0x71ebc8384b499b1dULL,
               0x71ebc8384b499b1dULL,
           }},
      {.length = 96,
       .seed = 0x0000000000000000ULL,
       .offset = 12,
       .expected =
           {
               0x13195634bf16ecc6ULL,
               0x13195634bf16ecc6ULL,
               0x13195634bf16ecc6ULL,
               0x13195634bf16ecc6ULL,
           }},
      {.length = 97,
       .seed = 0x0000000000001505ULL,
       .offset = 13,
       .expected =
           {
               0xb6e8acd01269bb73ULL,
               0x9b6f08ecec7e32b8ULL,
               0x9b6f08ecec7e32b8ULL,
               0x9b6f08ecec7e32b8ULL,
           }},
      {.length = 112,
       .seed = 0xffffffffffffffffULL,
       .offset = 14,
       .expected =
           {
               0x7aeebb9e807752daULL,
               0xa8af9136e1cad335ULL,
               0xa8af9136e1cad335ULL,
               0xa8af9136e1cad335ULL,
           }},
      {.length = 113,
       .seed = 0x00000000000c991aULL,
       .offset = 15,
       .expected =
           {
               0x246b6409249ba47bULL,
               0x1d8de1128e2c2320ULL,
               0x1d8de1128e2c2320ULL,
               0x1d8de1128e2c2320ULL,
           }},
      {.length = 129,
       .seed = 0x0000000000000000ULL,
       .offset = 0,
       .expected =
           {
               0x6c031b6848f3b32dULL,
               0xd53056fab8f44b8eULL,
               0xd53056fab8f44b8eULL,
               0xd53056fab8f44b8eULL,
           }},
      {.length = 145,
       .seed = 0x0000000000001505ULL,
       .offset = 1,
       .expected =
           {
               0xbf720d6a901d780fULL,
               0x5917c906c5d9d45cULL,
               0x5917c906c5d9d45cULL,
               0x5917c906c5d9d45cULL,
           }},
      {.length = 161,
       .seed = 0xffffffffffffffffULL,
       .offset = 2,
       .expected =
           {
               0xa38faaf2706fd9d6ULL,
               0x373256253f40948cULL,
               0x373256253f40948cULL,
               0x373256253f40948cULL,
           }},
      {.length = 4'096,
       .seed = 0x00000000000c991aULL,
       .offset = 3,
       .expected =
           {
               0x9295f9149ef2496eULL,
               0x2074ce08b211703bULL,
               0x2074ce08b211703bULL,
               0x2074ce08b211703bULL,
           }},
  });
  static_assert(kCases.size() == 20);
  static constexpr auto kPattern = [] {
    std::array<char, 4'112> data{};
    for (std::size_t index = 0; index < data.size(); ++index) {
      data.at(index) = static_cast<char>(((index * 71) + 29) % 256);
    }
    return data;
  }();

  template<HashFn kHash>
  static constexpr auto ConstantResults() {
    std::array<std::uint64_t, kCases.size()> result{};
    for (std::size_t index = 0; index < kCases.size(); ++index) {
      const auto& input = kCases.at(index);
      result.at(index) = kHash(std::string_view(kPattern.data() + input.offset, input.length), input.seed);
    }
    return result;
  }
};

TEST_F(FamboCandidateTest, RepresentativeQualifiedVectors) {
  static constexpr auto kConstantResults = std::to_array({
      ConstantResults<FamboNext6::GetHash64>(),
      ConstantResults<FamboNext7::GetHash64>(),
      ConstantResults<FamboNext7Add::GetHash64>(),
      ConstantResults<FamboNext7Scale::GetHash64>(),
  });
  const auto data = kPattern;
  for (std::size_t index = 0; index < kCases.size(); ++index) {
    const auto& input = kCases.at(index);
    SCOPED_TRACE(Message() << "length=" << input.length << " seed=" << input.seed << " offset=" << input.offset);
    const std::string_view key(data.data() + input.offset, input.length);
    if (input.length <= 16) {
      const auto original = hash_internal::LoadSmall(key.data(), key.size());
      const auto actual = candidate_internal::LoadSmall(key.data(), key.size());
      EXPECT_THAT(actual.a, Eq(original.a));
      EXPECT_THAT(actual.b, Eq(original.b));
    }
    for (std::size_t algorithm = 0; algorithm < kHashes.size(); ++algorithm) {
      EXPECT_THAT(kConstantResults.at(algorithm).at(index), Eq(input.expected.at(algorithm)));
      EXPECT_THAT(kHashes.at(algorithm)(key, input.seed), Eq(input.expected.at(algorithm)));
    }
  }
}

}  // namespace
}  // namespace mbo::hash::measurements::fambo_search
