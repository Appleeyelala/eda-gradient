module top( x0 , x1 , y0 );
  input x0 , x1 ;
  output y0 ;
  AND2x2_ASAP7_75t_R  g0( .A (x0), .B (x1), .Y (y0) );
endmodule
