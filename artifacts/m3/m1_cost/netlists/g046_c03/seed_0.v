module g046_c03_m1 ( pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7, y );
  input pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7;
  output y;
  wire w_9_0;
  assign w_9_0 = ~(pi2 | pi3);
  wire w_10_1;
  assign w_10_1 = ~(pi1 & w_9_0);
  wire w_12_1;
  assign w_12_1 = (pi4 | pi5);
  wire w_13_0;
  assign w_13_0 = ~(pi6 | w_12_1);
  wire w_14_1;
  assign w_14_1 = ~(pi7 & w_13_0);
  wire w_15_0;
  assign w_15_0 = ~(pi0 | w_14_1);
  wire w_16_1;
  assign w_16_1 = ((pi0 & w_10_1) | w_15_0);
  assign y = w_16_1;
endmodule
