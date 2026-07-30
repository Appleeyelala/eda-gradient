module top( x0 , x1 , x2 , x3 , x4 , x5 , x6 , x7 , y0 );
  input x0 , x1 , x2 , x3 , x4 , x5 , x6 , x7 ;
  output y0 ;
  wire n10 , n11 , n12 , n13 , n14 , n15 ;
  INVx1_ASAP7_75t_R   g0( .A (x2), .Y (n10) );
  AND2x2_ASAP7_75t_R  g1( .A (n10), .B (x1), .Y (n11) );
  AND2x2_ASAP7_75t_R  g2( .A (n11), .B (x3), .Y (n12) );
  AND2x2_ASAP7_75t_R  g3( .A (n12), .B (x4), .Y (n13) );
  AND2x2_ASAP7_75t_R  g4( .A (n13), .B (x5), .Y (n14) );
  NAND2x1_ASAP7_75t_R g5( .A (x6), .B (n14), .Y (n15) );
  OA21x2_ASAP7_75t_R  g6( .A1 (n15), .A2 (x7), .B (x0), .Y (y0) );
endmodule
