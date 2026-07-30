// Benchmark "g021_c02_m1" written by ABC on Thu Jul 30 18:03:59 2026

module g021_c02_m1 ( 
    pi0, pi1, pi2, pi3, pi4,
    y  );
  input  pi0, pi1, pi2, pi3, pi4;
  output y;
  wire new_n7, new_n8, new_n9, new_n10, new_n11;
  INVx1_ASAP7_75t_R   g0(.A(pi0), .Y(new_n7));
  INVx1_ASAP7_75t_R   g1(.A(pi4), .Y(new_n8));
  INVx1_ASAP7_75t_R   g2(.A(pi3), .Y(new_n9));
  NOR2x1_ASAP7_75t_R  g3(.A(pi1), .B(pi2), .Y(new_n10));
  AO21x1_ASAP7_75t_R  g4(.A1(new_n10), .A2(new_n9), .B(new_n7), .Y(new_n11));
  OA21x2_ASAP7_75t_R  g5(.A1(new_n7), .A2(new_n8), .B(new_n11), .Y(y));
endmodule


