// Benchmark "/data/wushangge/eda-gradient-repro/artifacts/m0_5/aiger/case6_shared" written by ABC on Thu Jul 30 14:43:15 2026

module \/data/wushangge/eda-gradient-repro/artifacts/m0_5/aiger/case6_shared  ( 
    pi0, pi1, pi2, pi3, pi4, pi5,
    po0  );
  input  pi0, pi1, pi2, pi3, pi4, pi5;
  output po0;
  wire new_n8, new_n9, new_n10, new_n11;
  AND2x2_ASAP7_75t_R  g0(.A(pi0), .B(pi1), .Y(new_n8));
  AND2x2_ASAP7_75t_R  g1(.A(new_n8), .B(pi2), .Y(new_n9));
  AND2x2_ASAP7_75t_R  g2(.A(new_n9), .B(pi4), .Y(new_n10));
  AND2x2_ASAP7_75t_R  g3(.A(new_n8), .B(pi3), .Y(new_n11));
  AO21x1_ASAP7_75t_R  g4(.A1(pi5), .A2(new_n11), .B(new_n10), .Y(po0));
endmodule


