module top( x0 , x1 , x2 , x3 , x4 , y0 );
  input x0 , x1 , x2 , x3 , x4 ;
  output y0 ;
  wire n7 , n8 , n9 , n10 , n11 ;
  INVx1_ASAP7_75t_R   g0( .A (x0), .Y (n7) );
  INVx1_ASAP7_75t_R   g1( .A (x2), .Y (n8) );
  AO21x1_ASAP7_75t_R  g2( .A1 (n8), .A2 (x1), .B (x0), .Y (n9) );
  OA21x2_ASAP7_75t_R  g3( .A1 (x0), .A2 (x3), .B (n9), .Y (n10) );
  INVx1_ASAP7_75t_R   g4( .A (n10), .Y (n11) );
  AO21x1_ASAP7_75t_R  g5( .A1 (x4), .A2 (n7), .B (n11), .Y (y0) );
endmodule
