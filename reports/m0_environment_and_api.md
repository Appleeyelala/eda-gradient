# M0 Environment and API Verification

Verified on 2026-07-30 in `/data/wushangge/eda-gradient-repro` (also exposed through the workspace symlink).

## Tool checkouts

| Tool | Path | Commit | Executable / smoke result |
|---|---|---|---|
| Berkeley ABC | `artifacts/abc/build-src` | `e76768b9d34f9dc67cb6608efecd55db271ff849` | `artifacts/abc/build-src/abc`; source build and M0 read/map/CEC passed |
| mockturtle | `repos/mockturtle` | `25beb0e294e4613bb9fe62319b91d9f2ab764e88` | M0 program compiled against headers; `emap`, cut enumeration, mapped writer passed |

The mockturtle checkout was clean after M0. ABC was staged as a source-build artifact rather than a normal Git worktree; its recorded clone state is in `logs/abc/clone/repository-state.txt` and `.gitcommit` exists in the build tree. ABC has no root license file in this checkout. mockturtle has a root MIT license.

Compiler/tool versions: GCC/G++ 11.4.0, CMake 3.28.0-rc5, Python 3.11.5. M0 runs on CPU and requests no GPU.

## Library

The available libraries inspected in mockturtle are `asap7.genlib`, `mcnc.genlib`, `multioutput.genlib`, and `sky130.genlib`. M0 uses a mechanically copied subset of `repos/mockturtle/experiments/cell_libraries/asap7.genlib` at the commit above. The source file contains no separate license notice or upstream provenance statement. Consequently, the subset is treated only as a research test library under the repository context, and its areas are not claimed as production ASAP7 PPA.

ABC reads it with `read_library configs/m0_asap7_subset.genlib`. Mapped Verilog requires `read_verilog -m`; ordinary source Verilog uses `read_verilog`. `map -a`, `print_stats`, `print_gates`, and mapped BLIF emission were all exercised. CEC uses `-n` because canonical AIG ports are named `piN/poN` while source ports have semantic names.

## Verified mockturtle APIs

| Purpose | Checkout API / location | M0 use |
|---|---|---|
| AIG | `include/mockturtle/networks/aig.hpp`, `aig_network` | canonical fixed DAG construction |
| Cuts + truth tables | `algorithms/cut_enumeration.hpp`, `cut_enumeration<Ntk,true>` | 3-feasible cuts, limit 16, truth tables enabled |
| GENLIB parsing | `io/genlib_reader.hpp`, Lorina `read_genlib` | same subset as ABC |
| Cell classification | `utils/tech_library.hpp`, `tech_library<3, np_configurations>` | validates that a supergate class exists |
| Technology mapping | `algorithms/emap.hpp`, `emap<3>` | independent mature-mapper area baseline |
| Mapped serialization | `io/write_verilog.hpp`, `write_verilog_with_cell` | cell-aware mapped Verilog |
| MFFC | `algorithms/detail/resub_utils.hpp`, `node_mffc_inside` | located only; not used in M0 |
| Node substitution | network `substitute_node` APIs and resubstitution algorithms | located only; not used in M0 |

`examples/cut_enumeration.cpp` and `test/algorithms/emap.cpp` confirm the cut and mapping call patterns in this exact checkout. The initial attempt to parse the small source files with Lorina failed despite two syntax adjustments; the full failure logs are retained in Slurm jobs 31005-31007. M0 therefore builds the six canonical AIGs directly with mockturtle APIs. The original Verilog remains the independent specification and every generated result is checked against it with ABC CEC.

