module top( x0 , x1 , x2 , x3 , x4 , x5 , y0 );
  input x0 , x1 , x2 , x3 , x4 , x5 ;
  output y0 ;
  wire n8 , n9 , n10 , n11 , n12 ;
  INVx1_ASAP7_75t_R   g0( .A (x4), .Y (n8) );
  OA21x2_ASAP7_75t_R  g1( .A1 (n8), .A2 (x5), .B (x0), .Y (n9) );
  AO21x1_ASAP7_75t_R  g2( .A1 (x0), .A2 (x3), .B (n9), .Y (n10) );
  AO21x1_ASAP7_75t_R  g3( .A1 (x0), .A2 (x2), .B (n10), .Y (n11) );
  AO21x1_ASAP7_75t_R  g4( .A1 (x0), .A2 (x1), .B (n11), .Y (n12) );
  INVx1_ASAP7_75t_R   g5( .A (n12), .Y (y0) );
endmodule
