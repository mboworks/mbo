#!/usr/bin/env bash

# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0

# shellcheck disable=SC2317 # Functions are called by the bashtest runner.
set -euo pipefail

# shellcheck disable=SC1090,SC1091,SC2154
source "${mboworks_bashtest}"

function test::all_retained_measurements_are_available() {
  local directory="${TEST_SRCDIR}/${TEST_WORKSPACE}/mbo/hash/measurements/hash_all_20261231"
  TMPDIR="${BASHTEST_TMPDIR}" python3 -m unittest discover -s "${directory}" -p 'catalog_test.py' \
    || die "The complete hash catalog lost source measurements or metadata."
}

test_runner
