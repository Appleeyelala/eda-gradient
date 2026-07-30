module g047_c01_m1 ( pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7, y );
  input pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7;
  output y;
  wire w_8_1;
  assign w_8_1 = ~(pi7);
  wire w_12_1;
  assign w_12_1 = ~(pi6 & w_8_1);
  wire w_13_0;
  assign w_13_0 = ~(pi5 | w_12_1);
  wire w_14_0;
  assign w_14_0 = (pi4 & w_13_0);
  wire w_9_0;
  assign w_9_0 = ~(pi1 | pi2);
  wire w_11_0;
  assign w_11_0 = ~(((pi3 & w_9_0) | pi0));
  wire w_16_1;
  assign w_16_1 = ((pi0 & w_14_0) | w_11_0);
  assign y = w_16_1;
endmodule
