// Benchmark "/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g014_c03/aiger/g014_c03" written by ABC on Thu Jul 30 16:27:59 2026

module \/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g014_c03/aiger/g014_c03  ( 
    pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7,
    po0  );
  input  pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7;
  output po0;
  wire new_n10, new_n11, new_n12, new_n13, new_n14, new_n15;
  NAND2x1_ASAP7_75t_R g0(.A(pi5), .B(pi6), .Y(new_n10));
  OR2x4_ASAP7_75t_R   g1(.A(pi7), .B(new_n10), .Y(new_n11));
  INVx1_ASAP7_75t_R   g2(.A(pi2), .Y(new_n12));
  AND2x2_ASAP7_75t_R  g3(.A(new_n12), .B(pi1), .Y(new_n13));
  AND2x2_ASAP7_75t_R  g4(.A(pi3), .B(pi4), .Y(new_n14));
  NAND2x1_ASAP7_75t_R g5(.A(new_n14), .B(new_n13), .Y(new_n15));
  OA21x2_ASAP7_75t_R  g6(.A1(new_n15), .A2(new_n11), .B(pi0), .Y(po0));
endmodule


