module case4_distributive_a_m0 ( a, b, c, y );
  input a, b, c;
  output y;
  wire w_6_1;
  assign w_6_1 = ((b|c)&a);
  assign y = w_6_1;
endmodule
