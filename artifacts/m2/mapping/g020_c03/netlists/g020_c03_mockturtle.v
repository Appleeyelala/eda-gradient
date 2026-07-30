module top( x0 , x1 , x2 , x3 , y0 );
  input x0 , x1 , x2 , x3 ;
  output y0 ;
  wire n6 , n7 , n8 ;
  INVx1_ASAP7_75t_R   g0( .A (x1), .Y (n6) );
  INVx1_ASAP7_75t_R   g1( .A (x3), .Y (n7) );
  AO21x1_ASAP7_75t_R  g2( .A1 (n7), .A2 (x2), .B (x0), .Y (n8) );
  OA21x2_ASAP7_75t_R  g3( .A1 (n6), .A2 (x0), .B (n8), .Y (y0) );
endmodule
