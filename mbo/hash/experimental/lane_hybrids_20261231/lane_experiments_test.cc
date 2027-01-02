// SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
// SPDX-License-Identifier: Apache-2.0
#include "mbo/hash/measurements/lane_hybrids_20261231/lane_experiments.h"

#include <array>
#include <cstddef>
#include <cstdint>
#include <string_view>

#include "gmock/gmock.h"
#include "gtest/gtest.h"

namespace mbo::hash::measurements::lane_hybrids {
namespace {
using ::testing::Eq;
using ::testing::Message;

struct LaneExperimentTest : ::testing::Test {
  struct Input {
    std::size_t length;
    std::uint64_t seed;
    std::size_t offset;
  };

  static constexpr auto kInputs = std::to_array<Input>({
      {
          .length = 0,
          .seed = 0,
          .offset = 0,
      },
      {
          .length = 1,
          .seed = 5'381,
          .offset = 1,
      },
      {
          .length = 3,
          .seed = ~std::uint64_t{0},
          .offset = 7,
      },
      {
          .length = 8,
          .seed = 0xc991a,
          .offset = 15,
      },
      {
          .length = 16,
          .seed = 0,
          .offset = 3,
      },
      {
          .length = 17,
          .seed = 5'381,
          .offset = 7,
      },
      {
          .length = 32,
          .seed = ~std::uint64_t{0},
          .offset = 15,
      },
      {
          .length = 33,
          .seed = 0xc991a,
          .offset = 1,
      },
      {
          .length = 48,
          .seed = 0,
          .offset = 7,
      },
      {
          .length = 49,
          .seed = 5'381,
          .offset = 15,
      },
      {
          .length = 64,
          .seed = ~std::uint64_t{0},
          .offset = 3,
      },
      {
          .length = 65,
          .seed = 0xc991a,
          .offset = 1,
      },
      {
          .length = 79,
          .seed = 0,
          .offset = 15,
      },
      {
          .length = 80,
          .seed = 5'381,
          .offset = 7,
      },
      {
          .length = 81,
          .seed = ~std::uint64_t{0},
          .offset = 1,
      },
      {
          .length = 96,
          .seed = 0xc991a,
          .offset = 3,
      },
      {
          .length = 97,
          .seed = 0,
          .offset = 7,
      },
      {
          .length = 320,
          .seed = 5'381,
          .offset = 15,
      },
      {
          .length = 384,
          .seed = ~std::uint64_t{0},
          .offset = 1,
      },
      {
          .length = 4'096,
          .seed = 0xc991a,
          .offset = 7,
      },
  });

  static constexpr auto kData = [] {
    std::array<char, 4'112> data{};
    for (std::size_t index = 0; index < data.size(); ++index) {
      data.at(index) = static_cast<char>(((index * 71) + 29) % 256);
    }
    return data;
  }();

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

using Candidate0 = ::mbo::hash::measurements::lane_hybrids::lane_internal::Algorithm<
    ::mbo::hash::measurements::lane_hybrids::lane_internal::LaneOptions{.lanes = 6, .table_lanes = 32}>;
using Candidate1 = ::mbo::hash::measurements::lane_hybrids::lane_internal::Algorithm<
    ::mbo::hash::measurements::lane_hybrids::lane_internal::LaneOptions{.lanes = 6, .table_lanes = 48}>;
using Candidate2 = ::mbo::hash::measurements::lane_hybrids::lane_internal::Algorithm<
    ::mbo::hash::measurements::lane_hybrids::lane_internal::LaneOptions{.lanes = 6, .table_lanes = 56}>;
using Candidate3 = ::mbo::hash::measurements::lane_hybrids::lane_internal::Algorithm<
    ::mbo::hash::measurements::lane_hybrids::lane_internal::LaneOptions{.lanes = 6, .table_lanes = 63}>;
using Candidate4 = ::mbo::hash::measurements::lane_hybrids::lane_internal::Algorithm<
    ::mbo::hash::measurements::lane_hybrids::lane_internal::LaneOptions{.lanes = 5, .table_lanes = 16}>;
using Candidate5 = ::mbo::hash::measurements::lane_hybrids::lane_internal::Algorithm<
    ::mbo::hash::measurements::lane_hybrids::lane_internal::LaneOptions{.lanes = 5, .table_lanes = 24}>;
using Candidate6 = ::mbo::hash::measurements::lane_hybrids::lane_internal::Algorithm<
    ::mbo::hash::measurements::lane_hybrids::lane_internal::LaneOptions{.lanes = 5, .table_lanes = 28}>;
using Candidate7 = ::mbo::hash::measurements::lane_hybrids::lane_internal::Algorithm<
    ::mbo::hash::measurements::lane_hybrids::lane_internal::LaneOptions{.lanes = 5, .table_lanes = 31}>;
using Candidate8 = ::mbo::hash::measurements::lane_hybrids::lane_internal::Algorithm<
    ::mbo::hash::measurements::lane_hybrids::lane_internal::LaneOptions{.lanes = 6, .arx_lanes = 32, .recipe = 0}>;
using Candidate9 = ::mbo::hash::measurements::lane_hybrids::lane_internal::Algorithm<
    ::mbo::hash::measurements::lane_hybrids::lane_internal::LaneOptions{.lanes = 6, .arx_lanes = 48, .recipe = 0}>;
using Candidate10 = ::mbo::hash::measurements::lane_hybrids::lane_internal::Algorithm<
    ::mbo::hash::measurements::lane_hybrids::lane_internal::LaneOptions{.lanes = 6, .arx_lanes = 32, .recipe = 1}>;
using Candidate11 = ::mbo::hash::measurements::lane_hybrids::lane_internal::Algorithm<
    ::mbo::hash::measurements::lane_hybrids::lane_internal::LaneOptions{.lanes = 6, .arx_lanes = 48, .recipe = 1}>;
using Candidate12 = ::mbo::hash::measurements::lane_hybrids::lane_internal::Algorithm<
    ::mbo::hash::measurements::lane_hybrids::lane_internal::LaneOptions{.lanes = 6, .arx_lanes = 32, .recipe = 2}>;
using Candidate13 = ::mbo::hash::measurements::lane_hybrids::lane_internal::Algorithm<
    ::mbo::hash::measurements::lane_hybrids::lane_internal::LaneOptions{.lanes = 6, .arx_lanes = 48, .recipe = 2}>;
using Candidate14 = ::mbo::hash::measurements::lane_hybrids::lane_internal::Algorithm<
    ::mbo::hash::measurements::lane_hybrids::lane_internal::LaneOptions{.lanes = 5, .arx_lanes = 16, .recipe = 0}>;
using Candidate15 = ::mbo::hash::measurements::lane_hybrids::lane_internal::Algorithm<
    ::mbo::hash::measurements::lane_hybrids::lane_internal::LaneOptions{.lanes = 5, .arx_lanes = 24, .recipe = 0}>;
using Candidate16 = ::mbo::hash::measurements::lane_hybrids::lane_internal::Algorithm<
    ::mbo::hash::measurements::lane_hybrids::lane_internal::LaneOptions{.lanes = 5, .arx_lanes = 16, .recipe = 1}>;
using Candidate17 = ::mbo::hash::measurements::lane_hybrids::lane_internal::Algorithm<
    ::mbo::hash::measurements::lane_hybrids::lane_internal::LaneOptions{.lanes = 5, .arx_lanes = 24, .recipe = 1}>;
using Candidate18 = ::mbo::hash::measurements::lane_hybrids::lane_internal::Algorithm<
    ::mbo::hash::measurements::lane_hybrids::lane_internal::LaneOptions{.lanes = 5, .arx_lanes = 16, .recipe = 2}>;
using Candidate19 = ::mbo::hash::measurements::lane_hybrids::lane_internal::Algorithm<
    ::mbo::hash::measurements::lane_hybrids::lane_internal::LaneOptions{.lanes = 5, .arx_lanes = 24, .recipe = 2}>;

TEST_F(LaneExperimentTest, ControlsPreserveEstablishedValues) {
  EXPECT_THAT(
      ConstantResults<FamboLaneControl>(), Eq(ConstantResults<::mbo::hash::measurements::fambo_search::FamboNext6>()));
  CheckRuntime<FamboLaneControl>();
  EXPECT_THAT(
      ConstantResults<TemboLaneControl>(),
      Eq(ConstantResults<::mbo::hash::measurements::tembo5_optimization::Tembo5LeanShort>()));
  CheckRuntime<TemboLaneControl>();
}

TEST_F(LaneExperimentTest, PerLaneTableLoadsPreserveValues) {
  EXPECT_THAT(ConstantResults<Candidate0>(), Eq(ConstantResults<FamboLaneControl>()));
  CheckRuntime<Candidate0>();
  EXPECT_THAT(ConstantResults<Candidate1>(), Eq(ConstantResults<FamboLaneControl>()));
  CheckRuntime<Candidate1>();
  EXPECT_THAT(ConstantResults<Candidate2>(), Eq(ConstantResults<FamboLaneControl>()));
  CheckRuntime<Candidate2>();
  EXPECT_THAT(ConstantResults<Candidate3>(), Eq(ConstantResults<FamboLaneControl>()));
  CheckRuntime<Candidate3>();
  EXPECT_THAT(ConstantResults<Candidate4>(), Eq(ConstantResults<TemboLaneControl>()));
  CheckRuntime<Candidate4>();
  EXPECT_THAT(ConstantResults<Candidate5>(), Eq(ConstantResults<TemboLaneControl>()));
  CheckRuntime<Candidate5>();
  EXPECT_THAT(ConstantResults<Candidate6>(), Eq(ConstantResults<TemboLaneControl>()));
  CheckRuntime<Candidate6>();
  EXPECT_THAT(ConstantResults<Candidate7>(), Eq(ConstantResults<TemboLaneControl>()));
  CheckRuntime<Candidate7>();
}

TEST_F(LaneExperimentTest, HybridCompileTimeAndRuntimeAgreeOnRepresentativeInputs) {
  CheckRuntime<Candidate8>();
  CheckRuntime<Candidate9>();
  CheckRuntime<Candidate10>();
  CheckRuntime<Candidate11>();
  CheckRuntime<Candidate12>();
  CheckRuntime<Candidate13>();
  CheckRuntime<Candidate14>();
  CheckRuntime<Candidate15>();
  CheckRuntime<Candidate16>();
  CheckRuntime<Candidate17>();
  CheckRuntime<Candidate18>();
  CheckRuntime<Candidate19>();
}
}  // namespace
}  // namespace mbo::hash::measurements::lane_hybrids
