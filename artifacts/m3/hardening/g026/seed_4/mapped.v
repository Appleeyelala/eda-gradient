// Benchmark "g026_c01_m1" written by ABC on Thu Jul 30 18:04:00 2026

module g026_c01_m1 ( 
    pi0, pi1, pi2, pi3, pi4,
    y  );
  input  pi0, pi1, pi2, pi3, pi4;
  output y;
  wire new_n7, new_n8;
  NOR2x1_ASAP7_75t_R  g0(.A(pi3), .B(pi4), .Y(new_n7));
  AND2x2_ASAP7_75t_R  g1(.A(new_n7), .B(pi2), .Y(new_n8));
  AO21x1_ASAP7_75t_R  g2(.A1(new_n8), .A2(pi1), .B(pi0), .Y(y));
endmodule


