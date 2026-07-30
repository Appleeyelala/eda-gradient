// Benchmark "/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g024_c04/aiger/g024_c04" written by ABC on Thu Jul 30 16:28:04 2026

module \/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g024_c04/aiger/g024_c04  ( 
    pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7,
    po0  );
  input  pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7;
  output po0;
  wire new_n10, new_n11, new_n12, new_n13, new_n14, new_n15, new_n16;
  INVx1_ASAP7_75t_R   g0(.A(pi1), .Y(new_n10));
  INVx1_ASAP7_75t_R   g1(.A(pi2), .Y(new_n11));
  AND2x2_ASAP7_75t_R  g2(.A(pi6), .B(pi7), .Y(new_n12));
  AND2x2_ASAP7_75t_R  g3(.A(new_n12), .B(pi5), .Y(new_n13));
  NAND2x1_ASAP7_75t_R g4(.A(pi4), .B(new_n13), .Y(new_n14));
  NOR2x1_ASAP7_75t_R  g5(.A(pi3), .B(new_n14), .Y(new_n15));
  AND2x2_ASAP7_75t_R  g6(.A(new_n15), .B(new_n11), .Y(new_n16));
  AO21x1_ASAP7_75t_R  g7(.A1(new_n16), .A2(new_n10), .B(pi0), .Y(po0));
endmodule


