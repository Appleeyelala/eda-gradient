// Benchmark "/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g018_c03/aiger/g018_c03" written by ABC on Thu Jul 30 16:28:01 2026

module \/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g018_c03/aiger/g018_c03  ( 
    pi0, pi1, pi2, pi3, pi4, pi5, pi6,
    po0  );
  input  pi0, pi1, pi2, pi3, pi4, pi5, pi6;
  output po0;
  wire new_n9, new_n10, new_n11, new_n12, new_n13;
  NAND2x1_ASAP7_75t_R g0(.A(pi1), .B(pi2), .Y(new_n9));
  INVx1_ASAP7_75t_R   g1(.A(pi4), .Y(new_n10));
  AND2x2_ASAP7_75t_R  g2(.A(new_n10), .B(pi3), .Y(new_n11));
  NOR2x1_ASAP7_75t_R  g3(.A(pi5), .B(pi6), .Y(new_n12));
  NAND2x1_ASAP7_75t_R g4(.A(new_n12), .B(new_n11), .Y(new_n13));
  OA21x2_ASAP7_75t_R  g5(.A1(new_n13), .A2(new_n9), .B(pi0), .Y(po0));
endmodule


