module top( x0 , x1 , x2 , x3 , y0 );
  input x0 , x1 , x2 , x3 ;
  output y0 ;
  wire n6 , n7 , n8 ;
  INVx1_ASAP7_75t_R   g0( .A (x3), .Y (n7) );
  NAND2x1_ASAP7_75t_R g1( .A (x2), .B (n7), .Y (n8) );
  INVx1_ASAP7_75t_R   g2( .A (x1), .Y (n6) );
  OA21x2_ASAP7_75t_R  g3( .A1 (n8), .A2 (n6), .B (x0), .Y (y0) );
endmodule
