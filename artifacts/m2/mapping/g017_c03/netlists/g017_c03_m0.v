module g017_c03_m0 ( pi0, pi1, pi2, pi3, pi4, pi5, y );
  input pi0, pi1, pi2, pi3, pi4, pi5;
  output y;
  wire w_15_1;
  wire w_1_1;
  assign w_1_1 = ~(pi0);
  wire w_14_1;
  wire w_13_1;
  wire w_13_0;
  wire w_12_0;
  wire w_5_1;
  assign w_5_1 = ~(pi4);
  assign w_12_0 = ((w_5_1&pi5)|pi0);
  assign w_13_0 = ((pi0|pi3)&w_12_0);
  assign w_13_1 = ~(w_13_0);
  assign w_14_1 = ((w_1_1&pi2)|w_13_1);
  assign w_15_1 = ((w_1_1&pi1)|w_14_1);
  assign y = w_15_1;
endmodule
