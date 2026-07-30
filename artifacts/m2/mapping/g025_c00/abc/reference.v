// Benchmark "/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g025_c00/aiger/g025_c00" written by ABC on Thu Jul 30 16:28:04 2026

module \/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g025_c00/aiger/g025_c00  ( 
    pi0, pi1, pi2, pi3,
    po0  );
  input  pi0, pi1, pi2, pi3;
  output po0;
  wire new_n6, new_n7, new_n8;
  INVx1_ASAP7_75t_R   g0(.A(pi0), .Y(new_n6));
  INVx1_ASAP7_75t_R   g1(.A(pi1), .Y(new_n7));
  AND2x2_ASAP7_75t_R  g2(.A(new_n7), .B(pi2), .Y(new_n8));
  AO21x1_ASAP7_75t_R  g3(.A1(new_n8), .A2(pi3), .B(new_n6), .Y(po0));
endmodule


