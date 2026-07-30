// Benchmark "/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g012_c03/aiger/g012_c03" written by ABC on Thu Jul 30 16:27:58 2026

module \/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g012_c03/aiger/g012_c03  ( 
    pi0, pi1, pi2, pi3, pi4, pi5,
    po0  );
  input  pi0, pi1, pi2, pi3, pi4, pi5;
  output po0;
  wire new_n8, new_n9, new_n10, new_n11, new_n12;
  NAND2x1_ASAP7_75t_R g0(.A(pi0), .B(pi3), .Y(new_n8));
  INVx1_ASAP7_75t_R   g1(.A(pi0), .Y(new_n9));
  AO21x1_ASAP7_75t_R  g2(.A1(pi4), .A2(pi5), .B(new_n9), .Y(new_n10));
  NAND2x1_ASAP7_75t_R g3(.A(new_n8), .B(new_n10), .Y(new_n11));
  AO21x1_ASAP7_75t_R  g4(.A1(pi0), .A2(pi2), .B(new_n11), .Y(new_n12));
  AO21x1_ASAP7_75t_R  g5(.A1(pi0), .A2(pi1), .B(new_n12), .Y(po0));
endmodule


