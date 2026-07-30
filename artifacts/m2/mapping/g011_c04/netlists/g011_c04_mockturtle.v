module top( x0 , x1 , x2 , x3 , x4 , y0 );
  input x0 , x1 , x2 , x3 , x4 ;
  output y0 ;
  wire n7 , n8 , n9 , n10 ;
  INVx1_ASAP7_75t_R   g0( .A (x4), .Y (n7) );
  NAND2x1_ASAP7_75t_R g1( .A (x3), .B (n7), .Y (n8) );
  NOR2x1_ASAP7_75t_R  g2( .A (x2), .B (n8), .Y (n9) );
  AO21x1_ASAP7_75t_R  g3( .A1 (n9), .A2 (x1), .B (x0), .Y (n10) );
  INVx1_ASAP7_75t_R   g4( .A (n10), .Y (y0) );
endmodule
