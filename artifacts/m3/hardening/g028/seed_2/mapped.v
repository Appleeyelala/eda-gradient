// Benchmark "g028_c00_m1" written by ABC on Thu Jul 30 18:03:50 2026

module g028_c00_m1 ( 
    pi0, pi1, pi2, pi3, pi4, pi5, pi6,
    y  );
  input  pi0, pi1, pi2, pi3, pi4, pi5, pi6;
  output y;
  wire new_n9, new_n10, new_n11, new_n12, new_n13;
  INVx1_ASAP7_75t_R   g0(.A(pi1), .Y(new_n9));
  AND2x2_ASAP7_75t_R  g1(.A(new_n9), .B(pi2), .Y(new_n10));
  AND2x2_ASAP7_75t_R  g2(.A(new_n10), .B(pi3), .Y(new_n11));
  NAND2x1_ASAP7_75t_R g3(.A(pi4), .B(new_n11), .Y(new_n12));
  NOR2x1_ASAP7_75t_R  g4(.A(pi5), .B(new_n12), .Y(new_n13));
  AO21x1_ASAP7_75t_R  g5(.A1(new_n13), .A2(pi6), .B(pi0), .Y(y));
endmodule


