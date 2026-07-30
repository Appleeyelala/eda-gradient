module top( x0 , x1 , x2 , x3 , y0 );
  input x0 , x1 , x2 , x3 ;
  output y0 ;
  wire n6 , n7 , n8 ;
  INVx1_ASAP7_75t_R   g0( .A (x1), .Y (n6) );
  AO21x1_ASAP7_75t_R  g1( .A1 (n6), .A2 (x2), .B (x0), .Y (n7) );
  OA21x2_ASAP7_75t_R  g2( .A1 (x0), .A2 (x3), .B (n7), .Y (n8) );
  INVx1_ASAP7_75t_R   g3( .A (n8), .Y (y0) );
endmodule
