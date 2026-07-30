module top( x0 , x1 , x2 , x3 , x4 , x5 , x6 , y0 );
  input x0 , x1 , x2 , x3 , x4 , x5 , x6 ;
  output y0 ;
  wire n9 , n10 , n11 , n12 , n13 , n14 ;
  NAND2x1_ASAP7_75t_R g0( .A (x1), .B (x2), .Y (n11) );
  NOR2x1_ASAP7_75t_R  g1( .A (x3), .B (n11), .Y (n12) );
  NAND2x1_ASAP7_75t_R g2( .A (x4), .B (n12), .Y (n13) );
  NOR2x1_ASAP7_75t_R  g3( .A (x5), .B (n13), .Y (n14) );
  INVx1_ASAP7_75t_R   g4( .A (x6), .Y (n10) );
  INVx1_ASAP7_75t_R   g5( .A (x0), .Y (n9) );
  AO21x1_ASAP7_75t_R  g6( .A1 (n14), .A2 (n10), .B (n9), .Y (y0) );
endmodule
