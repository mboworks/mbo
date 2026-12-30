#!/bin/bash

# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0

# shellcheck disable=SC2317 # Functions are called by the bashtest runner.
set -euo pipefail

# shellcheck disable=SC1090,SC1091,SC2154
source "${mboworks_bashtest}"

function test::finalist_measurements_reproduce() {
  local directory="${TEST_SRCDIR}/${TEST_WORKSPACE}/mbo/hash/measurements/fambo_finalists_20261230"
  python3 -m unittest discover -s "${directory}" -p '*_test.py' \
    || die "Fambo finalist evidence or generated artifacts failed verification."
}

test_runner
