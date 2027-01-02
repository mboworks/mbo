// SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
// SPDX-License-Identifier: Apache-2.0
#include "mbo/hash/measurements/tembo5_optimization_20261231/tembo5_layout.h"

#include <array>
#include <cstddef>
#include <cstdint>
#include <string_view>

#include "gmock/gmock.h"
#include "gtest/gtest.h"

namespace mbo::hash::measurements::tembo5_optimization {
namespace {
using ::testing::Eq;
using ::testing::Message;

struct Tembo5LayoutTest : ::testing::Test {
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

  template<typename Algo>
  static void CheckRuntime() {
    static constexpr auto kExpected = ConstantResults<Algo>();
    const auto data = kData;
    for (std::size_t index = 0; index < kInputs.size(); ++index) {
      const auto& input = kInputs.at(index);
      SCOPED_TRACE(Message() << "length=" << input.length << " seed=" << input.seed << " offset=" << input.offset);
      EXPECT_THAT(Algo::GetHash64({data.data() + input.offset, input.length}, input.seed), Eq(kExpected.at(index)));
    }
  }
};

TEST_F(Tembo5LayoutTest, LayoutsPreserveTemboFiveValuesAtCompileTimeAndRuntime) {
  static constexpr auto kExpected = ConstantResults<Tembo5Baseline>();
  EXPECT_THAT(ConstantResults<Tembo5Baseline>(), Eq(kExpected));
  CheckRuntime<Tembo5Baseline>();
  EXPECT_THAT(ConstantResults<opt_internal::Base>(), Eq(kExpected));
  CheckRuntime<opt_internal::Base>();
  EXPECT_THAT(ConstantResults<Tembo5LeanShort>(), Eq(kExpected));
  CheckRuntime<Tembo5LeanShort>();
  EXPECT_THAT(ConstantResults<Tembo5EndBulk>(), Eq(kExpected));
  CheckRuntime<Tembo5EndBulk>();
  EXPECT_THAT(ConstantResults<Tembo5EndLarge>(), Eq(kExpected));
  CheckRuntime<Tembo5EndLarge>();
  EXPECT_THAT(ConstantResults<Tembo5PreloadFinal>(), Eq(kExpected));
  CheckRuntime<Tembo5PreloadFinal>();
  EXPECT_THAT(ConstantResults<Tembo5OutlineBulk>(), Eq(kExpected));
  CheckRuntime<Tembo5OutlineBulk>();
}
}  // namespace
}  // namespace mbo::hash::measurements::tembo5_optimization
