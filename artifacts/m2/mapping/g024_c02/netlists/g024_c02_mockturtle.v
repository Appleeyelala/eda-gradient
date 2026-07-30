module top( x0 , x1 , x2 , x3 , x4 , x5 , x6 , x7 , y0 );
  input x0 , x1 , x2 , x3 , x4 , x5 , x6 , x7 ;
  output y0 ;
  wire n10 , n11 , n12 , n13 , n14 , n15 , n16 ;
  INVx1_ASAP7_75t_R   g0( .A (x0), .Y (n10) );
  OA21x2_ASAP7_75t_R  g1( .A1 (x1), .A2 (x2), .B (n10), .Y (n11) );
  AO21x1_ASAP7_75t_R  g2( .A1 (x3), .A2 (n10), .B (n11), .Y (n12) );
  INVx1_ASAP7_75t_R   g3( .A (n12), .Y (n13) );
  OA21x2_ASAP7_75t_R  g4( .A1 (x0), .A2 (x4), .B (n13), .Y (n14) );
  OA21x2_ASAP7_75t_R  g5( .A1 (x0), .A2 (x5), .B (n14), .Y (n15) );
  OA21x2_ASAP7_75t_R  g6( .A1 (x0), .A2 (x6), .B (n15), .Y (n16) );
  OA21x2_ASAP7_75t_R  g7( .A1 (x0), .A2 (x7), .B (n16), .Y (y0) );
endmodule
