// Benchmark "/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g012_c01/aiger/g012_c01" written by ABC on Thu Jul 30 16:27:58 2026

module \/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g012_c01/aiger/g012_c01  ( 
    pi0, pi1, pi2, pi3, pi4, pi5,
    po0  );
  input  pi0, pi1, pi2, pi3, pi4, pi5;
  output po0;
  wire new_n8, new_n9, new_n10, new_n11;
  OR2x4_ASAP7_75t_R   g0(.A(pi1), .B(pi2), .Y(new_n8));
  INVx1_ASAP7_75t_R   g1(.A(pi3), .Y(new_n9));
  AND2x2_ASAP7_75t_R  g2(.A(new_n9), .B(pi4), .Y(new_n10));
  NAND2x1_ASAP7_75t_R g3(.A(pi5), .B(new_n10), .Y(new_n11));
  OA21x2_ASAP7_75t_R  g4(.A1(new_n11), .A2(new_n8), .B(pi0), .Y(po0));
endmodule


