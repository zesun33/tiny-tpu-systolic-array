# tiny-tpu-systolic-array

<!-- BEGIN GENERATED PROJECT GUIDE -->

## Purpose and first steps

Trace signed matrix products through a 2×2 systolic array.

**Who it is for:** Hardware learners studying matrix-multiplication dataflow and PE timing.

**First task:** Trace operand skew by hand and run the 2×2 model.

**What to expect:** A 144-transaction exercise with independent larger software comparisons.

**Current scope:** The software model and learner bench cover signed operands and output validity. The hardware implementation is open.

**Start here:** [Systolic dataflow proposal](ARCHITECTURE.md).

**Related projects:** [cim-bit-serial-pe](https://github.com/zesun33/cim-bit-serial-pe), [cuda-gemm-optimization](https://github.com/zesun33/cuda-gemm-optimization).

[Choose another project](https://github.com/zesun33/personal-projects/blob/main/GETTING_STARTED.md).
<!-- END GENERATED PROJECT GUIDE -->

## Draw a signed 2×2 matrix product

Read the [wavefront and timing contract](ARCHITECTURE.md). Predict when the last product reaches the lower-right PE, then inspect the per-clock partial sums. The [software tests](tests/model.py) compare direct matrix multiplication against explicit nearest-neighbor forwarding.

```bash
python3 -B tests/model.py --trace
./scripts/verify.sh
```

Python 3.9+ is enough for 144 small products and 23 each at 4×4 and 8×8. Missing skew, an early drain, transposition and a narrow accumulator must each change an expected result.

## Write and check your first implementation

Place [hw-ml-tutorials](https://github.com/zesun33/hw-ml-tutorials) next to this repository for the shared SystemVerilog testbench. Run from this directory using Bash and Podman, or set `CONTAINER_RUNTIME=docker`. For a different checkout path, set `TUTORIALS_DIR` for the first command and adjust the runner path below. Set `ARRAY_DIR` to this repository's absolute path when calling the runner directly from a non-sibling checkout.

```bash
./scripts/verify.sh --bench
../hw-ml-tutorials/scripts/lab.sh array --rtl
```

`--bench` validates the monitor with a file-driven replay and injected faults, independently of your design. `--rtl` compiles your starter under `rtl/` and fails with `STUDENT_RTL_PENDING` until you replace the marker with your own implementation. Run it again after each change. Inspect the first mismatching transaction in the saved log and waveform under `work/`. The [course instructions](https://github.com/zesun33/hw-ml-tutorials/tree/main/courses/university-asic) explain how to keep manual and agent-assisted experiments separate.

The models and testbench are teaching tools. Your RTL, synthesis, layout and physical measurements remain open.
