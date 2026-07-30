module top( x0 , x1 , x2 , x3 , x4 , x5 , x6 , x7 , y0 );
  input x0 , x1 , x2 , x3 , x4 , x5 , x6 , x7 ;
  output y0 ;
  wire n10 , n11 , n12 , n13 , n14 , n15 , n16 , n17 ;
  INVx1_ASAP7_75t_R   g0( .A (x7), .Y (n11) );
  AND2x2_ASAP7_75t_R  g1( .A (n11), .B (x6), .Y (n15) );
  NAND2x1_ASAP7_75t_R g2( .A (x5), .B (n15), .Y (n16) );
  NOR2x1_ASAP7_75t_R  g3( .A (x4), .B (n16), .Y (n17) );
  INVx1_ASAP7_75t_R   g4( .A (x0), .Y (n10) );
  AND2x2_ASAP7_75t_R  g5( .A (x2), .B (x3), .Y (n12) );
  AO21x1_ASAP7_75t_R  g6( .A1 (n12), .A2 (x1), .B (n10), .Y (n13) );
  INVx1_ASAP7_75t_R   g7( .A (n13), .Y (n14) );
  AO21x1_ASAP7_75t_R  g8( .A1 (n17), .A2 (n10), .B (n14), .Y (y0) );
endmodule
