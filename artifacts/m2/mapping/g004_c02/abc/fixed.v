// Benchmark "/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g004_c02/aiger/g004_c02" written by ABC on Thu Jul 30 16:27:54 2026

module \/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g004_c02/aiger/g004_c02  ( 
    pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7,
    po0  );
  input  pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7;
  output po0;
  wire new_n10, new_n11, new_n12, new_n13, new_n14, new_n15;
  INVx1_ASAP7_75t_R   g0(.A(pi3), .Y(new_n10));
  OA21x2_ASAP7_75t_R  g1(.A1(pi1), .A2(pi2), .B(pi0), .Y(new_n11));
  AO21x1_ASAP7_75t_R  g2(.A1(pi0), .A2(new_n10), .B(new_n11), .Y(new_n12));
  AO21x1_ASAP7_75t_R  g3(.A1(pi0), .A2(pi4), .B(new_n12), .Y(new_n13));
  AO21x1_ASAP7_75t_R  g4(.A1(pi0), .A2(pi5), .B(new_n13), .Y(new_n14));
  AO21x1_ASAP7_75t_R  g5(.A1(pi0), .A2(pi6), .B(new_n14), .Y(new_n15));
  AO21x1_ASAP7_75t_R  g6(.A1(pi0), .A2(pi7), .B(new_n15), .Y(po0));
endmodule


