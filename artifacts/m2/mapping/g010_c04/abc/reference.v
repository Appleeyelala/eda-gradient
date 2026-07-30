// Benchmark "/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g010_c04/aiger/g010_c04" written by ABC on Thu Jul 30 16:27:58 2026

module \/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g010_c04/aiger/g010_c04  ( 
    pi0, pi1, pi2, pi3,
    po0  );
  input  pi0, pi1, pi2, pi3;
  output po0;
  wire new_n6;
  NAND2x1_ASAP7_75t_R g0(.A(pi1), .B(pi2), .Y(new_n6));
  OA21x2_ASAP7_75t_R  g1(.A1(new_n6), .A2(pi3), .B(pi0), .Y(po0));
endmodule


