module top( x0 , x1 , x2 , x3 , x4 , x5 , x6 , y0 );
  input x0 , x1 , x2 , x3 , x4 , x5 , x6 ;
  output y0 ;
  wire n9 , n10 , n11 , n12 , n13 ;
  NAND2x1_ASAP7_75t_R g0( .A (x1), .B (x2), .Y (n9) );
  NOR2x1_ASAP7_75t_R  g1( .A (x3), .B (n9), .Y (n10) );
  NAND2x1_ASAP7_75t_R g2( .A (x4), .B (n10), .Y (n11) );
  OA21x2_ASAP7_75t_R  g3( .A1 (n11), .A2 (x5), .B (x0), .Y (n12) );
  AO21x1_ASAP7_75t_R  g4( .A1 (x0), .A2 (x6), .B (n12), .Y (n13) );
  INVx1_ASAP7_75t_R   g5( .A (n13), .Y (y0) );
endmodule
