module top( x0 , x1 , x2 , x3 , x4 , x5 , y0 );
  input x0 , x1 , x2 , x3 , x4 , x5 ;
  output y0 ;
  wire n8 , n9 , n10 , n11 ;
  INVx1_ASAP7_75t_R   g0( .A (x2), .Y (n8) );
  NAND2x1_ASAP7_75t_R g1( .A (x4), .B (x5), .Y (n9) );
  NOR2x1_ASAP7_75t_R  g2( .A (x3), .B (n9), .Y (n10) );
  NAND2x1_ASAP7_75t_R g3( .A (n8), .B (n10), .Y (n11) );
  OA21x2_ASAP7_75t_R  g4( .A1 (n11), .A2 (x1), .B (x0), .Y (y0) );
endmodule
