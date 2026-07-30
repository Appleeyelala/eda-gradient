module top( x0 , x1 , x2 , x3 , x4 , x5 , x6 , x7 , y0 );
  input x0 , x1 , x2 , x3 , x4 , x5 , x6 , x7 ;
  output y0 ;
  wire n10 , n11 , n12 , n13 , n14 , n15 ;
  NOR2x1_ASAP7_75t_R  g0( .A (x6), .B (x7), .Y (n13) );
  NAND2x1_ASAP7_75t_R g1( .A (x5), .B (n13), .Y (n14) );
  NOR2x1_ASAP7_75t_R  g2( .A (x4), .B (n14), .Y (n15) );
  INVx1_ASAP7_75t_R   g3( .A (x0), .Y (n10) );
  NAND2x1_ASAP7_75t_R g4( .A (x2), .B (x3), .Y (n11) );
  OA21x2_ASAP7_75t_R  g5( .A1 (n11), .A2 (x1), .B (x0), .Y (n12) );
  AO21x1_ASAP7_75t_R  g6( .A1 (n15), .A2 (n10), .B (n12), .Y (y0) );
endmodule
