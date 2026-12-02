# Integer-Exact Packed Solver Benchmark - Round 3 (v0.3)

Day 3 of our 20-round daily benchmark series comparing standard `float64` stencil solvers against our **integer-exact solver** (0 conservation drift), backed by a machine-checked **Lean 4 proof (0 sorry)**.

## Measured Results (Round 3 vs. Round 2 & Float64 - Single CPU Core, Pure Python Stdlib)

| Benchmark Case | Float64 | Round 2 (v0.2) | Round 3 (v0.3) | R3 vs. R2 | R3 vs. Float64 | Int64 Drift |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| **1D Thermal Pipe (100k steps)** | 349.3 ms | 110.7 ms | **77.8 ms** | **1.42x** | **4.49x** | **0 (exact)** |
| **2D Chip Heat Grid (2.5k steps)** | 237.7 ms | 56.2 ms | **47.2 ms** | **1.19x** | **5.04x** | **0 (exact)** |

## What Changed in Round 3 (v0.3)
1. **Zero-Inner-Loop Local Register Chain (`LOAD_FAST`):** Unrolls all 32 radial transitions (1D) and 16 row/column transitions (2D) directly into CPython local function registers (`c0..c32`), eliminating loop bytecode overhead.
2. **Exact Conservation & Symmetry Preserved:** Keeps 3.94x (1D) and 3.77x (2D) state memory reduction with strictly 0 LSB drift.

## Quick Start (Zero External Dependencies)
- Run Round 3 vs. Round 2 vs. Float64: `python3 benchmarks_r3.py`
- Verify Lean 4 proof (0 sorry): `lean ConservationProof.lean`
