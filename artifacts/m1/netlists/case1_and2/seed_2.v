module case1_and2_m1 ( pi0, pi1, y );
  input pi0, pi1;
  output y;
  wire w_3_0;
  assign w_3_0 = (pi0 & pi1);
  assign y = w_3_0;
endmodule
