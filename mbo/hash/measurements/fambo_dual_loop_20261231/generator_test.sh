#!/usr/bin/env bash

# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0

# shellcheck disable=SC2317 # Functions are called by the bashtest runner.
set -euo pipefail

# shellcheck disable=SC1090,SC1091,SC2154
source "${mboworks_bashtest}"

function test::dense_registry_and_summary_rules() {
  local directory="${TEST_SRCDIR}/${TEST_WORKSPACE}/mbo/hash/measurements/fambo_dual_loop_20261231"
  TMPDIR="${BASHTEST_TMPDIR}" python3 -m unittest discover -s "${directory}" -p 'generator_test.py' \
    || die "Dense registry generation failed verification."
  TMPDIR="${BASHTEST_TMPDIR}" python3 -m unittest discover -s "${directory}" -p 'summary_test.py' \
    || die "Dense summary rules failed verification."
  TMPDIR="${BASHTEST_TMPDIR}" python3 -m unittest discover -s "${directory}" -p 'external_viewer_test.py' \
    || die "Offline measurement storage failed verification."
  TMPDIR="${BASHTEST_TMPDIR}" python3 -m unittest discover -s "${directory}" -p 'evidence_test.py' \
    || die "Complete-log retention failed verification."
}

test_runner
