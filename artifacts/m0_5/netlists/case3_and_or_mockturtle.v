module top( x0 , x1 , x2 , y0 );
  input x0 , x1 , x2 ;
  output y0 ;
  AO21x1_ASAP7_75t_R  g0( .A1 (x0), .A2 (x1), .B (x2), .Y (y0) );
endmodule
