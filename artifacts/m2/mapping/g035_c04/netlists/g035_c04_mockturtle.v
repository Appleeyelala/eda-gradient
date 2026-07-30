module top( x0 , x1 , x2 , x3 , y0 );
  input x0 , x1 , x2 , x3 ;
  output y0 ;
  wire n6 , n7 , n8 ;
  INVx1_ASAP7_75t_R   g0( .A (x2), .Y (n7) );
  AND2x2_ASAP7_75t_R  g1( .A (n7), .B (x3), .Y (n8) );
  INVx1_ASAP7_75t_R   g2( .A (x0), .Y (n6) );
  AO21x1_ASAP7_75t_R  g3( .A1 (n8), .A2 (x1), .B (n6), .Y (y0) );
endmodule
