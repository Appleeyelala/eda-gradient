module case6_shared_m0 ( a, b, c, d, e, f, y );
  input a, b, c, d, e, f;
  output y;
  wire w_12_1;
  wire w_9_0;
  wire w_7_0;
  assign w_7_0 = (a&b);
  assign w_9_0 = (d&w_7_0);
  wire w_10_0;
  wire w_8_0;
  assign w_8_0 = (c&w_7_0);
  assign w_10_0 = (e&w_8_0);
  assign w_12_1 = ((f&w_9_0)|w_10_0);
  assign y = w_12_1;
endmodule
