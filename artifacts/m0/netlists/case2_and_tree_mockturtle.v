module top( x0 , x1 , x2 , y0 );
  input x0 , x1 , x2 ;
  output y0 ;
  wire n5 ;
  AND2x2_ASAP7_75t_R  g0( .A (x0), .B (x1), .Y (n5) );
  AND2x2_ASAP7_75t_R  g1( .A (n5), .B (x2), .Y (y0) );
endmodule
