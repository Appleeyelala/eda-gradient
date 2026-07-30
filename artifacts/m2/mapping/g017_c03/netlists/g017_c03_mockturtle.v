module top( x0 , x1 , x2 , x3 , x4 , x5 , y0 );
  input x0 , x1 , x2 , x3 , x4 , x5 ;
  output y0 ;
  wire n8 , n9 , n10 , n11 , n12 , n13 ;
  INVx1_ASAP7_75t_R   g0( .A (x0), .Y (n8) );
  INVx1_ASAP7_75t_R   g1( .A (x3), .Y (n9) );
  INVx1_ASAP7_75t_R   g2( .A (x5), .Y (n10) );
  OA21x2_ASAP7_75t_R  g3( .A1 (n10), .A2 (x4), .B (n8), .Y (n11) );
  AO21x1_ASAP7_75t_R  g4( .A1 (n8), .A2 (n9), .B (n11), .Y (n12) );
  AO21x1_ASAP7_75t_R  g5( .A1 (x2), .A2 (n8), .B (n12), .Y (n13) );
  AO21x1_ASAP7_75t_R  g6( .A1 (x1), .A2 (n8), .B (n13), .Y (y0) );
endmodule
