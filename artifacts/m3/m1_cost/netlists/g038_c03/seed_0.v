module g038_c03_m1 ( pi0, pi1, pi2, pi3, pi4, pi5, pi6, y );
  input pi0, pi1, pi2, pi3, pi4, pi5, pi6;
  output y;
  wire w_3_1;
  assign w_3_1 = ~(pi2);
  wire w_5_1;
  assign w_5_1 = ~(pi4);
  wire w_14_0;
  assign w_14_0 = ((pi5 & pi6) | pi0);
  wire w_15_0;
  assign w_15_0 = ((pi0 | w_5_1) & w_14_0);
  wire w_16_0;
  assign w_16_0 = ((pi0 | pi3) & w_15_0);
  wire w_17_0;
  assign w_17_0 = ((pi0 | w_3_1) & w_16_0);
  wire w_18_0;
  assign w_18_0 = ((pi0 | pi1) & w_17_0);
  assign y = w_18_0;
endmodule
