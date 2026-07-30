// Benchmark "/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g038_c00/aiger/g038_c00" written by ABC on Thu Jul 30 16:28:10 2026

module \/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g038_c00/aiger/g038_c00  ( 
    pi0, pi1, pi2, pi3, pi4, pi5, pi6,
    po0  );
  input  pi0, pi1, pi2, pi3, pi4, pi5, pi6;
  output po0;
  wire new_n9, new_n10, new_n11, new_n12, new_n13, new_n14;
  INVx1_ASAP7_75t_R   g0(.A(pi2), .Y(new_n9));
  AND2x2_ASAP7_75t_R  g1(.A(new_n9), .B(pi1), .Y(new_n10));
  INVx1_ASAP7_75t_R   g2(.A(pi4), .Y(new_n11));
  NAND2x1_ASAP7_75t_R g3(.A(pi3), .B(new_n11), .Y(new_n12));
  NAND2x1_ASAP7_75t_R g4(.A(pi5), .B(pi6), .Y(new_n13));
  NOR2x1_ASAP7_75t_R  g5(.A(new_n13), .B(new_n12), .Y(new_n14));
  AO21x1_ASAP7_75t_R  g6(.A1(new_n14), .A2(new_n10), .B(pi0), .Y(po0));
endmodule


