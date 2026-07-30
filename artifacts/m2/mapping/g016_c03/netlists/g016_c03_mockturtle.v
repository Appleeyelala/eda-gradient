module top( x0 , x1 , x2 , x3 , x4 , y0 );
  input x0 , x1 , x2 , x3 , x4 ;
  output y0 ;
  wire n7 , n8 , n9 ;
  INVx1_ASAP7_75t_R   g0( .A (x2), .Y (n7) );
  OA21x2_ASAP7_75t_R  g1( .A1 (x3), .A2 (x4), .B (x0), .Y (n8) );
  AO21x1_ASAP7_75t_R  g2( .A1 (x0), .A2 (n7), .B (n8), .Y (n9) );
  AO21x1_ASAP7_75t_R  g3( .A1 (x0), .A2 (x1), .B (n9), .Y (y0) );
endmodule
