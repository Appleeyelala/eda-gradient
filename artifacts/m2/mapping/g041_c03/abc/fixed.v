// Benchmark "/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g041_c03/aiger/g041_c03" written by ABC on Thu Jul 30 16:28:11 2026

module \/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g041_c03/aiger/g041_c03  ( 
    pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7,
    po0  );
  input  pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7;
  output po0;
  wire new_n10, new_n11, new_n12, new_n13, new_n14, new_n15, new_n16,
    new_n17, new_n18;
  INVx1_ASAP7_75t_R   g0(.A(pi0), .Y(new_n10));
  INVx1_ASAP7_75t_R   g1(.A(pi1), .Y(new_n11));
  INVx1_ASAP7_75t_R   g2(.A(pi2), .Y(new_n12));
  NAND2x1_ASAP7_75t_R g3(.A(pi3), .B(new_n12), .Y(new_n13));
  OA21x2_ASAP7_75t_R  g4(.A1(new_n13), .A2(new_n11), .B(new_n10), .Y(new_n14));
  INVx1_ASAP7_75t_R   g5(.A(pi5), .Y(new_n15));
  NAND2x1_ASAP7_75t_R g6(.A(pi4), .B(new_n15), .Y(new_n16));
  NOR2x1_ASAP7_75t_R  g7(.A(pi6), .B(new_n16), .Y(new_n17));
  AND2x2_ASAP7_75t_R  g8(.A(new_n17), .B(pi7), .Y(new_n18));
  AO21x1_ASAP7_75t_R  g9(.A1(new_n18), .A2(pi0), .B(new_n14), .Y(po0));
endmodule


