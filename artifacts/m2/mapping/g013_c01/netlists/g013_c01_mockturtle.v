module top( x0 , x1 , x2 , x3 , x4 , x5 , x6 , y0 );
  input x0 , x1 , x2 , x3 , x4 , x5 , x6 ;
  output y0 ;
  wire n9 , n10 , n11 , n12 , n13 , n14 ;
  INVx1_ASAP7_75t_R   g0( .A (x5), .Y (n10) );
  AND2x2_ASAP7_75t_R  g1( .A (n10), .B (x6), .Y (n11) );
  NAND2x1_ASAP7_75t_R g2( .A (x4), .B (n11), .Y (n12) );
  NOR2x1_ASAP7_75t_R  g3( .A (x3), .B (n12), .Y (n13) );
  NAND2x1_ASAP7_75t_R g4( .A (x2), .B (n13), .Y (n14) );
  INVx1_ASAP7_75t_R   g5( .A (x0), .Y (n9) );
  OA21x2_ASAP7_75t_R  g6( .A1 (n14), .A2 (x1), .B (n9), .Y (y0) );
endmodule
