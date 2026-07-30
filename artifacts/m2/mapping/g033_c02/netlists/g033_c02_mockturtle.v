module top( x0 , x1 , x2 , x3 , x4 , x5 , x6 , y0 );
  input x0 , x1 , x2 , x3 , x4 , x5 , x6 ;
  output y0 ;
  wire n9 , n10 , n11 , n12 , n13 , n14 , n15 ;
  INVx1_ASAP7_75t_R   g0( .A (x5), .Y (n10) );
  INVx1_ASAP7_75t_R   g1( .A (x2), .Y (n9) );
  OA21x2_ASAP7_75t_R  g2( .A1 (n9), .A2 (x1), .B (x0), .Y (n11) );
  AO21x1_ASAP7_75t_R  g3( .A1 (x0), .A2 (x3), .B (n11), .Y (n12) );
  AO21x1_ASAP7_75t_R  g4( .A1 (x0), .A2 (x4), .B (n12), .Y (n13) );
  AO21x1_ASAP7_75t_R  g5( .A1 (x0), .A2 (n10), .B (n13), .Y (n14) );
  AO21x1_ASAP7_75t_R  g6( .A1 (x0), .A2 (x6), .B (n14), .Y (n15) );
  INVx1_ASAP7_75t_R   g7( .A (n15), .Y (y0) );
endmodule
