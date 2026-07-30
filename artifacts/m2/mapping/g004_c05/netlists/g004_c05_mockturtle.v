module top( x0 , x1 , x2 , x3 , x4 , x5 , x6 , x7 , y0 );
  input x0 , x1 , x2 , x3 , x4 , x5 , x6 , x7 ;
  output y0 ;
  wire n10 , n11 , n12 , n13 , n14 , n15 ;
  INVx1_ASAP7_75t_R   g0( .A (x5), .Y (n10) );
  NOR2x1_ASAP7_75t_R  g1( .A (x1), .B (x2), .Y (n11) );
  NAND2x1_ASAP7_75t_R g2( .A (x3), .B (n11), .Y (n12) );
  NOR2x1_ASAP7_75t_R  g3( .A (x4), .B (n12), .Y (n13) );
  NAND2x1_ASAP7_75t_R g4( .A (n10), .B (n13), .Y (n14) );
  OA21x2_ASAP7_75t_R  g5( .A1 (n14), .A2 (x6), .B (x0), .Y (n15) );
  AO21x1_ASAP7_75t_R  g6( .A1 (x0), .A2 (x7), .B (n15), .Y (y0) );
endmodule
