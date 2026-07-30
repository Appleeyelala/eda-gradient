module top( x0 , x1 , x2 , x3 , x4 , x5 , y0 );
  input x0 , x1 , x2 , x3 , x4 , x5 ;
  output y0 ;
  wire n8 , n9 , n10 , n11 , n12 , n13 ;
  INVx1_ASAP7_75t_R   g0( .A (x4), .Y (n9) );
  INVx1_ASAP7_75t_R   g1( .A (x2), .Y (n8) );
  NAND2x1_ASAP7_75t_R g2( .A (x1), .B (n8), .Y (n10) );
  NOR2x1_ASAP7_75t_R  g3( .A (x3), .B (n10), .Y (n11) );
  NAND2x1_ASAP7_75t_R g4( .A (n9), .B (n11), .Y (n12) );
  OA21x2_ASAP7_75t_R  g5( .A1 (n12), .A2 (x5), .B (x0), .Y (n13) );
  INVx1_ASAP7_75t_R   g6( .A (n13), .Y (y0) );
endmodule
