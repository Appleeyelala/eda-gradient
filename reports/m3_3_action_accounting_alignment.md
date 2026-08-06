# M3.3 Mapping Action and Cost Accounting Alignment

## 1. Confirmed consistent

The M1 action graph and M0 match records use the same match IDs, cut leaves, truth tables, cell areas, input phases, and explicit INV area for the selected `g001_c00`/`g001_c01` actions. M1 soft-to-hard equality remains at floating-point precision. The corrected M0 DP now agrees with M1 for both counterexample topologies: `g001_c00=0.31`, `g001_c01=0.35`.

## 2. Confirmed inconsistent

The original M0 artifact selected `g001_c00:m28 + INV` through an unsorted opposite-phase list, producing 0.36. M1 selected `g001_c00:m34 + INV`, producing 0.31. The bug is in `scripts/m0_hard_dp.py`: `direct[1-p][0]` was read before the opposite phase list was sorted. The fix sorts both phase lists before constructing cross-phase INV actions. ABC fixed area remains a separate measurement: mapping the emitted M1 behavioral netlist for c00 yields mapped cells/area 0.36, while M1 action accounting is 0.31.

## 3. Minimal counterexample

`g001_c00` and `g001_c01` are strict-CEC-equivalent tree-like topologies. In c00, M0 previously used a two-level NOR/AND chain (0.36), while M1 used the three-input AO21 match `m34` covering internal nodes 8 and 9, plus one INV: `0.09 + 0.04 + 0.09 = 0.22` for the root action and child action, total `0.31`. After fixing M0 phase ordering, both M0 and M1 select the same action family and report 0.31. ABC remapping still reports 0.36 because it chooses a different mapped cell cover, which is a backend mapping convention rather than a differentiable-action discrepancy.

## 4. Follow-up

The first required follow-up is to regenerate M0 artifacts with the phase-order fix and compare emitted M1 netlist cell statistics against the action trace. Cross-topology cost calibration should not proceed until corrected M0, M1 action accounting, and ABC backend area are explicitly kept as separate fields. No M1 loss or selector was changed.

M0 represents the output INV as a separate wrapper action, while M1 folds it into `local_area`; both charge `0.04`. This is a schema representation difference, not a missing INV charge.

Slurm job `31964` completed successfully in six seconds. It regenerated both traces and ran 72 tests across M0 through M3.3. The deliberately inequivalent CEC fixture remained rejected. Logs are stored at `logs/m3_3/slurm-31964.{out,err}`.
