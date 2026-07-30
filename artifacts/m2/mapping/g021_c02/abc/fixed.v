// Benchmark "/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g021_c02/aiger/g021_c02" written by ABC on Thu Jul 30 16:28:02 2026

module \/data/wushangge/eda-gradient-m2/artifacts/m2/mapping/g021_c02/aiger/g021_c02  ( 
    pi0, pi1, pi2, pi3, pi4,
    po0  );
  input  pi0, pi1, pi2, pi3, pi4;
  output po0;
  wire new_n7, new_n8, new_n9;
  OA21x2_ASAP7_75t_R  g0(.A1(pi1), .A2(pi2), .B(pi0), .Y(new_n7));
  AO21x1_ASAP7_75t_R  g1(.A1(pi0), .A2(pi3), .B(new_n7), .Y(new_n8));
  AND2x2_ASAP7_75t_R  g2(.A(pi0), .B(pi4), .Y(new_n9));
  NOR2x1_ASAP7_75t_R  g3(.A(new_n9), .B(new_n8), .Y(po0));
endmodule


