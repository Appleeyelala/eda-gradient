// Benchmark "/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g016_c02/aiger/g016_c02" written by ABC on Thu Jul 30 16:28:00 2026

module \/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g016_c02/aiger/g016_c02  ( 
    pi0, pi1, pi2, pi3, pi4,
    po0  );
  input  pi0, pi1, pi2, pi3, pi4;
  output po0;
  wire new_n7, new_n8, new_n9;
  INVx1_ASAP7_75t_R   g0(.A(pi2), .Y(new_n7));
  OA21x2_ASAP7_75t_R  g1(.A1(new_n7), .A2(pi1), .B(pi0), .Y(new_n8));
  AO21x1_ASAP7_75t_R  g2(.A1(pi0), .A2(pi3), .B(new_n8), .Y(new_n9));
  AO21x1_ASAP7_75t_R  g3(.A1(pi0), .A2(pi4), .B(new_n9), .Y(po0));
endmodule


