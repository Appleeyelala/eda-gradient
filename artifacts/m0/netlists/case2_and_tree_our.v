module case2_and_tree_m0 ( a, b, c, y );
  input a, b, c;
  output y;
  wire w_5_0;
  wire w_4_0;
  assign w_4_0 = (a&b);
  assign w_5_0 = (c&w_4_0);
  assign y = w_5_0;
endmodule
