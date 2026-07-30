// Benchmark "g047_c00_m1" written by ABC on Thu Jul 30 18:04:02 2026

module g047_c00_m1 ( 
    pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7,
    y  );
  input  pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7;
  output y;
  wire new_n10, new_n11, new_n12, new_n13, new_n14, new_n15, new_n16;
  NOR2x1_ASAP7_75t_R  g0(.A(pi1), .B(pi2), .Y(new_n10));
  AND2x2_ASAP7_75t_R  g1(.A(new_n10), .B(pi3), .Y(new_n11));
  NOR2x1_ASAP7_75t_R  g2(.A(pi0), .B(new_n11), .Y(new_n12));
  INVx1_ASAP7_75t_R   g3(.A(pi5), .Y(new_n13));
  AND2x2_ASAP7_75t_R  g4(.A(new_n13), .B(pi4), .Y(new_n14));
  NAND2x1_ASAP7_75t_R g5(.A(pi6), .B(new_n14), .Y(new_n15));
  NOR2x1_ASAP7_75t_R  g6(.A(pi7), .B(new_n15), .Y(new_n16));
  AO21x1_ASAP7_75t_R  g7(.A1(new_n16), .A2(pi0), .B(new_n12), .Y(y));
endmodule


