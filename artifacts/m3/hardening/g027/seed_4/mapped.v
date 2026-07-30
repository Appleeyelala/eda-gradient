// Benchmark "g027_c01_m1" written by ABC on Thu Jul 30 18:04:00 2026

module g027_c01_m1 ( 
    pi0, pi1, pi2, pi3, pi4, pi5,
    y  );
  input  pi0, pi1, pi2, pi3, pi4, pi5;
  output y;
  wire new_n8, new_n9, new_n10, new_n11, new_n12;
  INVx1_ASAP7_75t_R   g0(.A(pi0), .Y(new_n8));
  INVx1_ASAP7_75t_R   g1(.A(pi3), .Y(new_n9));
  NOR2x1_ASAP7_75t_R  g2(.A(pi4), .B(pi5), .Y(new_n10));
  NAND2x1_ASAP7_75t_R g3(.A(new_n9), .B(new_n10), .Y(new_n11));
  NOR2x1_ASAP7_75t_R  g4(.A(pi2), .B(new_n11), .Y(new_n12));
  AO21x1_ASAP7_75t_R  g5(.A1(new_n12), .A2(pi1), .B(new_n8), .Y(y));
endmodule


