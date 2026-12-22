# Output-stationary matrix multiplication

Start with **2 × 2 signed INT8** matrices. Each processing element (PE) retains its own sum. Activations move one column east per clock, weights move one row south. The exercise fixes the earlier draft's dataflow choice and replaces start/done pulses with a stalled request/response interface.

## Draw the wavefront

PE (i,j) must accumulate A[i,k] × B[k,j] for every k. Inject A[i,k] into row i at time k+i. Inject B[k,j] into column j at time k+j. Each pair meets at **t = k+i+j**. An empty link carries a bubble, which contributes nothing. Adjacent PEs see the previous edge's outputs.

Predict the lower-right sum after each clock for A = [[1, −2], [3, 4]] and B = [[−5, 6], [7, −8]]. Then compare your active PE list and partial sums with `python3 -B tests/model.py --trace`.

| t | Active PEs, each with its k index |
|---|---|
| 0 | (0,0) k=0 |
| 1 | (0,0) k=1, (0,1) k=0, (1,0) k=0 |
| 2 | (0,1) k=1, (1,0) k=1, (1,1) k=0 |
| 3 | (1,1) k=1 |

The last product lands at t = 3N−3 for an N×N square product, which gives 3N−2 compute edges including the drain. For N=2 the output range is −32512…32768. Widen a signed product before accumulation. A 16-bit signed accumulator loses the largest positive result. Use a signed 24-bit accumulator in each PE, exact arithmetic and no saturation.

## Interface to implement

[The starter](rtl/array_2x2.sv) accepts one pair of packed matrices at a time. Each `matrix_a` and `matrix_b` is 32 bits. Entry (i,j) occupies the 8-bit field at offset 8×(2i+j). The corresponding 24-bit field of `matrix_c[95:0]` starts at offset 24×(2i+j). Entry (0,0) is always least significant. Interpret each input field independently as signed.

Use a rising clock and synchronous active-high reset. Reset clears outstanding work, link validity and result validity. Capture only on `req_valid && req_ready` with reset low. The producer holds the pair stable until then and may change it immediately afterward. Allow at most eight idle wait cycles before acceptance. Hold `req_ready` low throughout computation and response, including the transfer edge.

For a request accepted at E, t=0 is E+1 and t=3 is E+4. Assert `resp_valid` with the final matrix just after E+4, independent of `resp_ready`. Hold the complete matrix and valid until a rising edge with both high and reset low. Transfer is possible from E+5. Reset aborts computation or a stalled response.

## Evidence for each size

1. **2×2** — Run the independent matrix product and forwarding models. Sketch registers and valid propagation. Implement your first array by hand. Test all 144 transactions including basis matrices, extrema, identity, zero, asymmetric and seeded inputs. Deliberately remove an input delay in a copy. Check that an off-diagonal output fails.
2. **4×4** — Predict ten compute edges. The Python tests already check 23 products and the exact active PE sets. Parameterize only after the smaller implementation passes. Adapt the port widths, vector writer and bench together before making RTL claims at the larger size.
3. **8×8** — Predict 22 compute edges. The software check repeats the same schedule test. Before adding overlap or tiling, measure completed matrices per clock, fill/drain cost, MAC utilization, registers and critical path under one set of constraints. Keep simulated, synthesized and routed metrics separate.

The 2×2 external bench checks the final matrix and its timing. Observing the internal forwarding paths requires waveform inspection or added per-PE assertions. An externally equivalent combinational multiplier with delay registers would also satisfy those external checks.
