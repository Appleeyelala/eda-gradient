// Benchmark "/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g015_c04/aiger/g015_c04" written by ABC on Thu Jul 30 16:28:00 2026

module \/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g015_c04/aiger/g015_c04  ( 
    pi0, pi1, pi2, pi3,
    po0  );
  input  pi0, pi1, pi2, pi3;
  output po0;
  wire new_n6, new_n7, new_n8;
  INVx1_ASAP7_75t_R   g0(.A(pi0), .Y(new_n6));
  INVx1_ASAP7_75t_R   g1(.A(pi3), .Y(new_n7));
  NAND2x1_ASAP7_75t_R g2(.A(pi1), .B(pi2), .Y(new_n8));
  OA21x2_ASAP7_75t_R  g3(.A1(new_n8), .A2(new_n7), .B(new_n6), .Y(po0));
endmodule


