// Benchmark "g034_c00_m1" written by ABC on Thu Jul 30 18:03:51 2026

module g034_c00_m1 ( 
    pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7,
    y  );
  input  pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7;
  output y;
  wire new_n10, new_n11, new_n12, new_n13, new_n14, new_n15;
  INVx1_ASAP7_75t_R   g0(.A(pi7), .Y(new_n10));
  AND2x2_ASAP7_75t_R  g1(.A(pi1), .B(pi2), .Y(new_n11));
  AND2x2_ASAP7_75t_R  g2(.A(new_n11), .B(pi3), .Y(new_n12));
  AND2x2_ASAP7_75t_R  g3(.A(new_n12), .B(pi4), .Y(new_n13));
  AND2x2_ASAP7_75t_R  g4(.A(new_n13), .B(pi5), .Y(new_n14));
  AND2x2_ASAP7_75t_R  g5(.A(new_n14), .B(pi6), .Y(new_n15));
  AO21x1_ASAP7_75t_R  g6(.A1(new_n15), .A2(new_n10), .B(pi0), .Y(y));
endmodule


