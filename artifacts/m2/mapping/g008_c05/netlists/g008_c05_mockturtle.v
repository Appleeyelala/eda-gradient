module top( x0 , x1 , x2 , x3 , x4 , x5 , x6 , y0 );
  input x0 , x1 , x2 , x3 , x4 , x5 , x6 ;
  output y0 ;
  wire n9 , n10 , n11 , n12 , n13 ;
  INVx1_ASAP7_75t_R   g0( .A (x1), .Y (n9) );
  AND2x2_ASAP7_75t_R  g1( .A (n9), .B (x2), .Y (n10) );
  AND2x2_ASAP7_75t_R  g2( .A (n10), .B (x3), .Y (n11) );
  NAND2x1_ASAP7_75t_R g3( .A (x4), .B (n11), .Y (n12) );
  OA21x2_ASAP7_75t_R  g4( .A1 (n12), .A2 (x5), .B (x0), .Y (n13) );
  AO21x1_ASAP7_75t_R  g5( .A1 (x0), .A2 (x6), .B (n13), .Y (y0) );
endmodule
