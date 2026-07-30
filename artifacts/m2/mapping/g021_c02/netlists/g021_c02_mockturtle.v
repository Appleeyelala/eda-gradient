module top( x0 , x1 , x2 , x3 , x4 , y0 );
  input x0 , x1 , x2 , x3 , x4 ;
  output y0 ;
  wire n7 , n8 , n9 ;
  OA21x2_ASAP7_75t_R  g0( .A1 (x1), .A2 (x2), .B (x0), .Y (n7) );
  AO21x1_ASAP7_75t_R  g1( .A1 (x0), .A2 (x3), .B (n7), .Y (n8) );
  AO21x1_ASAP7_75t_R  g2( .A1 (x0), .A2 (x4), .B (n8), .Y (n9) );
  INVx1_ASAP7_75t_R   g3( .A (n9), .Y (y0) );
endmodule
