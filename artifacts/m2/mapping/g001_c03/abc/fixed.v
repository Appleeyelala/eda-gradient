// Benchmark "/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g001_c03/aiger/g001_c03" written by ABC on Thu Jul 30 16:27:53 2026

module \/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g001_c03/aiger/g001_c03  ( 
    pi0, pi1, pi2, pi3, pi4,
    po0  );
  input  pi0, pi1, pi2, pi3, pi4;
  output po0;
  wire new_n7, new_n8, new_n9, new_n10, new_n11;
  INVx1_ASAP7_75t_R   g0(.A(pi0), .Y(new_n7));
  INVx1_ASAP7_75t_R   g1(.A(pi3), .Y(new_n8));
  INVx1_ASAP7_75t_R   g2(.A(pi4), .Y(new_n9));
  OA21x2_ASAP7_75t_R  g3(.A1(new_n8), .A2(new_n9), .B(new_n7), .Y(new_n10));
  AO21x1_ASAP7_75t_R  g4(.A1(new_n7), .A2(pi2), .B(new_n10), .Y(new_n11));
  AO21x1_ASAP7_75t_R  g5(.A1(new_n7), .A2(pi1), .B(new_n11), .Y(po0));
endmodule


