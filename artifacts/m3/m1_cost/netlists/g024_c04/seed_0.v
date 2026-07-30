module g024_c04_m1 ( pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7, y );
  input pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7;
  output y;
  wire w_2_1;
  assign w_2_1 = ~(pi1);
  wire w_10_0;
  assign w_10_0 = (pi6 & pi7);
  wire w_11_0;
  assign w_11_0 = (pi5 & w_10_0);
  wire w_12_1;
  assign w_12_1 = ~(pi4 & w_11_0);
  wire w_13_1;
  assign w_13_1 = (pi3 | w_12_1);
  wire w_14_0;
  assign w_14_0 = ~(pi2 | w_13_1);
  wire w_16_0;
  assign w_16_0 = ((w_2_1 & w_14_0) | pi0);
  assign y = w_16_0;
endmodule
