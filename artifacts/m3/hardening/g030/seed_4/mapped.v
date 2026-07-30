// Benchmark "g030_c01_m1" written by ABC on Thu Jul 30 18:04:00 2026

module g030_c01_m1 ( 
    pi0, pi1, pi2, pi3,
    y  );
  input  pi0, pi1, pi2, pi3;
  output y;
  wire new_n6;
  NOR2x1_ASAP7_75t_R  g0(.A(pi2), .B(pi3), .Y(new_n6));
  AO21x1_ASAP7_75t_R  g1(.A1(new_n6), .A2(pi1), .B(pi0), .Y(y));
endmodule


