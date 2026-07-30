module case5_distributive_b_m0 ( a, b, c, y );
  input a, b, c;
  output y;
  wire w_5_0;
  assign w_5_0 = ((b|c)&a);
  assign y = w_5_0;
endmodule
