// Benchmark "/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g015_c03/aiger/g015_c03" written by ABC on Thu Jul 30 16:27:59 2026

module \/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g015_c03/aiger/g015_c03  ( 
    pi0, pi1, pi2, pi3,
    po0  );
  input  pi0, pi1, pi2, pi3;
  output po0;
  wire new_n6, new_n7, new_n8, new_n9, new_n10;
  INVx1_ASAP7_75t_R   g0(.A(pi0), .Y(new_n6));
  INVx1_ASAP7_75t_R   g1(.A(pi1), .Y(new_n7));
  INVx1_ASAP7_75t_R   g2(.A(pi2), .Y(new_n8));
  INVx1_ASAP7_75t_R   g3(.A(pi3), .Y(new_n9));
  OA21x2_ASAP7_75t_R  g4(.A1(new_n8), .A2(new_n9), .B(new_n6), .Y(new_n10));
  AO21x1_ASAP7_75t_R  g5(.A1(new_n6), .A2(new_n7), .B(new_n10), .Y(po0));
endmodule


