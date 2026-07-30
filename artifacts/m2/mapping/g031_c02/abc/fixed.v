// Benchmark "/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g031_c02/aiger/g031_c02" written by ABC on Thu Jul 30 16:28:07 2026

module \/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g031_c02/aiger/g031_c02  ( 
    pi0, pi1, pi2, pi3, pi4,
    po0  );
  input  pi0, pi1, pi2, pi3, pi4;
  output po0;
  wire new_n7, new_n8, new_n9, new_n10;
  INVx1_ASAP7_75t_R   g0(.A(pi0), .Y(new_n7));
  INVx1_ASAP7_75t_R   g1(.A(pi4), .Y(new_n8));
  AO21x1_ASAP7_75t_R  g2(.A1(pi1), .A2(pi2), .B(new_n7), .Y(new_n9));
  OA21x2_ASAP7_75t_R  g3(.A1(new_n7), .A2(pi3), .B(new_n9), .Y(new_n10));
  OA21x2_ASAP7_75t_R  g4(.A1(new_n7), .A2(new_n8), .B(new_n10), .Y(po0));
endmodule


