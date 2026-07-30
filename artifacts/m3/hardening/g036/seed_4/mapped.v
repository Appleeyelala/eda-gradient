// Benchmark "g036_c00_m1" written by ABC on Thu Jul 30 18:04:01 2026

module g036_c00_m1 ( 
    pi0, pi1, pi2, pi3, pi4,
    y  );
  input  pi0, pi1, pi2, pi3, pi4;
  output y;
  wire new_n7, new_n8, new_n9;
  INVx1_ASAP7_75t_R   g0(.A(pi1), .Y(new_n7));
  NAND2x1_ASAP7_75t_R g1(.A(pi2), .B(new_n7), .Y(new_n8));
  NOR2x1_ASAP7_75t_R  g2(.A(pi3), .B(new_n8), .Y(new_n9));
  AO21x1_ASAP7_75t_R  g3(.A1(new_n9), .A2(pi4), .B(pi0), .Y(y));
endmodule


