// Benchmark "g044_c02_m1" written by ABC on Thu Jul 30 18:03:42 2026

module g044_c02_m1 ( 
    pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7,
    y  );
  input  pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7;
  output y;
  wire new_n10, new_n11, new_n12, new_n13, new_n14, new_n15, new_n16;
  INVx1_ASAP7_75t_R   g0(.A(pi0), .Y(new_n10));
  AND2x2_ASAP7_75t_R  g1(.A(pi4), .B(pi5), .Y(new_n11));
  AND2x2_ASAP7_75t_R  g2(.A(pi6), .B(pi7), .Y(new_n12));
  AND2x2_ASAP7_75t_R  g3(.A(new_n11), .B(new_n12), .Y(new_n13));
  INVx1_ASAP7_75t_R   g4(.A(pi3), .Y(new_n14));
  OR2x4_ASAP7_75t_R   g5(.A(pi1), .B(pi2), .Y(new_n15));
  OA21x2_ASAP7_75t_R  g6(.A1(new_n15), .A2(new_n14), .B(pi0), .Y(new_n16));
  AO21x1_ASAP7_75t_R  g7(.A1(new_n10), .A2(new_n13), .B(new_n16), .Y(y));
endmodule


