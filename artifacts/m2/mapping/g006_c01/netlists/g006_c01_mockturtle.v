module top( x0 , x1 , x2 , x3 , x4 , y0 );
  input x0 , x1 , x2 , x3 , x4 ;
  output y0 ;
  wire n7 , n8 , n9 , n10 ;
  INVx1_ASAP7_75t_R   g0( .A (x3), .Y (n8) );
  NAND2x1_ASAP7_75t_R g1( .A (x4), .B (n8), .Y (n9) );
  OR2x4_ASAP7_75t_R   g2( .A (x2), .B (n9), .Y (n10) );
  INVx1_ASAP7_75t_R   g3( .A (x1), .Y (n7) );
  OA21x2_ASAP7_75t_R  g4( .A1 (n10), .A2 (n7), .B (x0), .Y (y0) );
endmodule
