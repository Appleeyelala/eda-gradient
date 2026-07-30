module top( x0 , x1 , x2 , x3 , x4 , x5 , x6 , x7 , y0 );
  input x0 , x1 , x2 , x3 , x4 , x5 , x6 , x7 ;
  output y0 ;
  wire n10 , n11 , n12 , n13 , n14 , n15 , n16 ;
  AND2x2_ASAP7_75t_R  g0( .A (x6), .B (x7), .Y (n14) );
  AND2x2_ASAP7_75t_R  g1( .A (n14), .B (x5), .Y (n15) );
  AND2x2_ASAP7_75t_R  g2( .A (n15), .B (x4), .Y (n16) );
  INVx1_ASAP7_75t_R   g3( .A (x0), .Y (n10) );
  NOR2x1_ASAP7_75t_R  g4( .A (x1), .B (x2), .Y (n11) );
  AO21x1_ASAP7_75t_R  g5( .A1 (n11), .A2 (x3), .B (n10), .Y (n12) );
  INVx1_ASAP7_75t_R   g6( .A (n12), .Y (n13) );
  AO21x1_ASAP7_75t_R  g7( .A1 (n16), .A2 (n10), .B (n13), .Y (y0) );
endmodule
