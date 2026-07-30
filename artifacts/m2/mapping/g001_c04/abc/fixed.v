// Benchmark "/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g001_c04/aiger/g001_c04" written by ABC on Thu Jul 30 16:27:53 2026

module \/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g001_c04/aiger/g001_c04  ( 
    pi0, pi1, pi2, pi3, pi4,
    po0  );
  input  pi0, pi1, pi2, pi3, pi4;
  output po0;
  wire new_n7, new_n8, new_n9;
  INVx1_ASAP7_75t_R   g0(.A(pi0), .Y(new_n7));
  NAND2x1_ASAP7_75t_R g1(.A(pi3), .B(pi4), .Y(new_n8));
  OA21x2_ASAP7_75t_R  g2(.A1(new_n8), .A2(pi2), .B(new_n7), .Y(new_n9));
  AO21x1_ASAP7_75t_R  g3(.A1(new_n7), .A2(pi1), .B(new_n9), .Y(po0));
endmodule


