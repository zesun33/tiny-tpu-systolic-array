// Signed INT8 entries. Index row*2+column occupies the corresponding low-to-high field.
// Remove the pending marker when your first implementation is ready.
module array_2x2 (
    input  logic clk, reset,
    input  logic req_valid,
    output logic req_ready,
    input  logic [31:0] matrix_a, matrix_b,
    output logic resp_valid,
    input  logic resp_ready,
    output logic [95:0] matrix_c
);
    initial $fatal(1, "STUDENT_RTL_PENDING");
endmodule
