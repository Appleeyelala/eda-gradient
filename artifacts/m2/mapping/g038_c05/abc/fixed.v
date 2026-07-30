// Benchmark "/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g038_c05/aiger/g038_c05" written by ABC on Thu Jul 30 16:28:10 2026

module \/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g038_c05/aiger/g038_c05  ( 
    pi0, pi1, pi2, pi3, pi4, pi5, pi6,
    po0  );
  input  pi0, pi1, pi2, pi3, pi4, pi5, pi6;
  output po0;
  wire new_n9, new_n10, new_n11, new_n12, new_n13;
  INVx1_ASAP7_75t_R   g0(.A(pi2), .Y(new_n9));
  AND2x2_ASAP7_75t_R  g1(.A(new_n9), .B(pi1), .Y(new_n10));
  NAND2x1_ASAP7_75t_R g2(.A(pi3), .B(new_n10), .Y(new_n11));
  NOR2x1_ASAP7_75t_R  g3(.A(pi4), .B(new_n11), .Y(new_n12));
  AND2x2_ASAP7_75t_R  g4(.A(new_n12), .B(pi5), .Y(new_n13));
  AO21x1_ASAP7_75t_R  g5(.A1(new_n13), .A2(pi6), .B(pi0), .Y(po0));
endmodule


