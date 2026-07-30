module top( x0 , x1 , x2 , x3 , x4 , x5 , x6 , y0 );
  input x0 , x1 , x2 , x3 , x4 , x5 , x6 ;
  output y0 ;
  wire n9 , n10 , n11 , n12 , n13 , n14 , n15 ;
  INVx1_ASAP7_75t_R   g0( .A (x0), .Y (n9) );
  INVx1_ASAP7_75t_R   g1( .A (x1), .Y (n10) );
  AO21x1_ASAP7_75t_R  g2( .A1 (x5), .A2 (x6), .B (x0), .Y (n11) );
  INVx1_ASAP7_75t_R   g3( .A (n11), .Y (n12) );
  AO21x1_ASAP7_75t_R  g4( .A1 (x4), .A2 (n9), .B (n12), .Y (n13) );
  AO21x1_ASAP7_75t_R  g5( .A1 (x3), .A2 (n9), .B (n13), .Y (n14) );
  AO21x1_ASAP7_75t_R  g6( .A1 (x2), .A2 (n9), .B (n14), .Y (n15) );
  AO21x1_ASAP7_75t_R  g7( .A1 (n9), .A2 (n10), .B (n15), .Y (y0) );
endmodule
