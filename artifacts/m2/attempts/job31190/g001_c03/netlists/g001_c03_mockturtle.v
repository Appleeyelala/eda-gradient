module top( x0 , x1 , x2 , x3 , x4 , y0 );
  input x0 , x1 , x2 , x3 , x4 ;
  output y0 ;
  wire n7 , n8 , n9 , n10 ;
  INVx1_ASAP7_75t_R   g0( .A (x0), .Y (n7) );
  AO21x1_ASAP7_75t_R  g1( .A1 (x3), .A2 (x4), .B (x0), .Y (n8) );
  INVx1_ASAP7_75t_R   g2( .A (n8), .Y (n9) );
  AO21x1_ASAP7_75t_R  g3( .A1 (x2), .A2 (n7), .B (n9), .Y (n10) );
  AO21x1_ASAP7_75t_R  g4( .A1 (x1), .A2 (n7), .B (n10), .Y (y0) );
endmodule
