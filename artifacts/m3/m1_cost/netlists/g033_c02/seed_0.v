module g033_c02_m1 ( pi0, pi1, pi2, pi3, pi4, pi5, pi6, y );
  input pi0, pi1, pi2, pi3, pi4, pi5, pi6;
  output y;
  wire w_6_1;
  assign w_6_1 = ~(pi5);
  wire w_3_1;
  assign w_3_1 = ~(pi2);
  wire w_10_1;
  assign w_10_1 = ((pi1 | w_3_1) & pi0);
  wire w_12_1;
  assign w_12_1 = ((pi0 & pi3) | w_10_1);
  wire w_14_1;
  assign w_14_1 = ((pi0 & pi4) | w_12_1);
  wire w_16_1;
  assign w_16_1 = ((pi0 & w_6_1) | w_14_1);
  wire w_18_0;
  assign w_18_0 = ~(((pi0 & pi6) | w_16_1));
  assign y = w_18_0;
endmodule
