module top( x0 , x1 , x2 , x3 , y0 );
  input x0 , x1 , x2 , x3 ;
  output y0 ;
  wire n6 , n7 ;
  NAND2x1_ASAP7_75t_R g0( .A (x2), .B (x3), .Y (n7) );
  INVx1_ASAP7_75t_R   g1( .A (x0), .Y (n6) );
  OA21x2_ASAP7_75t_R  g2( .A1 (n7), .A2 (x1), .B (n6), .Y (y0) );
endmodule
