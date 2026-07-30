// Benchmark "g004_c02_m1" written by ABC on Thu Jul 30 18:03:53 2026

module g004_c02_m1 ( 
    pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7,
    y  );
  input  pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7;
  output y;
  wire new_n10, new_n11, new_n12, new_n13, new_n14, new_n15, new_n16,
    new_n17;
  INVx1_ASAP7_75t_R   g0(.A(pi0), .Y(new_n10));
  INVx1_ASAP7_75t_R   g1(.A(pi4), .Y(new_n11));
  NOR2x1_ASAP7_75t_R  g2(.A(pi1), .B(pi2), .Y(new_n12));
  AO21x1_ASAP7_75t_R  g3(.A1(new_n12), .A2(pi3), .B(new_n10), .Y(new_n13));
  OA21x2_ASAP7_75t_R  g4(.A1(new_n10), .A2(new_n11), .B(new_n13), .Y(new_n14));
  NAND2x1_ASAP7_75t_R g5(.A(pi0), .B(pi5), .Y(new_n15));
  NAND2x1_ASAP7_75t_R g6(.A(new_n15), .B(new_n14), .Y(new_n16));
  AO21x1_ASAP7_75t_R  g7(.A1(pi0), .A2(pi6), .B(new_n16), .Y(new_n17));
  AO21x1_ASAP7_75t_R  g8(.A1(pi0), .A2(pi7), .B(new_n17), .Y(y));
endmodule


