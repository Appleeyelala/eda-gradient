// Benchmark "/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g044_c05/aiger/g044_c05" written by ABC on Thu Jul 30 16:28:13 2026

module \/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g044_c05/aiger/g044_c05  ( 
    pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7,
    po0  );
  input  pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7;
  output po0;
  wire new_n10, new_n11, new_n12, new_n13, new_n14, new_n15, new_n16;
  INVx1_ASAP7_75t_R   g0(.A(pi0), .Y(new_n10));
  INVx1_ASAP7_75t_R   g1(.A(pi2), .Y(new_n11));
  NAND2x1_ASAP7_75t_R g2(.A(pi3), .B(new_n11), .Y(new_n12));
  OA21x2_ASAP7_75t_R  g3(.A1(new_n12), .A2(pi1), .B(pi0), .Y(new_n13));
  AND2x2_ASAP7_75t_R  g4(.A(pi4), .B(pi5), .Y(new_n14));
  AND2x2_ASAP7_75t_R  g5(.A(pi6), .B(pi7), .Y(new_n15));
  AND2x2_ASAP7_75t_R  g6(.A(new_n14), .B(new_n15), .Y(new_n16));
  AO21x1_ASAP7_75t_R  g7(.A1(new_n10), .A2(new_n16), .B(new_n13), .Y(po0));
endmodule


