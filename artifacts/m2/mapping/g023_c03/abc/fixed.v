// Benchmark "/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g023_c03/aiger/g023_c03" written by ABC on Thu Jul 30 16:28:03 2026

module \/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g023_c03/aiger/g023_c03  ( 
    pi0, pi1, pi2, pi3, pi4, pi5, pi6,
    po0  );
  input  pi0, pi1, pi2, pi3, pi4, pi5, pi6;
  output po0;
  wire new_n9, new_n10, new_n11, new_n12, new_n13, new_n14, new_n15, new_n16;
  INVx1_ASAP7_75t_R   g0(.A(pi0), .Y(new_n9));
  INVx1_ASAP7_75t_R   g1(.A(pi3), .Y(new_n10));
  INVx1_ASAP7_75t_R   g2(.A(pi5), .Y(new_n11));
  INVx1_ASAP7_75t_R   g3(.A(pi6), .Y(new_n12));
  AO21x1_ASAP7_75t_R  g4(.A1(new_n11), .A2(new_n12), .B(new_n9), .Y(new_n13));
  OA21x2_ASAP7_75t_R  g5(.A1(new_n9), .A2(pi4), .B(new_n13), .Y(new_n14));
  OA21x2_ASAP7_75t_R  g6(.A1(new_n9), .A2(new_n10), .B(new_n14), .Y(new_n15));
  OA21x2_ASAP7_75t_R  g7(.A1(new_n9), .A2(pi2), .B(new_n15), .Y(new_n16));
  OA21x2_ASAP7_75t_R  g8(.A1(new_n9), .A2(pi1), .B(new_n16), .Y(po0));
endmodule


