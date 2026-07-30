// Benchmark "/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g022_c05/aiger/g022_c05" written by ABC on Thu Jul 30 16:28:03 2026

module \/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g022_c05/aiger/g022_c05  ( 
    pi0, pi1, pi2, pi3, pi4, pi5,
    po0  );
  input  pi0, pi1, pi2, pi3, pi4, pi5;
  output po0;
  wire new_n8, new_n9, new_n10, new_n11;
  INVx1_ASAP7_75t_R   g0(.A(pi2), .Y(new_n8));
  AND2x2_ASAP7_75t_R  g1(.A(new_n8), .B(pi1), .Y(new_n9));
  AND2x2_ASAP7_75t_R  g2(.A(pi3), .B(pi4), .Y(new_n10));
  AND2x2_ASAP7_75t_R  g3(.A(new_n10), .B(pi5), .Y(new_n11));
  AO21x1_ASAP7_75t_R  g4(.A1(new_n11), .A2(new_n9), .B(pi0), .Y(po0));
endmodule


