module top( x0 , x1 , x2 , x3 , x4 , y0 );
  input x0 , x1 , x2 , x3 , x4 ;
  output y0 ;
  wire n7 , n8 , n9 ;
  NAND2x1_ASAP7_75t_R g0( .A (x1), .B (x2), .Y (n8) );
  NOR2x1_ASAP7_75t_R  g1( .A (x3), .B (n8), .Y (n9) );
  INVx1_ASAP7_75t_R   g2( .A (x4), .Y (n7) );
  AO21x1_ASAP7_75t_R  g3( .A1 (n9), .A2 (n7), .B (x0), .Y (y0) );
endmodule
