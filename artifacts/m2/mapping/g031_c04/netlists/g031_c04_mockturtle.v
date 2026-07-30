module top( x0 , x1 , x2 , x3 , x4 , y0 );
  input x0 , x1 , x2 , x3 , x4 ;
  output y0 ;
  wire n7 , n8 , n9 , n10 ;
  INVx1_ASAP7_75t_R   g0( .A (x4), .Y (n8) );
  AND2x2_ASAP7_75t_R  g1( .A (n8), .B (x3), .Y (n9) );
  AND2x2_ASAP7_75t_R  g2( .A (n9), .B (x2), .Y (n10) );
  INVx1_ASAP7_75t_R   g3( .A (x0), .Y (n7) );
  AO21x1_ASAP7_75t_R  g4( .A1 (n10), .A2 (x1), .B (n7), .Y (y0) );
endmodule
