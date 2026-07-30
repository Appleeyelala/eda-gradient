// Benchmark "g008_c01_m1" written by ABC on Thu Jul 30 18:03:43 2026

module g008_c01_m1 ( 
    pi0, pi1, pi2, pi3, pi4, pi5, pi6,
    y  );
  input  pi0, pi1, pi2, pi3, pi4, pi5, pi6;
  output y;
  wire new_n9, new_n10, new_n11, new_n12;
  NOR2x1_ASAP7_75t_R  g0(.A(pi5), .B(pi6), .Y(new_n9));
  AND2x2_ASAP7_75t_R  g1(.A(new_n9), .B(pi4), .Y(new_n10));
  AND2x2_ASAP7_75t_R  g2(.A(new_n10), .B(pi3), .Y(new_n11));
  NAND2x1_ASAP7_75t_R g3(.A(pi2), .B(new_n11), .Y(new_n12));
  OA21x2_ASAP7_75t_R  g4(.A1(new_n12), .A2(pi1), .B(pi0), .Y(y));
endmodule


