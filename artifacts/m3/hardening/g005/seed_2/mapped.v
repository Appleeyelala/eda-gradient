// Benchmark "g005_c01_m1" written by ABC on Thu Jul 30 18:03:48 2026

module g005_c01_m1 ( 
    pi0, pi1, pi2, pi3,
    y  );
  input  pi0, pi1, pi2, pi3;
  output y;
  wire new_n6, new_n7;
  INVx1_ASAP7_75t_R   g0(.A(pi0), .Y(new_n6));
  NAND2x1_ASAP7_75t_R g1(.A(pi2), .B(pi3), .Y(new_n7));
  OA21x2_ASAP7_75t_R  g2(.A1(new_n7), .A2(pi1), .B(new_n6), .Y(y));
endmodule


