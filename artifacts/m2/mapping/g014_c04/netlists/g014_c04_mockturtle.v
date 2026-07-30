module top( x0 , x1 , x2 , x3 , x4 , x5 , x6 , x7 , y0 );
  input x0 , x1 , x2 , x3 , x4 , x5 , x6 , x7 ;
  output y0 ;
  wire n10 , n11 , n12 , n13 , n14 , n15 , n16 ;
  INVx1_ASAP7_75t_R   g0( .A (x1), .Y (n10) );
  INVx1_ASAP7_75t_R   g1( .A (x7), .Y (n11) );
  AND2x2_ASAP7_75t_R  g2( .A (n11), .B (x6), .Y (n12) );
  AND2x2_ASAP7_75t_R  g3( .A (n12), .B (x5), .Y (n13) );
  AND2x2_ASAP7_75t_R  g4( .A (n13), .B (x4), .Y (n14) );
  NAND2x1_ASAP7_75t_R g5( .A (x3), .B (n14), .Y (n15) );
  OA21x2_ASAP7_75t_R  g6( .A1 (n15), .A2 (x2), .B (x0), .Y (n16) );
  AO21x1_ASAP7_75t_R  g7( .A1 (n10), .A2 (x0), .B (n16), .Y (y0) );
endmodule
