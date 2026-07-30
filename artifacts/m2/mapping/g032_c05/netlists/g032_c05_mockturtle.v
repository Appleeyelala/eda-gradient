module top( x0 , x1 , x2 , x3 , x4 , x5 , y0 );
  input x0 , x1 , x2 , x3 , x4 , x5 ;
  output y0 ;
  wire n8 , n9 , n10 , n11 ;
  NOR2x1_ASAP7_75t_R  g0( .A (x1), .B (x2), .Y (n9) );
  NAND2x1_ASAP7_75t_R g1( .A (x3), .B (n9), .Y (n10) );
  NOR2x1_ASAP7_75t_R  g2( .A (x4), .B (n10), .Y (n11) );
  INVx1_ASAP7_75t_R   g3( .A (x5), .Y (n8) );
  AO21x1_ASAP7_75t_R  g4( .A1 (n11), .A2 (n8), .B (x0), .Y (y0) );
endmodule
