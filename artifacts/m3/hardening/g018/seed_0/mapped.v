// Benchmark "g018_c05_m1" written by ABC on Thu Jul 30 18:03:39 2026

module g018_c05_m1 ( 
    pi0, pi1, pi2, pi3, pi4, pi5, pi6,
    y  );
  input  pi0, pi1, pi2, pi3, pi4, pi5, pi6;
  output y;
  wire new_n9, new_n10, new_n11, new_n12;
  AND2x2_ASAP7_75t_R  g0(.A(pi1), .B(pi2), .Y(new_n9));
  NAND2x1_ASAP7_75t_R g1(.A(pi3), .B(new_n9), .Y(new_n10));
  OR2x4_ASAP7_75t_R   g2(.A(pi4), .B(new_n10), .Y(new_n11));
  OA21x2_ASAP7_75t_R  g3(.A1(new_n11), .A2(pi5), .B(pi0), .Y(new_n12));
  AO21x1_ASAP7_75t_R  g4(.A1(pi0), .A2(pi6), .B(new_n12), .Y(y));
endmodule


