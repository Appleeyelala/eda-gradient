module g024_c01_m1 ( pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7, y );
  input pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7;
  output y;
  wire w_2_1;
  assign w_2_1 = ~(pi1);
  wire w_9_0;
  assign w_9_0 = (pi6 & pi7);
  wire w_10_0;
  assign w_10_0 = (pi5 & w_9_0);
  wire w_11_1;
  assign w_11_1 = ~(pi4 & w_10_0);
  wire w_12_1;
  assign w_12_1 = (pi3 | w_11_1);
  wire w_13_0;
  assign w_13_0 = ~(pi2 | w_12_1);
  wire w_15_1;
  assign w_15_1 = ((w_2_1 & w_13_0) | pi0);
  assign y = w_15_1;
endmodule
