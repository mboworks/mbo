#!/usr/bin/env bash

# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0

# shellcheck disable=SC2317 # Functions are called by the bashtest runner.
set -euo pipefail

# shellcheck disable=SC1090,SC1091,SC2154
source "${mboworks_bashtest}"

function test::layout_artifacts_regenerate() {
  local directory="${TEST_SRCDIR}/${TEST_WORKSPACE}/mbo/hash/measurements/fambo_tembo_layout_20261231"
  python3 -m unittest discover -s "${directory}" -p 'report_regeneration.py' \
    || die "Fambo/Tembo layout artifacts failed regeneration."
}

test_runner
