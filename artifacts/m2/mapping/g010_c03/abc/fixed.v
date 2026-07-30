// Benchmark "/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g010_c03/aiger/g010_c03" written by ABC on Thu Jul 30 16:27:57 2026

module \/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g010_c03/aiger/g010_c03  ( 
    pi0, pi1, pi2, pi3,
    po0  );
  input  pi0, pi1, pi2, pi3;
  output po0;
  wire new_n6, new_n7, new_n8;
  INVx1_ASAP7_75t_R   g0(.A(pi1), .Y(new_n6));
  INVx1_ASAP7_75t_R   g1(.A(pi2), .Y(new_n7));
  OA21x2_ASAP7_75t_R  g2(.A1(new_n7), .A2(pi3), .B(pi0), .Y(new_n8));
  AO21x1_ASAP7_75t_R  g3(.A1(pi0), .A2(new_n6), .B(new_n8), .Y(po0));
endmodule


