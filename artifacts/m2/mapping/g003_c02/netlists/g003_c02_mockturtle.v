module top( x0 , x1 , x2 , x3 , x4 , x5 , x6 , y0 );
  input x0 , x1 , x2 , x3 , x4 , x5 , x6 ;
  output y0 ;
  wire n9 , n10 , n11 , n12 , n13 , n14 , n15 , n16 ;
  INVx1_ASAP7_75t_R   g0( .A (x0), .Y (n9) );
  INVx1_ASAP7_75t_R   g1( .A (x6), .Y (n12) );
  INVx1_ASAP7_75t_R   g2( .A (x5), .Y (n11) );
  INVx1_ASAP7_75t_R   g3( .A (x1), .Y (n10) );
  OA21x2_ASAP7_75t_R  g4( .A1 (n10), .A2 (x2), .B (n9), .Y (n13) );
  AO21x1_ASAP7_75t_R  g5( .A1 (x3), .A2 (n9), .B (n13), .Y (n14) );
  AO21x1_ASAP7_75t_R  g6( .A1 (x4), .A2 (n9), .B (n14), .Y (n15) );
  AO21x1_ASAP7_75t_R  g7( .A1 (n9), .A2 (n11), .B (n15), .Y (n16) );
  AO21x1_ASAP7_75t_R  g8( .A1 (n9), .A2 (n12), .B (n16), .Y (y0) );
endmodule
