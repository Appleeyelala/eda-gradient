module case2_and_tree_m1 ( pi0, pi1, pi2, y );
  input pi0, pi1, pi2;
  output y;
  wire w_4_0;
  assign w_4_0 = (pi0 & pi1);
  wire w_5_0;
  assign w_5_0 = (pi2 & w_4_0);
  assign y = w_5_0;
endmodule
