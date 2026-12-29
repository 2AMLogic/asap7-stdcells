// One instance of each signal-bearing RVT master. pin_access.sh checks the
// threshold variants against their routed RVT siblings. Every instance output
// reaches a port so that synthesis retains each pin in the routing fixture.
module pin_access(input a, b, c, clk, output q, scan_q);
  wire hi, lo, inv, inv2_y, inv4_y, buf_y, buf2_y, buf4_y, and_y, or_y;
  wire nand2_y, nand2x2_y, nand3_y, nor2_y, nor2x2_y, nor3_y;
  wire aoi21_y, aoi22_y, oai21_y, oai22_y, xor_y, xnor_y, latch_q;

  TIEHIx1_A7S_75t_R  u_hi    (.H(hi));
  TIELOx1_A7S_75t_R  u_lo    (.L(lo));
  INVx1_A7S_75t_R    u_inv   (.A(a), .Y(inv));
  INVx2_A7S_75t_R    u_inv2  (.A(inv), .Y(inv2_y));
  INVx4_A7S_75t_R    u_inv4  (.A(inv2_y), .Y(inv4_y));
  BUFx1_A7S_75t_R    u_buf   (.A(b), .Y(buf_y));
  BUFx2_A7S_75t_R    u_buf2  (.A(buf_y), .Y(buf2_y));
  BUFx4_A7S_75t_R    u_buf4  (.A(buf2_y), .Y(buf4_y));
  AND2x1_A7S_75t_R   u_and   (.A(hi), .B(inv4_y), .Y(and_y));
  OR2x1_A7S_75t_R    u_or    (.A(lo), .B(buf4_y), .Y(or_y));
  NAND2x1_A7S_75t_R  u_nand2 (.A(a), .B(c), .Y(nand2_y));
  NAND2x2_A7S_75t_R  u_nand2x2 (.A(nand2_y), .B(c), .Y(nand2x2_y));
  NAND3x1_A7S_75t_R  u_nand3 (.A(and_y), .B(or_y), .C(c), .Y(nand3_y));
  NOR2x1_A7S_75t_R   u_nor2  (.A(nand2x2_y), .B(nand3_y), .Y(nor2_y));
  NOR2x2_A7S_75t_R   u_nor2x2 (.A(nor2_y), .B(c), .Y(nor2x2_y));
  NOR3x1_A7S_75t_R   u_nor3  (.A(and_y), .B(or_y), .C(a), .Y(nor3_y));
  AOI21x1_A7S_75t_R  u_aoi21 (.A1(nor2x2_y), .A2(nor3_y), .B(c), .Y(aoi21_y));
  AOI22x1_A7S_75t_R  u_aoi22 (.A1(nand2x2_y), .A2(nand3_y), .B1(b), .B2(c), .Y(aoi22_y));
  OAI21x1_A7S_75t_R  u_oai21 (.A1(aoi21_y), .A2(aoi22_y), .B(b), .Y(oai21_y));
  OAI22x1_A7S_75t_R  u_oai22 (.A1(aoi21_y), .A2(aoi22_y), .B1(nor2x2_y), .B2(nor3_y), .Y(oai22_y));
  XOR2x1_A7S_75t_R   u_xor   (.A(oai21_y), .B(oai22_y), .Y(xor_y));
  XNOR2x1_A7S_75t_R  u_xnor  (.A(xor_y), .B(c), .Y(xnor_y));
  DHLx1_A7S_75t_R    u_latch (.CLK(clk), .D(xnor_y), .Q(latch_q));
  DFFHQNx1_A7S_75t_R u_flop  (.CLK(clk), .D(latch_q), .QN(q));
  SDFHQNx1_A7S_75t_R u_scan  (.CLK(clk), .D(xor_y), .SE(b), .SI(xnor_y), .QN(scan_q));
endmodule
