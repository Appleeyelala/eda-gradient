module top( x0 , x1 , x2 , x3 , x4 , x5 , x6 , y0 );
  input x0 , x1 , x2 , x3 , x4 , x5 , x6 ;
  output y0 ;
  wire n9 , n10 , n11 , n12 , n13 ;
  OR2x4_ASAP7_75t_R   g0( .A (x5), .B (x6), .Y (n10) );
  NOR2x1_ASAP7_75t_R  g1( .A (x4), .B (n10), .Y (n11) );
  AND2x2_ASAP7_75t_R  g2( .A (n11), .B (x3), .Y (n12) );
  NAND2x1_ASAP7_75t_R g3( .A (x2), .B (n12), .Y (n13) );
  INVx1_ASAP7_75t_R   g4( .A (x1), .Y (n9) );
  OA21x2_ASAP7_75t_R  g5( .A1 (n13), .A2 (n9), .B (x0), .Y (y0) );
endmodule
