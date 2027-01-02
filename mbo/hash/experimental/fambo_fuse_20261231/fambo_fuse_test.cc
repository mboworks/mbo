// SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
// SPDX-License-Identifier: Apache-2.0
#include "mbo/hash/measurements/fambo_fuse_20261231/fambo_fuse.h"

#include <array>
#include <cstddef>
#include <cstdint>
#include <string_view>

#include "gmock/gmock.h"
#include "gtest/gtest.h"
#include "mbo/hash/measurements/fambo_fuse_20261231/fambo_fuse_domain.h"
#include "mbo/hash/measurements/fambo_fuse_20261231/fambo_fuse_lean.h"
#include "mbo/hash/measurements/fambo_fuse_20261231/fambo_fuse_mix.h"
#include "mbo/hash/measurements/fambo_fuse_20261231/fambo_fuse_post.h"
#include "mbo/hash/measurements/fambo_fuse_20261231/fambo_fuse_rounds.h"
#include "mbo/hash/measurements/fambo_fuse_20261231/fambo_fuse_tune.h"

namespace mbo::hash::measurements::fambo_fuse {
namespace {
using ::testing::Eq;
using ::testing::Message;
namespace search = ::mbo::hash::measurements::fambo_search;

struct FamboFuseTest : ::testing::Test {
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

TEST_F(FamboFuseTest, OriginalControlPreservesNextSixValues) {
  static constexpr auto kExpected = ConstantResults<search::FamboNext6>();
  static constexpr auto kActual = ConstantResults<FamboFuseOriginal>();
  EXPECT_THAT(kActual, Eq(kExpected));
  CheckRuntime<FamboFuseOriginal>();
}

TEST_F(FamboFuseTest, UnrollingPreservesFusedValues) {
  static constexpr auto kExpected = ConstantResults<FamboFuse>();
  static constexpr auto kActual = ConstantResults<FamboFuseUnroll1>();
  EXPECT_THAT(kActual, Eq(kExpected));
  CheckRuntime<FamboFuseUnroll1>();
}

TEST_F(FamboFuseTest, CandidatesAgreeAtCompileTimeAndRuntime) {
  CheckRuntime<FamboFuse>();
  CheckRuntime<FamboFuseBare>();
  CheckRuntime<FamboFuseArx>();
  CheckRuntime<FamboFuseRotate23>();
  CheckRuntime<FamboFuseShift>();
  CheckRuntime<FamboFuseKeepShort>();
  CheckRuntime<FamboFuseArxKeepShort>();
  CheckRuntime<FamboFuseArx4>();
  CheckRuntime<FamboFuseArx6>();
  CheckRuntime<FamboFuseArx4KeepShort>();
  CheckRuntime<FamboFusePostXor>();
  CheckRuntime<FamboFusePostArx2>();
  CheckRuntime<FamboFusePostArx4>();
  CheckRuntime<FamboFuseTuneOriginal>();
  CheckRuntime<FamboFuseMixOriginal>();
  CheckRuntime<FamboFuseDomainOriginal>();
  CheckRuntime<FamboFuseArx6KeepShort>();
  CheckRuntime<fuse_internal::DomainAlgorithm<fuse_internal::DomainOptions{
      .mode = 4,
      .left_secret = 32,
      .right_secret = 33,
      .first_rotation = 32,
      .second_rotation = 19,
      .preserve_short = true}>>();
  CheckRuntime<fuse_internal::DomainAlgorithm<fuse_internal::DomainOptions{
      .mode = 6,
      .left_secret = 10,
      .right_secret = 11,
      .first_rotation = 13,
      .second_rotation = 37,
      .preserve_short = true}>>();
  CheckRuntime<::mbo::hash::measurements::fambo_fuse::fuse_internal::LeanAlgorithm<
      ::mbo::hash::measurements::fambo_fuse::fuse_internal::LeanOptions{
          .pairs = 2, .right_secret = 40, .first_rotation = 13, .second_rotation = 37, .length_mode = 2}>>();
  CheckRuntime<::mbo::hash::measurements::fambo_fuse::fuse_internal::LeanAlgorithm<
      ::mbo::hash::measurements::fambo_fuse::fuse_internal::LeanOptions{
          .pairs = 2, .right_secret = 40, .first_rotation = 23, .second_rotation = 41, .length_mode = 3}>>();
  CheckRuntime<::mbo::hash::measurements::fambo_fuse::fuse_internal::LeanAlgorithm<
      ::mbo::hash::measurements::fambo_fuse::fuse_internal::LeanOptions{
          .pairs = 2, .right_secret = 40, .first_rotation = 21, .second_rotation = 35, .length_mode = 0}>>();
  CheckRuntime<::mbo::hash::measurements::fambo_fuse::fuse_internal::LeanAlgorithm<
      ::mbo::hash::measurements::fambo_fuse::fuse_internal::LeanOptions{
          .pairs = 3, .right_secret = 40, .first_rotation = 17, .second_rotation = 29, .length_mode = 2}>>();
  CheckRuntime<::mbo::hash::measurements::fambo_fuse::fuse_internal::LeanAlgorithm<
      ::mbo::hash::measurements::fambo_fuse::fuse_internal::LeanOptions{
          .pairs = 3, .right_secret = 40, .first_rotation = 21, .second_rotation = 35, .length_mode = 3}>>();
  CheckRuntime<::mbo::hash::measurements::fambo_fuse::fuse_internal::LeanAlgorithm<
      ::mbo::hash::measurements::fambo_fuse::fuse_internal::LeanOptions{
          .pairs = 3, .right_secret = 40, .first_rotation = 23, .second_rotation = 41, .length_mode = 0}>>();
  CheckRuntime<::mbo::hash::measurements::fambo_fuse::fuse_internal::LeanAlgorithm<
      ::mbo::hash::measurements::fambo_fuse::fuse_internal::LeanOptions{
          .pairs = 3, .right_secret = 0, .first_rotation = 21, .second_rotation = 35, .length_mode = 2}>>();
  CheckRuntime<::mbo::hash::measurements::fambo_fuse::fuse_internal::LeanAlgorithm<
      ::mbo::hash::measurements::fambo_fuse::fuse_internal::LeanOptions{
          .pairs = 3, .right_secret = 0, .first_rotation = 23, .second_rotation = 41, .length_mode = 3}>>();
}

}  // namespace
}  // namespace mbo::hash::measurements::fambo_fuse
