// SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
// SPDX-License-Identifier: Apache-2.0
#include "mbo/hash/measurements/hash_remeasure_20261231/constants.h"

namespace mbo::hash::measurements::hash_remeasure::constant_internal {
constinit const std::array<U64, 6> kRuntimeSecrets = {
    source::kSecrets.at(0), source::kSecrets.at(1), source::kSecrets.at(2),
    source::kSecrets.at(3), source::kSecrets.at(4), source::kSecrets.at(5),
};
}
