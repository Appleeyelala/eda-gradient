// Benchmark "/data/wushangge/eda-gradient-repro/artifacts/m0_5/aiger/case2_and_tree" written by ABC on Thu Jul 30 14:43:13 2026

module \/data/wushangge/eda-gradient-repro/artifacts/m0_5/aiger/case2_and_tree  ( 
    pi0, pi1, pi2,
    po0  );
  input  pi0, pi1, pi2;
  output po0;
  wire new_n5;
  AND2x2_ASAP7_75t_R  g0(.A(pi0), .B(pi1), .Y(new_n5));
  AND2x2_ASAP7_75t_R  g1(.A(new_n5), .B(pi2), .Y(po0));
endmodule


