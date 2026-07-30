// Benchmark "/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g009_c02/aiger/g009_c02" written by ABC on Thu Jul 30 16:27:57 2026

module \/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g009_c02/aiger/g009_c02  ( 
    pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7,
    po0  );
  input  pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7;
  output po0;
  wire new_n10, new_n11, new_n12, new_n13, new_n14, new_n15, new_n16,
    new_n17, new_n18, new_n19, new_n20;
  INVx1_ASAP7_75t_R   g00(.A(pi5), .Y(new_n10));
  INVx1_ASAP7_75t_R   g01(.A(pi4), .Y(new_n11));
  INVx1_ASAP7_75t_R   g02(.A(pi3), .Y(new_n12));
  INVx1_ASAP7_75t_R   g03(.A(pi1), .Y(new_n13));
  INVx1_ASAP7_75t_R   g04(.A(pi2), .Y(new_n14));
  AO21x1_ASAP7_75t_R  g05(.A1(new_n13), .A2(new_n14), .B(pi0), .Y(new_n15));
  OA21x2_ASAP7_75t_R  g06(.A1(pi0), .A2(new_n12), .B(new_n15), .Y(new_n16));
  OA21x2_ASAP7_75t_R  g07(.A1(pi0), .A2(new_n11), .B(new_n16), .Y(new_n17));
  OA21x2_ASAP7_75t_R  g08(.A1(pi0), .A2(new_n10), .B(new_n17), .Y(new_n18));
  OA21x2_ASAP7_75t_R  g09(.A1(pi0), .A2(pi6), .B(new_n18), .Y(new_n19));
  OR2x4_ASAP7_75t_R   g10(.A(pi0), .B(pi7), .Y(new_n20));
  NAND2x1_ASAP7_75t_R g11(.A(new_n20), .B(new_n19), .Y(po0));
endmodule


