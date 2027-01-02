# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Pack every selectable mean at display precision (v3) or nine decimals (v4).

The twelve columns contain CPU unit exponent, CPU best-three mantissa, four
successive CPU-mean gaps, rate unit exponent, best-three rate residual and four
successive residual differences. CPU bases use signed deltas across lengths;
rate residuals use signed values. Other columns are unsigned. Signed integers
use zigzag coding, followed by seven-bit unsigned varints and base64 for JSON.
The HTML envelope supplies gzip. Reciprocal prediction is lossless after the
documented display rounding: residuals retain independently measured rate means.
"""

import base64
import math
import statistics

WORKLOADS = ('exact', 'short', 'web')
FORMAT = 'mean-best-3-5-7-9-all-v3'
SCALE = 10000


def unpack_profile(profile):
    """Decode a published v3/v4 profile without changing its capture metadata."""
    encoding = profile.get('sample_encoding')
    if not encoding:
        return profile
    if encoding not in (FORMAT, 'mean-best-3-5-7-9-all-v4'):
        raise ValueError('unknown sample encoding')
    precise = encoding.endswith('-v4')
    scale = 10**9 if precise else SCALE
    count = sum(len(profile['point_sizes'][workload]) for workload in WORKLOADS)
    if len(profile['rate_predictors']) != count:
        raise ValueError('invalid rate predictor count')
    algorithms = {}
    for name, encoded in profile['algorithms'].items():
        raw = iter(base64.b64decode(encoded, validate=True))
        columns = []
        for column in range(12):
            values, previous = [], 0
            for _ in range(count):
                value, shift = 0, 0
                while True:
                    try:
                        byte = next(raw)
                    except StopIteration as error:
                        raise ValueError('truncated sample data') from error
                    value += (byte & 127) << shift
                    if value > 2**53 - 1 or shift > 49:
                        raise ValueError('sample integer exceeds viewer range')
                    if not byte & 128:
                        break
                    shift += 7
                if column == 1 or column >= 7:
                    value = -(value + 1) // 2 if value & 1 else value // 2
                if column == 1:
                    previous += value
                    value = previous
                values.append(value)
            columns.append(values)
        if next(raw, None) is not None:
            raise ValueError('unexpected trailing sample data')
        point_index, workloads = 0, {}
        for workload in WORKLOADS:
            points = []
            for size in profile['point_sizes'][workload]:
                cpu_unit, rate_unit = 10**columns[0][point_index], 10**columns[6][point_index]
                cpu, residual = [columns[1][point_index]], [columns[7][point_index]]
                for kept in range(1, 5):
                    cpu.append(cpu[-1] + columns[1 + kept][point_index])
                    residual.append(residual[-1] + columns[7 + kept][point_index])
                predictor = profile['rate_predictors'][point_index] * (10**12 if precise else 100)
                rate = [predictor // (value * cpu_unit * rate_unit) + residual[index]
                        for index, value in enumerate(cpu)]
                keys = ('cpu_best3_ns', 'cpu_best5_ns', 'cpu_ns', 'cpu_best9_ns', 'mean_cpu_ns',
                        'gib_best3_per_second', 'gib_best5_per_second', 'gib_per_second',
                        'gib_best9_per_second', 'mean_gib_per_second')
                values = [value * cpu_unit / scale for value in cpu] + [value * rate_unit / scale for value in rate]
                points.append({'bytes': size, **dict(zip(keys, values))})
                point_index += 1
            workloads[workload] = points
        algorithms[name] = workloads
    return {**{key: value for key, value in profile.items()
               if key not in ('sample_encoding', 'point_sizes', 'rate_predictors')}, 'algorithms': algorithms}


def pack_profile(profile, *, precise=False):
    if profile['aggregation']['kept'] != 7:
        raise ValueError('sample encoding requires the best-seven primary mean')
    first = next(iter(profile['algorithms'].values()))
    sizes = {workload: [point['bytes'] for point in first[workload]] for workload in WORKLOADS}
    # CPU and byte rates are strongly related. Integer reciprocal predictors
    # make the remaining rate residuals small; the residuals preserve the actual
    # independently aggregated throughput rather than deriving it from CPU means.
    predictors = [round(statistics.median(workloads[workload][index]['cpu_best3_ns']
        * workloads[workload][index]['gib_best3_per_second'] for workloads in profile['algorithms'].values()) * 1000000)
        for workload in WORKLOADS for index in range(len(sizes[workload]))]
    algorithms = {}
    for name, workloads in profile['algorithms'].items():
        columns = [[] for _ in range(12)]
        point_index = 0
        for workload in WORKLOADS:
            if [p['bytes'] for p in workloads[workload]] != sizes[workload]:
                raise ValueError('packed algorithms require matched lengths')
            for point in workloads[workload]:
                keys = ('cpu_best3_ns', 'cpu_best5_ns', 'cpu_ns', 'cpu_best9_ns', 'mean_cpu_ns',
                        'gib_best3_per_second', 'gib_best5_per_second', 'gib_per_second',
                        'gib_best9_per_second', 'mean_gib_per_second')
                values = [point[key] for key in keys]
                if not all(math.isfinite(v) and v > 0 for v in values):
                    raise ValueError('invalid sample mean')
                # Each metric shares a decimal unit across its five means. The
                # largest mean sets at most five significant digits, capped at
                # four decimal places in v3. V4 preserves the complete CSV's
                # nine decimals for strict win counting in comparison tables.
                cpu_exponent = 0 if precise else max(0, math.floor(math.log10(values[4])))
                rate_exponent = 0 if precise else max(0, math.floor(math.log10(values[5])))
                if max(cpu_exponent, rate_exponent) > 12:
                    raise ValueError('sample mean exceeds display range')
                cpu_unit, rate_unit = 10**cpu_exponent, 10**rate_exponent
                scale = 10**9 if precise else SCALE
                integers = [round(value * scale / (cpu_unit if index < 5 else rate_unit))
                            for index, value in enumerate(values)]
                if not 0 < integers[0] <= integers[1] <= integers[2] <= integers[3] <= integers[4]:
                    raise ValueError('sample means are not ordered')
                if not integers[5] >= integers[6] >= integers[7] >= integers[8] >= integers[9] > 0:
                    raise ValueError('rate means are not ordered')
                residuals = [integers[5 + index] - predictors[point_index] * (10**12 if precise else 100)
                             // (integers[index] * cpu_unit * rate_unit) for index in range(5)]
                row = [cpu_exponent, integers[0], *(integers[i] - integers[i - 1] for i in range(1, 5)), rate_exponent,
                       residuals[0], *(residuals[i] - residuals[i - 1] for i in range(1, 5))]
                point_index += 1
                for column, value in zip(columns, row):
                    column.append(value)
        encoded = bytearray()
        # Group small adjacent-mean gaps and rate residuals for gzip. CPU bases
        # use signed deltas across lengths; rate columns use signed residuals.
        for index, column in enumerate(columns):
            previous = 0
            for value in column:
                if index == 1:
                    delta = value - previous
                    previous = value
                    value = delta * 2 if delta >= 0 else -delta * 2 - 1
                elif index >= 7:
                    value = value * 2 if value >= 0 else -value * 2 - 1
                if value > 2**52 - 1:
                    raise ValueError('sample mean exceeds viewer integer range')
                while value >= 128:
                    encoded.append((value & 127) | 128)
                    value >>= 7
                encoded.append(value)
        algorithms[name] = base64.b64encode(encoded).decode('ascii')
    return {**profile, 'algorithms': algorithms, 'point_sizes': sizes,
            'rate_predictors': predictors,
            'sample_encoding': 'mean-best-3-5-7-9-all-v4' if precise else FORMAT}
