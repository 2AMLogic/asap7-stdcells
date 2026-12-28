// Scan counter testbench (issue #411): the scan netlist counter8_scan_mapped
// (sim/counter8.v mapped to cells 1-18 by sim/yosys_map_lib.sh, then its eight
// DFFHQNx1 registers replaced by SDFHQNx1 in one chain, integration/scan_replace.py)
// against the RTL counter8 and a reference model of the chain. Prints PASS/FAIL.
//  1. SE = 0: lock-step with the RTL over sim/counter8_tb.v's stimulus -- the scan
//     netlist still counts like counter8.
//  2. SE = 1: shift an 8-bit pattern in through si and out of so. Every stage
//     inverts (Q is QN), so `so` is checked against a reference chain mn[k+1] = ~mn[k]
//     every cycle, and the eight bits that come out must be the pattern again: eight
//     inversions on the way through cancel.
`timescale 1ns/1ps
module counter8_scan_tb;
    reg clk = 0, clr = 1, en = 0, se = 0, si = 0;
    wire [7:0] q_rtl, q_scan;
    wire so;
    reg [7:0] mn;            // reference chain: mn[k] is the QN of stage k
    reg [7:0] pat = 8'hA6;   // 1010_0110
    reg [7:0] got = 8'h00, q0;
    integer i, j, k, bad = 0;
    reg [31:0] lfsr = 32'hACE1_2468;
    counter8            rtl  (.clk(clk), .clr(clr), .en(en), .q(q_rtl));
    counter8_scan_mapped scan (.clk(clk), .clr(clr), .en(en), .q(q_scan), .si(si), .se(se), .so(so));
    always #5 clk = ~clk;
    always @(posedge clk) if (se) begin
        mn[0] <= ~si;
        for (k = 1; k < 8; k = k + 1) mn[k] <= ~mn[k-1];
    end
    task chk_so; begin
        if (so !== mn[7]) begin bad = bad + 1; if (bad < 5) $display("MISMATCH so=%b model=%b", so, mn[7]); end
    end endtask
    initial begin
        mn = 8'h00;
        // 1. functional: SE = 0, the counter8_tb stimulus
        repeat (2) @(negedge clk);
        for (i = 0; i < 1500; i = i + 1) begin
            lfsr = {lfsr[30:0], lfsr[31] ^ lfsr[21] ^ lfsr[1] ^ lfsr[0]};
            clr = (i < 2) || (lfsr[7:0] == 8'd3);
            en  = (i < 600) ? 1'b1 : lfsr[9];
            @(negedge clk);
            if (q_rtl !== q_scan) begin
                bad = bad + 1;
                if (bad < 5) $display("MISMATCH cycle %0d: rtl=%h scan=%h", i, q_rtl, q_scan);
            end
        end
        $display("SE=0: 1500 cycles, scan netlist %s the RTL", bad == 0 ? "equals" : "DIFFERS from");
        // 2. shift: eight flush cycles first (the chain starts from the counter's state,
        //    which the reference model does not know; after eight shifts the chain holds
        //    only what came in through si), then load the pattern LSB first, then read it out
        se = 1; clr = 0; en = 0; si = 0;
        repeat (8) @(negedge clk);
        for (j = 0; j < 8; j = j + 1) begin
            si = pat[j]; @(negedge clk); chk_so;
        end
        got[0] = so;                       // the first bit shifted in is at so once the load ends
        si = 1'b1;
        for (j = 1; j < 8; j = j + 1) begin
            @(negedge clk); chk_so;
            got[j] = so;
        end
        $display("SE=1: shifted in %b, read back %b", pat, got);
        if (got !== pat) begin bad = bad + 1; $display("MISMATCH: pattern not recovered"); end
        // 3. back to functional mode after the scan: the counter counts on from the shifted state
        se = 0; en = 1; clr = 0; si = 0;
        q0 = q_scan;
        @(negedge clk);
        if (q_scan !== q0 + 8'd1) begin bad = bad + 1; $display("MISMATCH: after shift q=%h -> %h, expected %h", q0, q_scan, q0 + 8'd1); end
        if (bad == 0) $display("SIM PASS: scan counter equals RTL at SE=0, pattern recovered through the chain");
        else          $display("SIM FAIL: %0d mismatches", bad);
        $finish;
    end
endmodule
