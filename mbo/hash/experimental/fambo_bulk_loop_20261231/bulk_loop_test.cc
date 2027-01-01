// SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
// SPDX-License-Identifier: Apache-2.0
#include "mbo/hash/measurements/fambo_bulk_loop_20261231/bulk_loop.h"

#include <array>
#include <cstddef>
#include <cstdint>
#include <string_view>

#include "gmock/gmock.h"
#include "gtest/gtest.h"
#include "mbo/hash/measurements/fambo_bulk_loop_20261231/prepared_loop.h"
#include "mbo/hash/measurements/fambo_bulk_loop_20261231/split_fold.h"

namespace mbo::hash::measurements::fambo_bulk_loop {
namespace {
using bulk_internal::LoopKind;
using ::testing::Eq;
using ::testing::Message;

struct BulkLoopTest : ::testing::Test {
  static constexpr auto kLengths = std::to_array<std::size_t>({
      0, 1, 3, 8, 16, 17, 64, 65, 96, 97, 191, 192, 287, 288, 383, 384, 385, 512, 768, 4'096,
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

  template<typename Algo>
  static void CheckAlgorithm() {
    static constexpr auto kExpected = ConstantResults<::mbo::hash::measurements::fambo_search::FamboNext6>();
    static constexpr auto kConstant = ConstantResults<Algo>();
    EXPECT_THAT(kConstant, Eq(kExpected));
    const auto data = kData;
    for (std::size_t index = 0; index < kLengths.size(); ++index) {
      SCOPED_TRACE(Message() << "length=" << kLengths.at(index));
      EXPECT_THAT(
          Algo::GetHash64({data.data() + index % 16, kLengths.at(index)}, kSeeds.at(index % kSeeds.size())),
          Eq(kExpected.at(index)));
    }
  }

  template<std::size_t kUnroll, LoopKind kKind>
  static void Check() {
    CheckAlgorithm<bulk_internal::Algorithm<kUnroll, kKind>>();
  }

  template<std::size_t kMask>
  static void CheckSplit() {
    CheckAlgorithm<split_fold_internal::Algorithm<kMask, false>>();
    CheckAlgorithm<split_fold_internal::Algorithm<kMask, true>>();
  }
};

TEST_F(BulkLoopTest, LengthLoopsPreserveValues) {
  Check<2, LoopKind::kLength>();
  Check<3, LoopKind::kLength>();
  Check<4, LoopKind::kLength>();
}

TEST_F(BulkLoopTest, PointerLoopsPreserveValues) {
  Check<2, LoopKind::kPointer>();
  Check<3, LoopKind::kPointer>();
  Check<4, LoopKind::kPointer>();
}

TEST_F(BulkLoopTest, BiasedCountersPreserveValues) {
  Check<2, LoopKind::kBiased>();
  Check<3, LoopKind::kBiased>();
  Check<4, LoopKind::kBiased>();
}

TEST_F(BulkLoopTest, BorrowCountersPreserveValues) {
  Check<2, LoopKind::kBorrow>();
  Check<3, LoopKind::kBorrow>();
  Check<4, LoopKind::kBorrow>();
}

TEST_F(BulkLoopTest, DeferredFoldsPreserveValues) {
  CheckSplit<32>();
  CheckSplit<48>();
  CheckSplit<56>();
  CheckSplit<63>();
  CheckAlgorithm<split_fold_internal::Algorithm<63, true, true>>();
}

TEST_F(BulkLoopTest, PreparedWindowsPreserveValues) {
  CheckAlgorithm<prepared_internal::Algorithm<2, false>>();
  CheckAlgorithm<prepared_internal::Algorithm<2, true>>();
  CheckAlgorithm<prepared_internal::Algorithm<3, false>>();
  CheckAlgorithm<prepared_internal::Algorithm<3, true>>();
  CheckAlgorithm<prepared_internal::Algorithm<4, false>>();
  CheckAlgorithm<prepared_internal::Algorithm<4, true>>();
  CheckAlgorithm<prepared_internal::Algorithm<8, false>>();
  CheckAlgorithm<prepared_internal::Algorithm<8, true>>();
  CheckAlgorithm<prepared_internal::Algorithm<4, true, true>>();
}
}  // namespace
}  // namespace mbo::hash::measurements::fambo_bulk_loop
