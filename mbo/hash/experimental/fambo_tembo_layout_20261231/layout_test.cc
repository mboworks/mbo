// SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
// SPDX-License-Identifier: Apache-2.0
#include "mbo/hash/measurements/fambo_tembo_layout_20261231/layout.h"

#include <array>
#include <cstddef>
#include <cstdint>
#include <string_view>

#include "gmock/gmock.h"
#include "gtest/gtest.h"
#include "mbo/hash/measurements/fambo_tembo_layout_20261231/masked_medium.h"

namespace mbo::hash::measurements::fambo_tembo_layout {
namespace {
using ::testing::Eq;
using ::testing::Message;
namespace search = ::mbo::hash::measurements::fambo_search;
namespace finalists = ::mbo::hash::measurements::fambo_finalists;

struct LayoutTest : ::testing::Test {
  struct Input {
    std::size_t length;
    std::uint64_t seed;
    std::size_t offset;
  };

  static constexpr auto kInputs = std::to_array<Input>({
      {.length = 0, .seed = 0, .offset = 0},
      {.length = 1, .seed = 5'381, .offset = 1},
      {.length = 3, .seed = ~std::uint64_t{0}, .offset = 7},
      {.length = 8, .seed = 0xc991a, .offset = 15},
      {.length = 16, .seed = 0, .offset = 3},
      {.length = 17, .seed = 5'381, .offset = 7},
      {.length = 32, .seed = ~std::uint64_t{0}, .offset = 15},
      {.length = 33, .seed = 0xc991a, .offset = 1},
      {.length = 48, .seed = 0, .offset = 7},
      {.length = 49, .seed = 5'381, .offset = 15},
      {.length = 64, .seed = ~std::uint64_t{0}, .offset = 3},
      {.length = 65, .seed = 0xc991a, .offset = 1},
      {.length = 79, .seed = 0, .offset = 15},
      {.length = 80, .seed = 5'381, .offset = 7},
      {.length = 81, .seed = ~std::uint64_t{0}, .offset = 1},
      {.length = 96, .seed = 0xc991a, .offset = 3},
      {.length = 97, .seed = 0, .offset = 7},
      {.length = 320, .seed = 5'381, .offset = 15},
      {.length = 384, .seed = ~std::uint64_t{0}, .offset = 1},
      {.length = 4'096, .seed = 0xc991a, .offset = 7},
  });

  static constexpr auto kData = [] {
    std::array<char, 4'112> data{};
    for (std::size_t index = 0; index < data.size(); ++index) {
      data.at(index) = static_cast<char>(((index * 71) + 29) % 256);
    }
    return data;
  }();
  using HashFn = std::uint64_t (*)(std::string_view, std::uint64_t) noexcept;

  template<typename Algo>
  static constexpr auto ConstantResults() {
    std::array<std::uint64_t, kInputs.size()> result{};
    for (std::size_t index = 0; index < kInputs.size(); ++index) {
      const auto& input = kInputs.at(index);
      result.at(index) = Algo::GetHash64(std::string_view(kData.data() + input.offset, input.length), input.seed);
    }
    return result;
  }

  template<typename Reference, typename... Variants>
  static void CheckLayouts() {
    static constexpr auto kExpected = ConstantResults<Reference>();
    static constexpr auto kConstant = std::to_array({ConstantResults<Variants>()...});
    static constexpr auto kHashes = std::to_array<HashFn>({Variants::GetHash64...});
    const auto data = kData;
    for (std::size_t index = 0; index < kInputs.size(); ++index) {
      const auto& input = kInputs.at(index);
      SCOPED_TRACE(Message() << "length=" << input.length << " seed=" << input.seed << " offset=" << input.offset);
      const std::string_view key(data.data() + input.offset, input.length);
      for (std::size_t algorithm = 0; algorithm < kHashes.size(); ++algorithm) {
        EXPECT_THAT(kConstant.at(algorithm).at(index), Eq(kExpected.at(index)));
        EXPECT_THAT(kHashes.at(algorithm)(key, input.seed), Eq(kExpected.at(index)));
      }
      EXPECT_THAT(Reference::GetHash64(key, input.seed), Eq(kExpected.at(index)));
    }
  }

  template<
      std::size_t kLanes,
      std::size_t kConstants,
      bool kSecretInit = false,
      tembo::LaneReduction kReduction = tembo::LaneReduction::kMultiply,
      tembo::SeedLengthMixing kLength = tembo::tembo_internal::DefaultSeedLengthMixing(kLanes, kConstants, kSecretInit)>
  static void CheckFamily() {
    constexpr layout_internal::TemboOptions kOptions{
        .lanes = kLanes,
        .constants = kConstants,
        .unroll = 2,
        .secret_init = kSecretInit,
        .length_mixing = kLength,
        .reduction = kReduction,
    };
    SCOPED_TRACE(
        Message() << "lanes=" << kLanes << " constants=" << kConstants << " secret_init=" << kSecretInit
                  << " reduction=" << static_cast<int>(kReduction) << " length=" << static_cast<int>(kLength));
    CheckLayouts<
        tembo::Algorithm<kLanes, kConstants, kSecretInit, kLength, kReduction>,
        layout_internal::TemboLayout<kOptions>>();
  }
};

TEST_F(LayoutTest, MediumDispatchPreservesSixAndSevenLaneValues) {
  CheckLayouts<
      search::FamboNext6, Fambo6DispatchUnroll1, Fambo6DispatchUnroll4, finalists::Fambo6Dispatch,
      finalists::Fambo6Unroll1, Fambo6MaskedUnroll1, Fambo6MaskedUnroll4>();
  CheckLayouts<search::FamboNext7, Fambo7DispatchUnroll4, Fambo7MaskedUnroll4>();
}

TEST_F(LayoutTest, TemboFiveLayoutsPreserveValues) {
  CheckLayouts<
      tembo::Algorithm<5, 4>, Tembo5FlatUnroll1, Tembo5FlatUnroll2, Tembo5FlatUnroll4, Tembo5DispatchUnroll1,
      Tembo5DispatchUnroll4, Tembo5LeanUnroll4, Tembo5MaskedUnroll1, Tembo5MaskedUnroll4>();
}

TEST_F(LayoutTest, TemboFamilyPreservesInitializationReductionAndTailMapping) {
  using enum tembo::LaneReduction;
  using enum tembo::SeedLengthMixing;
  CheckFamily<2, 3>();
  CheckFamily<3, 4>();
  CheckFamily<4, 4>();
  CheckFamily<5, 4>();
  CheckFamily<6, 4>();
  CheckFamily<7, 4>();
  CheckFamily<8, 8>();
  CheckFamily<9, 4>();
  CheckFamily<10, 8>();
  CheckFamily<11, 4>();
  CheckFamily<12, 8>();
  CheckFamily<13, 4>();
  CheckFamily<14, 8>();
  CheckFamily<15, 4>();
  CheckFamily<16, 8>();
  CheckFamily<5, 3, true>();
  CheckFamily<6, 40, true, kXor>();
  CheckFamily<7, 4, false, kXor, kDisabled>();
  CheckFamily<12, 4, true, kXor, kEnabled>();
  CheckFamily<16, 40, false, kXor>();
  CheckFamily<4, 4, false, kXor>();
  CheckFamily<7, 4, false, kXor>();
  CheckFamily<8, 8, false, kXor>();
  CheckFamily<12, 8, false, kXor>();
  CheckFamily<16, 8, false, kXor>();
}

TEST_F(LayoutTest, FiveLanePrototypeAgreesAtCompileTimeAndRuntime) {
  CheckLayouts<FamboNext5Unroll4, FamboNext5Unroll1, Fambo5MaskedUnroll1, Fambo5MaskedUnroll4>();
}

}  // namespace
}  // namespace mbo::hash::measurements::fambo_tembo_layout
