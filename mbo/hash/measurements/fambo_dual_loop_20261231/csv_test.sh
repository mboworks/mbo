#!/usr/bin/env bash

# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0

# shellcheck disable=SC2317 # Functions are called by the bashtest runner.
set -euo pipefail

# shellcheck disable=SC1090,SC1091,SC2154
source "${mboworks_bashtest}"

function test::csv_artifacts_preserve_every_recorded_value() {
  local directory="${TEST_SRCDIR}/${TEST_WORKSPACE}/mbo/hash/measurements/fambo_dual_loop_20261231"
  TMPDIR="${BASHTEST_TMPDIR}" python3 -m unittest discover -s "${directory}" -p 'csv_test.py' \
    || die "Dense benchmark CSVs differ from their retained summaries."
}

test_runner
