module top( x0 , x1 , x2 , x3 , x4 , x5 , x6 , x7 , y0 );
  input x0 , x1 , x2 , x3 , x4 , x5 , x6 , x7 ;
  output y0 ;
  wire n10 , n11 , n12 , n13 , n14 ;
  OR2x4_ASAP7_75t_R   g0( .A (x1), .B (x2), .Y (n10) );
  NOR2x1_ASAP7_75t_R  g1( .A (x3), .B (n10), .Y (n11) );
  AND2x2_ASAP7_75t_R  g2( .A (n11), .B (x4), .Y (n12) );
  AND2x2_ASAP7_75t_R  g3( .A (n12), .B (x5), .Y (n13) );
  AND2x2_ASAP7_75t_R  g4( .A (n13), .B (x6), .Y (n14) );
  AO21x1_ASAP7_75t_R  g5( .A1 (n14), .A2 (x7), .B (x0), .Y (y0) );
endmodule
