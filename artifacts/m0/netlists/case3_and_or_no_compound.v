module case3_and_or_m0 ( a, b, c, y );
  input a, b, c;
  output y;
  wire w_5_1;
  wire w_4_0;
  assign w_4_0 = (a&b);
  assign w_5_1 = (c|w_4_0);
  assign y = w_5_1;
endmodule
