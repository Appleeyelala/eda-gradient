module g035_c01_m1 ( pi0, pi1, pi2, pi3, y );
  input pi0, pi1, pi2, pi3;
  output y;
  wire w_3_1;
  assign w_3_1 = ~(pi2);
  wire w_5_0;
  assign w_5_0 = (w_3_1 & pi3);
  wire w_1_1;
  assign w_1_1 = ~(pi0);
  wire w_7_1;
  assign w_7_1 = ((pi1 & w_5_0) | w_1_1);
  assign y = w_7_1;
endmodule
