module top( x0 , x1 , x2 , x3 , x4 , x5 , x6 , x7 , y0 );
  input x0 , x1 , x2 , x3 , x4 , x5 , x6 , x7 ;
  output y0 ;
  wire n10 , n11 , n12 , n13 , n14 , n15 ;
  NOR2x1_ASAP7_75t_R  g0( .A (x1), .B (x2), .Y (n10) );
  AND2x2_ASAP7_75t_R  g1( .A (n10), .B (x3), .Y (n11) );
  AND2x2_ASAP7_75t_R  g2( .A (n11), .B (x4), .Y (n12) );
  NAND2x1_ASAP7_75t_R g3( .A (x5), .B (n12), .Y (n13) );
  OA21x2_ASAP7_75t_R  g4( .A1 (n13), .A2 (x6), .B (x0), .Y (n14) );
  AO21x1_ASAP7_75t_R  g5( .A1 (x0), .A2 (x7), .B (n14), .Y (n15) );
  INVx1_ASAP7_75t_R   g6( .A (n15), .Y (y0) );
endmodule
