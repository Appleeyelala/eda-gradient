module g033_c03_m1 ( pi0, pi1, pi2, pi3, pi4, pi5, pi6, y );
  input pi0, pi1, pi2, pi3, pi4, pi5, pi6;
  output y;
  wire w_3_1;
  assign w_3_1 = ~(pi2);
  wire w_6_1;
  assign w_6_1 = ~(pi5);
  wire w_14_1;
  assign w_14_1 = ((w_6_1 | pi6) & pi0);
  wire w_15_1;
  assign w_15_1 = ((pi0 & pi4) | w_14_1);
  wire w_16_1;
  assign w_16_1 = ((pi0 & pi3) | w_15_1);
  wire w_17_1;
  assign w_17_1 = ((pi0 & w_3_1) | w_16_1);
  wire w_18_0;
  assign w_18_0 = ~(((pi0 & pi1) | w_17_1));
  assign y = w_18_0;
endmodule
