// Benchmark "/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g030_c01/aiger/g030_c01" written by ABC on Thu Jul 30 16:28:06 2026

module \/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g030_c01/aiger/g030_c01  ( 
    pi0, pi1, pi2, pi3,
    po0  );
  input  pi0, pi1, pi2, pi3;
  output po0;
  wire new_n6;
  NOR2x1_ASAP7_75t_R  g0(.A(pi2), .B(pi3), .Y(new_n6));
  AO21x1_ASAP7_75t_R  g1(.A1(new_n6), .A2(pi1), .B(pi0), .Y(po0));
endmodule


