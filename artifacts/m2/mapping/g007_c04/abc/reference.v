// Benchmark "/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g007_c04/aiger/g007_c04" written by ABC on Thu Jul 30 16:27:56 2026

module \/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g007_c04/aiger/g007_c04  ( 
    pi0, pi1, pi2, pi3, pi4, pi5,
    po0  );
  input  pi0, pi1, pi2, pi3, pi4, pi5;
  output po0;
  wire new_n8, new_n9, new_n10, new_n11, new_n12;
  INVx1_ASAP7_75t_R   g0(.A(pi0), .Y(new_n8));
  NAND2x1_ASAP7_75t_R g1(.A(pi1), .B(pi2), .Y(new_n9));
  INVx1_ASAP7_75t_R   g2(.A(pi3), .Y(new_n10));
  AND2x2_ASAP7_75t_R  g3(.A(new_n10), .B(pi4), .Y(new_n11));
  NAND2x1_ASAP7_75t_R g4(.A(pi5), .B(new_n11), .Y(new_n12));
  OA21x2_ASAP7_75t_R  g5(.A1(new_n12), .A2(new_n9), .B(new_n8), .Y(po0));
endmodule


