// Benchmark "/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g017_c02/aiger/g017_c02" written by ABC on Thu Jul 30 16:28:00 2026

module \/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g017_c02/aiger/g017_c02  ( 
    pi0, pi1, pi2, pi3, pi4, pi5,
    po0  );
  input  pi0, pi1, pi2, pi3, pi4, pi5;
  output po0;
  wire new_n8, new_n9, new_n10, new_n11, new_n12, new_n13;
  INVx1_ASAP7_75t_R   g0(.A(pi0), .Y(new_n8));
  INVx1_ASAP7_75t_R   g1(.A(pi5), .Y(new_n9));
  INVx1_ASAP7_75t_R   g2(.A(pi3), .Y(new_n10));
  OA21x2_ASAP7_75t_R  g3(.A1(pi1), .A2(pi2), .B(new_n8), .Y(new_n11));
  AO21x1_ASAP7_75t_R  g4(.A1(new_n8), .A2(new_n10), .B(new_n11), .Y(new_n12));
  AO21x1_ASAP7_75t_R  g5(.A1(new_n8), .A2(pi4), .B(new_n12), .Y(new_n13));
  AO21x1_ASAP7_75t_R  g6(.A1(new_n8), .A2(new_n9), .B(new_n13), .Y(po0));
endmodule


