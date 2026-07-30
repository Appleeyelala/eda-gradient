module g034_c02_m1 ( pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7, y );
  input pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7;
  output y;
  wire w_8_1;
  assign w_8_1 = ~(pi7);
  wire w_11_0;
  assign w_11_0 = ((pi1 & pi2) | pi0);
  wire w_13_0;
  assign w_13_0 = ((pi0 | pi3) & w_11_0);
  wire w_15_0;
  assign w_15_0 = ((pi0 | pi4) & w_13_0);
  wire w_17_0;
  assign w_17_0 = ((pi0 | pi5) & w_15_0);
  wire w_19_0;
  assign w_19_0 = ((pi0 | pi6) & w_17_0);
  wire w_21_0;
  assign w_21_0 = ((pi0 | w_8_1) & w_19_0);
  assign y = w_21_0;
endmodule
