module top( x0 , x1 , x2 , x3 , x4 , x5 , x6 , y0 );
  input x0 , x1 , x2 , x3 , x4 , x5 , x6 ;
  output y0 ;
  wire n9 , n10 , n11 , n12 ;
  NOR2x1_ASAP7_75t_R  g0( .A (x5), .B (x6), .Y (n9) );
  AND2x2_ASAP7_75t_R  g1( .A (n9), .B (x4), .Y (n10) );
  AND2x2_ASAP7_75t_R  g2( .A (n10), .B (x3), .Y (n11) );
  NAND2x1_ASAP7_75t_R g3( .A (x2), .B (n11), .Y (n12) );
  OA21x2_ASAP7_75t_R  g4( .A1 (n12), .A2 (x1), .B (x0), .Y (y0) );
endmodule
