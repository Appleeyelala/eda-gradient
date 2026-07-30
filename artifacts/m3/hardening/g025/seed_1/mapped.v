// Benchmark "g025_c01_m1" written by ABC on Thu Jul 30 18:03:45 2026

module g025_c01_m1 ( 
    pi0, pi1, pi2, pi3,
    y  );
  input  pi0, pi1, pi2, pi3;
  output y;
  wire new_n6, new_n7, new_n8;
  INVx1_ASAP7_75t_R   g0(.A(pi0), .Y(new_n6));
  INVx1_ASAP7_75t_R   g1(.A(pi1), .Y(new_n7));
  AND2x2_ASAP7_75t_R  g2(.A(pi2), .B(pi3), .Y(new_n8));
  AO21x1_ASAP7_75t_R  g3(.A1(new_n8), .A2(new_n7), .B(new_n6), .Y(y));
endmodule


