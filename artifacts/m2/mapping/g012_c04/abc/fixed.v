// Benchmark "/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g012_c04/aiger/g012_c04" written by ABC on Thu Jul 30 16:27:58 2026

module \/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g012_c04/aiger/g012_c04  ( 
    pi0, pi1, pi2, pi3, pi4, pi5,
    po0  );
  input  pi0, pi1, pi2, pi3, pi4, pi5;
  output po0;
  wire new_n8, new_n9, new_n10;
  NAND2x1_ASAP7_75t_R g0(.A(pi4), .B(pi5), .Y(new_n8));
  OR2x4_ASAP7_75t_R   g1(.A(pi3), .B(new_n8), .Y(new_n9));
  OA21x2_ASAP7_75t_R  g2(.A1(new_n9), .A2(pi2), .B(pi0), .Y(new_n10));
  AO21x1_ASAP7_75t_R  g3(.A1(pi0), .A2(pi1), .B(new_n10), .Y(po0));
endmodule


