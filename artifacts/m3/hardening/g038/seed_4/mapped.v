// Benchmark "g038_c01_m1" written by ABC on Thu Jul 30 18:04:01 2026

module g038_c01_m1 ( 
    pi0, pi1, pi2, pi3, pi4, pi5, pi6,
    y  );
  input  pi0, pi1, pi2, pi3, pi4, pi5, pi6;
  output y;
  wire new_n9, new_n10, new_n11, new_n12;
  NAND2x1_ASAP7_75t_R g0(.A(pi5), .B(pi6), .Y(new_n9));
  NOR2x1_ASAP7_75t_R  g1(.A(pi4), .B(new_n9), .Y(new_n10));
  NAND2x1_ASAP7_75t_R g2(.A(pi3), .B(new_n10), .Y(new_n11));
  NOR2x1_ASAP7_75t_R  g3(.A(pi2), .B(new_n11), .Y(new_n12));
  AO21x1_ASAP7_75t_R  g4(.A1(new_n12), .A2(pi1), .B(pi0), .Y(y));
endmodule


