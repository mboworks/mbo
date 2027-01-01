# Lane-specific experiments

Implementation, quality records, measurements and conclusions:
[per-lane study](../lane_hybrids_20261231/README.md).

| Experiment                 | Change                                                                                 | Hash identity            |
| -------------------------- | -------------------------------------------------------------------------------------- | ------------------------ |
| Constant placement by lane | Read the existing external secret table in the last one, two, three or all bulk lanes. | Preserve Next6 or Tembo5 |
| One different bulk lane    | Replace the last bulk lane's MUM update with an add/rotate/XOR update.                 | New experimental ID      |
| Two different bulk lanes   | Replace the last two bulk-lane MUM updates with the same recurrence family.            | New experimental ID      |

- The earlier whole-backend placements remain in [CONSTANT_LOADS.md](CONSTANT_LOADS.md).
  The per-lane study adds eight output-preserving masks across FamboNext6 and lean-short Tembo5,
  with separate literal clone controls and the original entry points measured together.
- Three add/rotate/XOR recurrence families replace the last one or two lanes in each kernel:
  twelve new-value experiments. Both input words, the selected secret and prior lane state remain
  inputs. Seed preparation, leading-lane length treatment, reduction, tails and finalization retain
  their existing behavior.
- All twelve new-value experiments fail actual-source qualification. Ten fail focused checks;
  the two Tembo C variants each reach the full battery and fail Sparse, scoring 182/188. None
  becomes a finalist or inherits its baseline's PASS metadata.
- Constant-placement and clone controls preserve their family's outputs. The retained probes
  check 787,008 inputs per implementation and configuration; standalone checks use twenty representative
  tuples instead of rerunning the offline differential campaign.
- Measured executable assembly records actual load placement and scalar loop regions. Instruction
  counts describe static code; the timing comparisons retain dispatch, tails and clone layout costs.
- Every capture retains eleven randomized interleaved observations, with viewer choices for the
  average best 3/5/7/9 or all eleven. The
  [Fambo alias design](../fambo_tembo_layout_20261231/FAMBO_ALIASING.md) remains separate.
