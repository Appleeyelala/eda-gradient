module g035_c03_m1 ( pi0, pi1, pi2, pi3, y );
  input pi0, pi1, pi2, pi3;
  output y;
  wire w_1_1;
  assign w_1_1 = ~(pi0);
  wire w_3_1;
  assign w_3_1 = ~(pi2);
  wire w_8_0;
  assign w_8_0 = ((w_3_1 & pi3) | w_1_1);
  wire w_9_0;
  assign w_9_0 = ((w_1_1 | pi1) & w_8_0);
  assign y = w_9_0;
endmodule
