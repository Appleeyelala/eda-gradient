module top( x0 , x1 , x2 , x3 , x4 , x5 , x6 , x7 , y0 );
  input x0 , x1 , x2 , x3 , x4 , x5 , x6 , x7 ;
  output y0 ;
  wire n10 , n11 , n12 , n13 , n14 , n15 , n16 ;
  INVx1_ASAP7_75t_R   g0( .A (x0), .Y (n10) );
  AO21x1_ASAP7_75t_R  g1( .A1 (x6), .A2 (x7), .B (x0), .Y (n11) );
  INVx1_ASAP7_75t_R   g2( .A (n11), .Y (n12) );
  AO21x1_ASAP7_75t_R  g3( .A1 (x5), .A2 (n10), .B (n12), .Y (n13) );
  AO21x1_ASAP7_75t_R  g4( .A1 (x4), .A2 (n10), .B (n13), .Y (n14) );
  AO21x1_ASAP7_75t_R  g5( .A1 (x3), .A2 (n10), .B (n14), .Y (n15) );
  AO21x1_ASAP7_75t_R  g6( .A1 (x2), .A2 (n10), .B (n15), .Y (n16) );
  AO21x1_ASAP7_75t_R  g7( .A1 (x1), .A2 (n10), .B (n16), .Y (y0) );
endmodule
