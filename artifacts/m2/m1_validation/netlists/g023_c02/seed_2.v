module g023_c02_m1 ( pi0, pi1, pi2, pi3, pi4, pi5, pi6, y );
  input pi0, pi1, pi2, pi3, pi4, pi5, pi6;
  output y;
  wire w_5_1;
  assign w_5_1 = ~(pi4);
  wire w_1_1;
  assign w_1_1 = ~(pi0);
  wire w_10_1;
  assign w_10_1 = ~(((pi1 & pi2) | w_1_1));
  wire w_12_1;
  assign w_12_1 = ((pi0 & pi3) | w_10_1);
  wire w_14_1;
  assign w_14_1 = ((pi0 & w_5_1) | w_12_1);
  wire w_16_1;
  assign w_16_1 = ((pi0 & pi5) | w_14_1);
  wire w_18_0;
  assign w_18_0 = ~(((pi0 & pi6) | w_16_1));
  assign y = w_18_0;
endmodule
