module g045_c01_m0 ( pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7, y );
  input pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7;
  output y;
  wire w_16_1;
  wire w_14_0;
  wire w_13_1;
  wire w_12_1;
  assign w_12_1 = ~(pi6&pi7);
  assign w_13_1 = (pi5|w_12_1);
  assign w_14_0 = ~(pi4|w_13_1);
  wire w_11_0;
  wire w_10_0;
  wire w_9_0;
  assign w_9_0 = (pi1&pi2);
  assign w_10_0 = (pi3&w_9_0);
  assign w_11_0 = ~(pi0|w_10_0);
  assign w_16_1 = ((pi0&w_14_0)|w_11_0);
  assign y = w_16_1;
endmodule
