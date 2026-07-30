module top( x0 , x1 , x2 , x3 , x4 , x5 , x6 , x7 , y0 );
  input x0 , x1 , x2 , x3 , x4 , x5 , x6 , x7 ;
  output y0 ;
  wire n10 , n11 , n12 , n13 , n14 , n15 ;
  NOR2x1_ASAP7_75t_R  g0( .A (x4), .B (x5), .Y (n13) );
  AND2x2_ASAP7_75t_R  g1( .A (n13), .B (x6), .Y (n14) );
  AND2x2_ASAP7_75t_R  g2( .A (n14), .B (x7), .Y (n15) );
  AND2x2_ASAP7_75t_R  g3( .A (x1), .B (x2), .Y (n10) );
  AO21x1_ASAP7_75t_R  g4( .A1 (n10), .A2 (x3), .B (x0), .Y (n11) );
  INVx1_ASAP7_75t_R   g5( .A (n11), .Y (n12) );
  AO21x1_ASAP7_75t_R  g6( .A1 (n15), .A2 (x0), .B (n12), .Y (y0) );
endmodule
