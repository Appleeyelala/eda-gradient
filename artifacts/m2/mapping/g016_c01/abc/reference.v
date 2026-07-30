// Benchmark "/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g016_c01/aiger/g016_c01" written by ABC on Thu Jul 30 16:28:00 2026

module \/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g016_c01/aiger/g016_c01  ( 
    pi0, pi1, pi2, pi3, pi4,
    po0  );
  input  pi0, pi1, pi2, pi3, pi4;
  output po0;
  wire new_n7, new_n8, new_n9;
  INVx1_ASAP7_75t_R   g0(.A(pi1), .Y(new_n7));
  NAND2x1_ASAP7_75t_R g1(.A(pi2), .B(new_n7), .Y(new_n8));
  OR2x4_ASAP7_75t_R   g2(.A(pi3), .B(pi4), .Y(new_n9));
  OA21x2_ASAP7_75t_R  g3(.A1(new_n8), .A2(new_n9), .B(pi0), .Y(po0));
endmodule


