module case3_and_or_m0 ( a, b, c, y );
  input a, b, c;
  output y;
  wire w_5_1;
  assign w_5_1 = ((a&b)|c);
  assign y = w_5_1;
endmodule
