// SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
// SPDX-License-Identifier: Apache-2.0
#include "mbo/hash/measurements/fambo_search_20261230/fambo_candidate.h"

#include <algorithm>
#include <array>
#include <bit>
#include <cstddef>
#include <cstdint>
#include <random>
#include <string>
#include <string_view>

#include "gmock/gmock.h"
#include "gtest/gtest.h"

namespace mbo::hash::measurements::fambo_search {
namespace {

using ::testing::Eq;
using ::testing::Message;
using ::testing::Ne;

// NOLINTBEGIN(*-magic-numbers)
struct FamboCandidateTest : ::testing::Test {
  static_assert(IsHashAlgorithm<FamboNext6>);
  static_assert(IsHashAlgorithm<FamboNext7>);
  static_assert(IsHashAlgorithm<FamboNext7Add>);
  static_assert(IsHashAlgorithm<FamboNext7Scale>);

  using HashFn = std::uint64_t (*)(std::string_view, std::uint64_t) noexcept;

  static constexpr auto kHashes = std::to_array<HashFn>({
      FamboNext6::GetHash64,
      FamboNext7::GetHash64,
      FamboNext7Add::GetHash64,
      FamboNext7Scale::GetHash64,
  });
  static constexpr auto kLengths = std::to_array<std::size_t>({
      0,  1,  2,   3,   4,   7,   8,   9,   15,  16,  17,  31,  32,  33,  47,  48,  49,  63,  64,  65,  95,
      96, 97, 111, 112, 113, 191, 192, 193, 223, 224, 225, 383, 384, 385, 447, 448, 449, 511, 512, 513,
  });
  static constexpr auto kSeeds = std::to_array<std::uint64_t>({0, 5'381, ~std::uint64_t{0}});
  static constexpr auto kPattern = [] {
    std::array<char, 530> data{};
    for (std::size_t index = 0; index < data.size(); ++index) {
      data.at(index) = static_cast<char>(((index * 71) + 29) % 256);
    }
    return data;
  }();

  // Together these alignment chunks cover the exact original 2,097,664-case
  // qualification digest. Each chunk fits the existing MSan small-test timeout.
  static constexpr auto kQualifiedDigests = std::to_array<std::uint64_t>({
      0x6d0f40472e7ce458ULL,
      0x87edf39997e258baULL,
      0xa9b4e408c87d9f6eULL,
      0x3abbe151ce9f9748ULL,
      0xd29cd2e28740f3daULL,
      0x12036982ef673eedULL,
      0xfe692cc7562ca4ecULL,
      0x1af856ca8c6c3c99ULL,
      0x771053c7a5dc5101ULL,
      0x4de6e1f8d5d93b2eULL,
      0x14fa59a80902414fULL,
      0xf70ced4f9c1a4aadULL,
      0x2b4fdd22921a8226ULL,
      0x4d9f94d91c813b9fULL,
      0xe4f6f854b61f9dceULL,
      0x02e89417b89ee128ULL,
  });
  static_assert([] {
    std::uint64_t combined = 0;
    for (const auto part : kQualifiedDigests) {
      combined = std::rotl(combined, 32) ^ part;
    }
    return combined;
  }() == 0xff86025f93b713c1ULL);

  static void CheckQualifiedDigest(std::size_t offset) {
    std::mt19937_64 random(0x9955123);
    std::string data(4'112, '\0');
    for (char& value : data) {
      value = static_cast<char>(random());
    }
    constexpr auto kDrawsPerOffset = 4'097 * 8 * kHashes.size();
    random.discard(offset * kDrawsPerOffset);
    std::uint64_t checksum = 0;
    for (std::size_t length = 0; length <= 4'096; ++length) {
      const std::string_view key(data.data() + offset, length);
      for (std::size_t repetition = 0; repetition < 8; ++repetition) {
        for (const HashFn hash : kHashes) {
          checksum = std::rotl(checksum, 7) ^ hash(key, random());
        }
      }
    }
    EXPECT_THAT(checksum, Eq(kQualifiedDigests.at(offset)));
  }

  template<HashFn kHash>
  static constexpr auto Reference() {
    std::array<std::uint64_t, kLengths.size() * kSeeds.size()> result{};
    std::size_t index = 0;
    for (const std::size_t length : kLengths) {
      for (const std::uint64_t seed : kSeeds) {
        result.at(index++) = kHash(std::string_view(kPattern.data(), length), seed);
      }
    }
    return result;
  }
};

TEST_F(FamboCandidateTest, ConstexprMatchesRuntime) {
  static constexpr auto kReferences = std::to_array({
      Reference<FamboNext6::GetHash64>(),
      Reference<FamboNext7::GetHash64>(),
      Reference<FamboNext7Add::GetHash64>(),
      Reference<FamboNext7Scale::GetHash64>(),
  });
  for (std::size_t algorithm = 0; algorithm < kHashes.size(); ++algorithm) {
    std::size_t index = 0;
    for (const std::size_t length : kLengths) {
      for (const std::uint64_t seed : kSeeds) {
        SCOPED_TRACE(Message() << "algorithm=" << algorithm << " length=" << length << " seed=" << seed);
        EXPECT_THAT(
            kHashes.at(algorithm)(std::string_view(kPattern.data(), length), seed),
            Eq(kReferences.at(algorithm).at(index++)));
      }
    }
  }
}

TEST_F(FamboCandidateTest, QualifiedReferenceDigestOffsetZero) {
  CheckQualifiedDigest(0);
}

TEST_F(FamboCandidateTest, QualifiedReferenceDigestOffsetOne) {
  CheckQualifiedDigest(1);
}

TEST_F(FamboCandidateTest, QualifiedReferenceDigestOffsetTwo) {
  CheckQualifiedDigest(2);
}

TEST_F(FamboCandidateTest, QualifiedReferenceDigestOffsetThree) {
  CheckQualifiedDigest(3);
}

TEST_F(FamboCandidateTest, QualifiedReferenceDigestOffsetFour) {
  CheckQualifiedDigest(4);
}

TEST_F(FamboCandidateTest, QualifiedReferenceDigestOffsetFive) {
  CheckQualifiedDigest(5);
}

TEST_F(FamboCandidateTest, QualifiedReferenceDigestOffsetSix) {
  CheckQualifiedDigest(6);
}

TEST_F(FamboCandidateTest, QualifiedReferenceDigestOffsetSeven) {
  CheckQualifiedDigest(7);
}

TEST_F(FamboCandidateTest, QualifiedReferenceDigestOffsetEight) {
  CheckQualifiedDigest(8);
}

TEST_F(FamboCandidateTest, QualifiedReferenceDigestOffsetNine) {
  CheckQualifiedDigest(9);
}

TEST_F(FamboCandidateTest, QualifiedReferenceDigestOffsetTen) {
  CheckQualifiedDigest(10);
}

TEST_F(FamboCandidateTest, QualifiedReferenceDigestOffsetEleven) {
  CheckQualifiedDigest(11);
}

TEST_F(FamboCandidateTest, QualifiedReferenceDigestOffsetTwelve) {
  CheckQualifiedDigest(12);
}

TEST_F(FamboCandidateTest, QualifiedReferenceDigestOffsetThirteen) {
  CheckQualifiedDigest(13);
}

TEST_F(FamboCandidateTest, QualifiedReferenceDigestOffsetFourteen) {
  CheckQualifiedDigest(14);
}

TEST_F(FamboCandidateTest, QualifiedReferenceDigestOffsetFifteen) {
  CheckQualifiedDigest(15);
}

TEST_F(FamboCandidateTest, FixedBoundaryVectors) {
  static constexpr auto kVectorLengths =
      std::to_array<std::size_t>({0, 1, 16, 17, 32, 33, 48, 49, 64, 65, 96, 97, 112, 113, 448, 449, 4'096});
  static constexpr auto kData = [] {
    std::array<char, 4'096> data{};
    for (std::size_t index = 0; index < data.size(); ++index) {
      data.at(index) = static_cast<char>(((index * 71) + 29) % 256);
    }
    return data;
  }();
  static constexpr std::array<std::array<std::uint64_t, 17>, 4> kExpected{{
      {
          0x5a7c3eb7243bccfaULL,
          0x0528f7d3abc86457ULL,
          0x491647eace1b4f57ULL,
          0x57eca55eabe3e7a0ULL,
          0x1ae21c31dbe65b13ULL,
          0x360cdac154d151d6ULL,
          0x0a3d6491fc9daa47ULL,
          0x5e7fde487c4d9e57ULL,
          0x4a292758e58fa777ULL,
          0xc0ea6f32ffc749a0ULL,
          0x1fdc02cae8364218ULL,
          0xf7faef26f51e1b17ULL,
          0xfb67bd3722a548d5ULL,
          0x4a780847fb1c4107ULL,
          0x7a0b93da11844bedULL,
          0x96bf13ee455ae998ULL,
          0xc24a305adc55ad31ULL,
      },
      {
          0x5a7c3eb7243bccfaULL,
          0x0528f7d3abc86457ULL,
          0x491647eace1b4f57ULL,
          0x57eca55eabe3e7a0ULL,
          0x1ae21c31dbe65b13ULL,
          0x360cdac154d151d6ULL,
          0x0a3d6491fc9daa47ULL,
          0x5e7fde487c4d9e57ULL,
          0x4a292758e58fa777ULL,
          0xc0ea6f32ffc749a0ULL,
          0x1fdc02cae8364218ULL,
          0x9e3e63e50cf18026ULL,
          0x3ee8f1ae2154ea57ULL,
          0xacb712b3b8a610b3ULL,
          0x4c5f704b372f8b52ULL,
          0xfb3979b82dc249acULL,
          0xbc5ddaaf68209b1bULL,
      },
      {
          0x5a7c3eb7243bccfaULL,
          0x0528f7d3abc86457ULL,
          0x491647eace1b4f57ULL,
          0x57eca55eabe3e7a0ULL,
          0x1ae21c31dbe65b13ULL,
          0x2d4b2728ac3ecb9eULL,
          0xa61addaa9dd857e3ULL,
          0x2139fb97624ca3d3ULL,
          0x72a982e51b7dab5fULL,
          0xc0ea6f32ffc749a0ULL,
          0x1fdc02cae8364218ULL,
          0x9e3e63e50cf18026ULL,
          0x3ee8f1ae2154ea57ULL,
          0xacb712b3b8a610b3ULL,
          0x4c5f704b372f8b52ULL,
          0xfb3979b82dc249acULL,
          0xbc5ddaaf68209b1bULL,
      },
      {
          0x5a7c3eb7243bccfaULL,
          0x0528f7d3abc86457ULL,
          0x491647eace1b4f57ULL,
          0x57eca55eabe3e7a0ULL,
          0x1ae21c31dbe65b13ULL,
          0x2268633bb37dfdd5ULL,
          0x81b5fe4f110a502cULL,
          0x3113d6d414147b8aULL,
          0x56f5e3bb980436fbULL,
          0xc0ea6f32ffc749a0ULL,
          0x1fdc02cae8364218ULL,
          0x9e3e63e50cf18026ULL,
          0x3ee8f1ae2154ea57ULL,
          0xacb712b3b8a610b3ULL,
          0x4c5f704b372f8b52ULL,
          0xfb3979b82dc249acULL,
          0xbc5ddaaf68209b1bULL,
      },
  }};
  static constexpr auto kConstexpr = [] {
    auto result = kExpected;
    for (std::size_t algorithm = 0; algorithm < kHashes.size(); ++algorithm) {
      for (std::size_t index = 0; index < kVectorLengths.size(); ++index) {
        result.at(algorithm).at(index) =
            kHashes.at(algorithm)(std::string_view(kData.data(), kVectorLengths.at(index)), 5'381);
      }
    }
    return result;
  }();
  static_assert(kConstexpr == kExpected);
  for (std::size_t algorithm = 0; algorithm < kHashes.size(); ++algorithm) {
    for (std::size_t index = 0; index < kVectorLengths.size(); ++index) {
      SCOPED_TRACE(Message() << "algorithm=" << algorithm << " length=" << kVectorLengths.at(index));
      EXPECT_THAT(
          kHashes.at(algorithm)(std::string_view(kData.data(), kVectorLengths.at(index)), 5'381),
          Eq(kExpected.at(algorithm).at(index)));
    }
  }
}

TEST_F(FamboCandidateTest, SmallLoaderPreservesFamboPacking) {
  for (std::size_t length = 0; length <= 16; ++length) {
    SCOPED_TRACE(Message() << "length=" << length);
    const auto expected = hash_internal::LoadSmall(kPattern.data(), length);
    const auto actual = candidate_internal::LoadSmall(kPattern.data(), length);
    EXPECT_THAT(actual.a, Eq(expected.a));
    EXPECT_THAT(actual.b, Eq(expected.b));
  }
}

TEST_F(FamboCandidateTest, AlignmentPreservesValues) {
  for (const HashFn hash : kHashes) {
    for (const std::size_t length : kLengths) {
      const auto expected = hash(std::string_view(kPattern.data(), length), 5'381);
      for (std::size_t offset = 0; offset < 16; ++offset) {
        std::array<char, kPattern.size() + 16> data{};
        std::ranges::copy(kPattern, data.begin() + static_cast<std::ptrdiff_t>(offset));
        EXPECT_THAT(hash(std::string_view(data.data() + offset, length), 5'381), Eq(expected));
      }
    }
  }
}

TEST_F(FamboCandidateTest, EveryInputByteInfluencesResult) {
  for (const HashFn hash : kHashes) {
    for (const std::size_t length : kLengths) {
      for (const std::uint64_t seed : kSeeds) {
        auto data = kPattern;
        const auto key = std::string_view(data.data(), length);
        const auto expected = hash(key, seed);
        for (std::size_t index = 0; index < length; ++index) {
          SCOPED_TRACE(Message() << "length=" << length << " seed=" << seed << " byte=" << index);
          data.at(index) ^= 0x5a;
          EXPECT_THAT(hash(key, seed), Ne(expected));
          data.at(index) ^= 0x5a;
        }
      }
    }
  }
}

// NOLINTEND(*-magic-numbers)

}  // namespace
}  // namespace mbo::hash::measurements::fambo_search
