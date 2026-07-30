module g004_c04_m1 ( pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7, y );
  input pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7;
  output y;
  wire w_6_1;
  assign w_6_1 = ~(pi5);
  wire w_10_0;
  assign w_10_0 = ~(pi6 | pi7);
  wire w_11_1;
  assign w_11_1 = ~(w_6_1 & w_10_0);
  wire w_12_0;
  assign w_12_0 = ~(pi4 | w_11_1);
  wire w_13_1;
  assign w_13_1 = ~(pi3 & w_12_0);
  wire w_15_0;
  assign w_15_0 = ((pi2 | w_13_1) & pi0);
  wire w_16_1;
  assign w_16_1 = ((pi0 & pi1) | w_15_0);
  assign y = w_16_1;
endmodule
