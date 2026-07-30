module top( x0 , x1 , x2 , x3 , x4 , x5 , x6 , x7 , y0 );
  input x0 , x1 , x2 , x3 , x4 , x5 , x6 , x7 ;
  output y0 ;
  wire n10 , n11 , n12 , n13 , n14 , n15 ;
  INVx1_ASAP7_75t_R   g0( .A (x5), .Y (n10) );
  NOR2x1_ASAP7_75t_R  g1( .A (x6), .B (x7), .Y (n11) );
  NAND2x1_ASAP7_75t_R g2( .A (n10), .B (n11), .Y (n12) );
  NOR2x1_ASAP7_75t_R  g3( .A (x4), .B (n12), .Y (n13) );
  NAND2x1_ASAP7_75t_R g4( .A (x3), .B (n13), .Y (n14) );
  OR2x4_ASAP7_75t_R   g5( .A (x2), .B (n14), .Y (n15) );
  OA21x2_ASAP7_75t_R  g6( .A1 (n15), .A2 (x1), .B (x0), .Y (y0) );
endmodule
