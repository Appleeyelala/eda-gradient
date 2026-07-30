module top( x0 , x1 , x2 , x3 , x4 , x5 , y0 );
  input x0 , x1 , x2 , x3 , x4 , x5 ;
  output y0 ;
  wire n8 , n9 , n10 , n11 ;
  AND2x2_ASAP7_75t_R  g0( .A (x0), .B (x1), .Y (n8) );
  AND2x2_ASAP7_75t_R  g1( .A (n8), .B (x2), .Y (n9) );
  AND2x2_ASAP7_75t_R  g2( .A (n8), .B (x3), .Y (n10) );
  AND2x2_ASAP7_75t_R  g3( .A (n10), .B (x5), .Y (n11) );
  AO21x1_ASAP7_75t_R  g4( .A1 (x4), .A2 (n9), .B (n11), .Y (y0) );
endmodule
