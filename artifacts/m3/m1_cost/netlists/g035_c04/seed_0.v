module g035_c04_m1 ( pi0, pi1, pi2, pi3, y );
  input pi0, pi1, pi2, pi3;
  output y;
  wire w_4_1;
  assign w_4_1 = ~(pi3);
  wire w_6_0;
  assign w_6_0 = ~(pi2 | w_4_1);
  wire w_1_1;
  assign w_1_1 = ~(pi0);
  wire w_8_0;
  assign w_8_0 = ((pi1 & w_6_0) | w_1_1);
  assign y = w_8_0;
endmodule
