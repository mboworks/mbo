#!/bin/bash

# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0

# shellcheck disable=SC2317 # Functions are called by the bashtest runner.
set -euo pipefail

# shellcheck disable=SC1090,SC1091,SC2154
source "${mboworks_bashtest}"

command -v python3 >/dev/null || die "python3 not found on PATH."

function test::qualified_fambo_research_reproduces() {
  local directory="${TEST_SRCDIR}/${TEST_WORKSPACE}/mbo/hash/measurements/fambo_search_20261230"
  python3 -m unittest discover -v -s "${directory}" -p '*_test.py' \
    || die "Fambo qualification, captures, or generated documentation failed verification."
}

test_runner
