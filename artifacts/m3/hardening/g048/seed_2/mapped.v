// Benchmark "g048_c04_m1" written by ABC on Thu Jul 30 18:03:52 2026

module g048_c04_m1 ( 
    pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7,
    y  );
  input  pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7;
  output y;
  wire new_n10, new_n11, new_n12, new_n13, new_n14, new_n15;
  INVx1_ASAP7_75t_R   g0(.A(pi0), .Y(new_n10));
  NAND2x1_ASAP7_75t_R g1(.A(pi2), .B(pi3), .Y(new_n11));
  OA21x2_ASAP7_75t_R  g2(.A1(new_n11), .A2(pi1), .B(pi0), .Y(new_n12));
  NOR2x1_ASAP7_75t_R  g3(.A(pi6), .B(pi7), .Y(new_n13));
  NAND2x1_ASAP7_75t_R g4(.A(pi5), .B(new_n13), .Y(new_n14));
  NOR2x1_ASAP7_75t_R  g5(.A(pi4), .B(new_n14), .Y(new_n15));
  AO21x1_ASAP7_75t_R  g6(.A1(new_n15), .A2(new_n10), .B(new_n12), .Y(y));
endmodule


