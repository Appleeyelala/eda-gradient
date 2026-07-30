// Benchmark "/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g003_c01/aiger/g003_c01" written by ABC on Thu Jul 30 16:27:54 2026

module \/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g003_c01/aiger/g003_c01  ( 
    pi0, pi1, pi2, pi3, pi4, pi5, pi6,
    po0  );
  input  pi0, pi1, pi2, pi3, pi4, pi5, pi6;
  output po0;
  wire new_n9, new_n10, new_n11, new_n12, new_n13, new_n14;
  INVx1_ASAP7_75t_R   g0(.A(pi0), .Y(new_n9));
  INVx1_ASAP7_75t_R   g1(.A(pi2), .Y(new_n10));
  NAND2x1_ASAP7_75t_R g2(.A(pi1), .B(new_n10), .Y(new_n11));
  NOR2x1_ASAP7_75t_R  g3(.A(pi3), .B(pi4), .Y(new_n12));
  AND2x2_ASAP7_75t_R  g4(.A(pi5), .B(pi6), .Y(new_n13));
  NAND2x1_ASAP7_75t_R g5(.A(new_n13), .B(new_n12), .Y(new_n14));
  OA21x2_ASAP7_75t_R  g6(.A1(new_n14), .A2(new_n11), .B(new_n9), .Y(po0));
endmodule


