module top( x0 , x1 , x2 , x3 , x4 , x5 , x6 , x7 , y0 );
  input x0 , x1 , x2 , x3 , x4 , x5 , x6 , x7 ;
  output y0 ;
  wire n10 , n11 , n12 , n13 , n14 , n15 , n16 ;
  INVx1_ASAP7_75t_R   g0( .A (x4), .Y (n10) );
  OR2x4_ASAP7_75t_R   g1( .A (x1), .B (x2), .Y (n11) );
  NOR2x1_ASAP7_75t_R  g2( .A (x3), .B (n11), .Y (n12) );
  NAND2x1_ASAP7_75t_R g3( .A (n10), .B (n12), .Y (n13) );
  NOR2x1_ASAP7_75t_R  g4( .A (x5), .B (n13), .Y (n14) );
  AND2x2_ASAP7_75t_R  g5( .A (n14), .B (x6), .Y (n15) );
  AO21x1_ASAP7_75t_R  g6( .A1 (n15), .A2 (x7), .B (x0), .Y (n16) );
  INVx1_ASAP7_75t_R   g7( .A (n16), .Y (y0) );
endmodule
