// Benchmark "g010_c00_m1" written by ABC on Thu Jul 30 18:03:48 2026

module g010_c00_m1 ( 
    pi0, pi1, pi2, pi3,
    y  );
  input  pi0, pi1, pi2, pi3;
  output y;
  wire new_n6;
  NAND2x1_ASAP7_75t_R g0(.A(pi1), .B(pi2), .Y(new_n6));
  OA21x2_ASAP7_75t_R  g1(.A1(new_n6), .A2(pi3), .B(pi0), .Y(y));
endmodule


