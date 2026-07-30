// Benchmark "g022_c01_m1" written by ABC on Thu Jul 30 18:03:40 2026

module g022_c01_m1 ( 
    pi0, pi1, pi2, pi3, pi4, pi5,
    y  );
  input  pi0, pi1, pi2, pi3, pi4, pi5;
  output y;
  wire new_n8, new_n9, new_n10;
  AND2x2_ASAP7_75t_R  g0(.A(pi4), .B(pi5), .Y(new_n8));
  NAND2x1_ASAP7_75t_R g1(.A(pi3), .B(new_n8), .Y(new_n9));
  NOR2x1_ASAP7_75t_R  g2(.A(pi2), .B(new_n9), .Y(new_n10));
  AO21x1_ASAP7_75t_R  g3(.A1(new_n10), .A2(pi1), .B(pi0), .Y(y));
endmodule


