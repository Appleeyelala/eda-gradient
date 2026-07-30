// Benchmark "/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g041_c03/aiger/g041_c03" written by ABC on Thu Jul 30 16:28:11 2026

module \/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g041_c03/aiger/g041_c03  ( 
    pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7,
    po0  );
  input  pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7;
  output po0;
  wire new_n10, new_n11, new_n12, new_n13, new_n14, new_n15, new_n16,
    new_n17;
  AND2x2_ASAP7_75t_R  g0(.A(pi0), .B(pi4), .Y(new_n10));
  NOR2x1_ASAP7_75t_R  g1(.A(pi5), .B(pi6), .Y(new_n11));
  AND2x2_ASAP7_75t_R  g2(.A(new_n11), .B(pi7), .Y(new_n12));
  INVx1_ASAP7_75t_R   g3(.A(pi0), .Y(new_n13));
  INVx1_ASAP7_75t_R   g4(.A(pi3), .Y(new_n14));
  INVx1_ASAP7_75t_R   g5(.A(pi2), .Y(new_n15));
  NAND2x1_ASAP7_75t_R g6(.A(pi1), .B(new_n15), .Y(new_n16));
  OA21x2_ASAP7_75t_R  g7(.A1(new_n16), .A2(new_n14), .B(new_n13), .Y(new_n17));
  AO21x1_ASAP7_75t_R  g8(.A1(new_n10), .A2(new_n12), .B(new_n17), .Y(po0));
endmodule


