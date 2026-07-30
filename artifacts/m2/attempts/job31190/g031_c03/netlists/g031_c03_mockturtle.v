module top( x0 , x1 , x2 , x3 , x4 , y0 );
  input x0 , x1 , x2 , x3 , x4 ;
  output y0 ;
  wire n7 , n8 , n9 , n10 ;
  INVx1_ASAP7_75t_R   g0( .A (x0), .Y (n7) );
  INVx1_ASAP7_75t_R   g1( .A (x4), .Y (n8) );
  AO21x1_ASAP7_75t_R  g2( .A1 (n8), .A2 (x3), .B (n7), .Y (n9) );
  OA21x2_ASAP7_75t_R  g3( .A1 (n7), .A2 (x2), .B (n9), .Y (n10) );
  OA21x2_ASAP7_75t_R  g4( .A1 (n7), .A2 (x1), .B (n10), .Y (y0) );
endmodule
