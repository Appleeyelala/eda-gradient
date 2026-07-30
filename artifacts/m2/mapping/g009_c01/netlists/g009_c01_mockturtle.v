module top( x0 , x1 , x2 , x3 , x4 , x5 , x6 , x7 , y0 );
  input x0 , x1 , x2 , x3 , x4 , x5 , x6 , x7 ;
  output y0 ;
  wire n10 , n11 , n12 , n13 , n14 , n15 , n16 , n17 ;
  INVx1_ASAP7_75t_R   g0( .A (x2), .Y (n11) );
  INVx1_ASAP7_75t_R   g1( .A (x4), .Y (n12) );
  NAND2x1_ASAP7_75t_R g2( .A (x6), .B (x7), .Y (n13) );
  NOR2x1_ASAP7_75t_R  g3( .A (x5), .B (n13), .Y (n14) );
  NAND2x1_ASAP7_75t_R g4( .A (n12), .B (n14), .Y (n15) );
  NOR2x1_ASAP7_75t_R  g5( .A (x3), .B (n15), .Y (n16) );
  NAND2x1_ASAP7_75t_R g6( .A (n11), .B (n16), .Y (n17) );
  INVx1_ASAP7_75t_R   g7( .A (x0), .Y (n10) );
  OA21x2_ASAP7_75t_R  g8( .A1 (n17), .A2 (x1), .B (n10), .Y (y0) );
endmodule
