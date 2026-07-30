// Benchmark "/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g047_c02/aiger/g047_c02" written by ABC on Thu Jul 30 16:28:14 2026

module \/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g047_c02/aiger/g047_c02  ( 
    pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7,
    po0  );
  input  pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7;
  output po0;
  wire new_n10, new_n11, new_n12, new_n13, new_n14, new_n15, new_n16,
    new_n17;
  NOR2x1_ASAP7_75t_R  g0(.A(pi1), .B(pi2), .Y(new_n10));
  AND2x2_ASAP7_75t_R  g1(.A(new_n10), .B(pi3), .Y(new_n11));
  NOR2x1_ASAP7_75t_R  g2(.A(pi0), .B(new_n11), .Y(new_n12));
  INVx1_ASAP7_75t_R   g3(.A(pi5), .Y(new_n13));
  AND2x2_ASAP7_75t_R  g4(.A(new_n13), .B(pi4), .Y(new_n14));
  INVx1_ASAP7_75t_R   g5(.A(pi7), .Y(new_n15));
  AND2x2_ASAP7_75t_R  g6(.A(new_n15), .B(pi6), .Y(new_n16));
  AND2x2_ASAP7_75t_R  g7(.A(new_n14), .B(new_n16), .Y(new_n17));
  AO21x1_ASAP7_75t_R  g8(.A1(pi0), .A2(new_n17), .B(new_n12), .Y(po0));
endmodule


