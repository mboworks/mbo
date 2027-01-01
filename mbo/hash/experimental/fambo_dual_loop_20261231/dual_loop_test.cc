// SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
// SPDX-License-Identifier: Apache-2.0
#include <array>
#include <cstddef>
#include <cstdint>
#include <string_view>
#include <type_traits>

#include "gmock/gmock.h"
#include "gtest/gtest.h"
#include "mbo/hash/measurements/fambo_dual_loop_20261231/bulk_loop.h"
#include "mbo/hash/measurements/fambo_dual_loop_20261231/prepared_loop.h"
#include "mbo/hash/measurements/fambo_dual_loop_20261231/split_fold.h"

namespace mbo::hash::measurements::fambo_dual_loop {
namespace {
using bulk_internal::LoopKind;
using ::testing::Eq;
using ::testing::Message;

struct DualLoopTest : ::testing::Test {
  static constexpr auto kLengths = std::to_array<std::size_t>({
      0,   1,   16,  17,  64,  65,  96,  97,  111,   112,   113,   287,
      288, 384, 385, 447, 448, 449, 512, 896, 1'008, 1'009, 1'792, 4'096,
  });
  static constexpr auto kSeeds = std::to_array<std::uint64_t>({0, 5'381, ~std::uint64_t{0}, 0xc991a});
  static constexpr auto kData = [] {
    std::array<char, 4'112> data{};
    for (std::size_t index = 0; index < data.size(); ++index) {
      data.at(index) = static_cast<char>(((index * 71) + 29) % 256);
    }
    return data;
  }();

  template<typename Algo>
  static constexpr auto ConstantResults() {
    std::array<std::uint64_t, kLengths.size()> result{};
    for (std::size_t index = 0; index < kLengths.size(); ++index) {
      result.at(index) =
          Algo::GetHash64({kData.data() + index % 16, kLengths.at(index)}, kSeeds.at(index % kSeeds.size()));
    }
    return result;
  }

  template<std::size_t kLanes, typename Algo>
  static void CheckAlgorithm() {
    using Reference = std::conditional_t<
        kLanes == 6, ::mbo::hash::measurements::fambo_search::FamboNext6,
        ::mbo::hash::measurements::fambo_search::FamboNext7>;
    static constexpr auto kExpected = ConstantResults<Reference>();
    static constexpr auto kConstant = ConstantResults<Algo>();
    EXPECT_THAT(kConstant, Eq(kExpected));
    const auto data = kData;
    for (std::size_t index = 0; index < kLengths.size(); ++index) {
      SCOPED_TRACE(Message() << "lanes=" << kLanes << " length=" << kLengths.at(index));
      EXPECT_THAT(
          Algo::GetHash64({data.data() + index % 16, kLengths.at(index)}, kSeeds.at(index % kSeeds.size())),
          Eq(kExpected.at(index)));
    }
  }

  template<std::size_t kLanes, LoopKind kKind>
  static void CheckLoops() {
    CheckAlgorithm<kLanes, bulk_internal::Algorithm<kLanes, 2, kKind>>();
    CheckAlgorithm<kLanes, bulk_internal::Algorithm<kLanes, 3, kKind>>();
    CheckAlgorithm<kLanes, bulk_internal::Algorithm<kLanes, 4, kKind>>();
  }

  template<std::size_t kLanes, std::size_t kCount>
  static void CheckSplit() {
    constexpr std::size_t kMask = ((std::size_t{1} << kCount) - 1) << (kLanes - kCount);
    CheckAlgorithm<kLanes, split_fold_internal::Algorithm<kLanes, kMask, false>>();
    CheckAlgorithm<kLanes, split_fold_internal::Algorithm<kLanes, kMask, true>>();
  }

  template<std::size_t kLanes>
  static void CheckFolds() {
    CheckSplit<kLanes, 1>();
    CheckSplit<kLanes, 2>();
    CheckSplit<kLanes, 3>();
    CheckSplit<kLanes, kLanes>();
    CheckAlgorithm<kLanes, split_fold_internal::Algorithm<kLanes, (std::size_t{1} << kLanes) - 1, true, true>>();
  }

  template<std::size_t kLanes, std::size_t kUnroll>
  static void CheckPrepared() {
    CheckAlgorithm<kLanes, prepared_internal::Algorithm<kLanes, kUnroll, false>>();
    CheckAlgorithm<kLanes, prepared_internal::Algorithm<kLanes, kUnroll, true>>();
  }

  template<std::size_t kLanes>
  static void CheckPreparedFamily() {
    CheckPrepared<kLanes, 2>();
    CheckPrepared<kLanes, 3>();
    CheckPrepared<kLanes, 4>();
    CheckPrepared<kLanes, 8>();
    CheckAlgorithm<kLanes, prepared_internal::Algorithm<kLanes, 4, true, true>>();
  }
};

TEST_F(DualLoopTest, LengthLoopsPreserveBothIdentities) {
  CheckLoops<6, LoopKind::kLength>();
  CheckLoops<7, LoopKind::kLength>();
}

TEST_F(DualLoopTest, PointerLoopsPreserveBothIdentities) {
  CheckLoops<6, LoopKind::kPointer>();
  CheckLoops<7, LoopKind::kPointer>();
}

TEST_F(DualLoopTest, BiasedCountersPreserveBothIdentities) {
  CheckLoops<6, LoopKind::kBiased>();
  CheckLoops<7, LoopKind::kBiased>();
}

TEST_F(DualLoopTest, BorrowCountersPreserveBothIdentities) {
  CheckLoops<6, LoopKind::kBorrow>();
  CheckLoops<7, LoopKind::kBorrow>();
}

TEST_F(DualLoopTest, DeferredFoldsPreserveBothIdentities) {
  CheckFolds<6>();
  CheckFolds<7>();
}

TEST_F(DualLoopTest, PreparedOperandsPreserveBothIdentities) {
  CheckPreparedFamily<6>();
  CheckPreparedFamily<7>();
}
}  // namespace
}  // namespace mbo::hash::measurements::fambo_dual_loop
