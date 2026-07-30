// Benchmark "g024_c00_m1" written by ABC on Thu Jul 30 18:03:40 2026

module g024_c00_m1 ( 
    pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7,
    y  );
  input  pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7;
  output y;
  wire new_n10, new_n11, new_n12, new_n13, new_n14;
  OR2x4_ASAP7_75t_R   g0(.A(pi1), .B(pi2), .Y(new_n10));
  NOR2x1_ASAP7_75t_R  g1(.A(pi3), .B(new_n10), .Y(new_n11));
  AND2x2_ASAP7_75t_R  g2(.A(new_n11), .B(pi4), .Y(new_n12));
  AND2x2_ASAP7_75t_R  g3(.A(new_n12), .B(pi5), .Y(new_n13));
  AND2x2_ASAP7_75t_R  g4(.A(new_n13), .B(pi6), .Y(new_n14));
  AO21x1_ASAP7_75t_R  g5(.A1(new_n14), .A2(pi7), .B(pi0), .Y(y));
endmodule


