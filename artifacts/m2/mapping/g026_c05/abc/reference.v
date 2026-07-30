// Benchmark "/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g026_c05/aiger/g026_c05" written by ABC on Thu Jul 30 16:28:05 2026

module \/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g026_c05/aiger/g026_c05  ( 
    pi0, pi1, pi2, pi3, pi4,
    po0  );
  input  pi0, pi1, pi2, pi3, pi4;
  output po0;
  wire new_n7, new_n8;
  AND2x2_ASAP7_75t_R  g0(.A(pi1), .B(pi2), .Y(new_n7));
  NOR2x1_ASAP7_75t_R  g1(.A(pi3), .B(pi4), .Y(new_n8));
  AO21x1_ASAP7_75t_R  g2(.A1(new_n8), .A2(new_n7), .B(pi0), .Y(po0));
endmodule


