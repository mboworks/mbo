#!/usr/bin/env bash

# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0

# shellcheck disable=SC2317 # Functions are called by the bashtest runner.

set -euo pipefail

# shellcheck disable=SC1090,SC1091,SC2154
source "${mboworks_bashtest}"

command -v python3 >/dev/null || die "python3 not found on PATH."

function test::retained_fambo_measurements_reproduce_documented_results() {
  local directory="${TEST_SRCDIR}/${TEST_WORKSPACE}/mbo/hash/measurements/fambo_tuning_20261228"
  python3 -m unittest discover -s "${directory}" -p '*_test.py' \
    || die "Fambo measurement aggregation or generated tables failed verification."
}

test_runner
