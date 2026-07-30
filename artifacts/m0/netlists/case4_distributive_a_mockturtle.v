module top( x0 , x1 , x2 , y0 );
  input x0 , x1 , x2 ;
  output y0 ;
  OA21x2_ASAP7_75t_R  g0( .A1 (x1), .A2 (x2), .B (x0), .Y (y0) );
endmodule
