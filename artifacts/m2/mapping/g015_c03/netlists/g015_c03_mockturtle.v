module top( x0 , x1 , x2 , x3 , y0 );
  input x0 , x1 , x2 , x3 ;
  output y0 ;
  wire n6 , n7 ;
  AO21x1_ASAP7_75t_R  g0( .A1 (x2), .A2 (x3), .B (x0), .Y (n6) );
  OA21x2_ASAP7_75t_R  g1( .A1 (x0), .A2 (x1), .B (n6), .Y (n7) );
  INVx1_ASAP7_75t_R   g2( .A (n7), .Y (y0) );
endmodule
