# tiny-tpu-systolic-array

<!-- BEGIN GENERATED PROJECT GUIDE -->

## Signed INT8 systolic array

Model signed matrix multiplication with nearest-neighbor forwarding and output-stationary accumulation.

The timing model checks skew and drain behavior against direct multiplication and detects four injected faults.

The software models agree on 144 products at 2×2 and 23 each at 4×4 and 8×8. The SystemVerilog monitor runs on replayed vectors. RTL implementation remains open.

[Wavefront timing and interface](ARCHITECTURE.md)

Run `python3 -B tests/model.py --trace` to inspect operand movement and partial sums by clock.

**Related projects:** [cim-bit-serial-pe](https://github.com/zesun33/cim-bit-serial-pe), [cuda-gemm-optimization](https://github.com/zesun33/cuda-gemm-optimization).

[Choose another project](https://github.com/zesun33/personal-projects/blob/main/GETTING_STARTED.md).
<!-- END GENERATED PROJECT GUIDE -->

## Wavefront timing

The [cycle contract](ARCHITECTURE.md) specifies when each operand pair meets. A direct matrix multiplication checks the [forwarding model](tests/model.py) independently. The 2×2 array needs four compute edges, including the final drain.

```bash
python3 -B tests/model.py --trace
./scripts/verify.sh
```

Python 3.9+ is enough for 144 small products and 23 each at 4×4 and 8×8. Missing skew, an early drain, transposition and a narrow accumulator must each change an expected result.

## Verify the transaction interface

Place [hw-ml-tutorials](https://github.com/zesun33/hw-ml-tutorials) next to this repository for the shared SystemVerilog testbench. Run from this directory using Bash and Podman, or set `CONTAINER_RUNTIME=docker`. For a different checkout path, set `TUTORIALS_DIR` for the first command and adjust the runner path below. Set `ARRAY_DIR` to this repository's absolute path when calling the runner directly from a non-sibling checkout.

```bash
./scripts/verify.sh --bench
```

The monitor replays known transactions and rejects injected faults. The files in `rtl/` define ports and intentionally stop at `STUDENT_RTL_PENDING` until functional RTL is supplied. The [implementation workflow](https://github.com/zesun33/hw-ml-tutorials/tree/main/courses/university-asic) uses the same vectors for independent implementations.

After implementing the datapath, run the corresponding RTL check and inspect the simulation log and waveform under `work/`.

```bash
../hw-ml-tutorials/scripts/lab.sh array --rtl
```
