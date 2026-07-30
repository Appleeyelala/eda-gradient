module g007_c03_m0 ( pi0, pi1, pi2, pi3, pi4, pi5, y );
  input pi0, pi1, pi2, pi3, pi4, pi5;
  output y;
  wire w_15_1;
  wire w_15_0;
  wire w_14_0;
  wire w_13_0;
  wire w_4_1;
  assign w_4_1 = ~(pi3);
  wire w_12_0;
  assign w_12_0 = ((pi4&pi5)|pi0);
  assign w_13_0 = ((pi0|w_4_1)&w_12_0);
  assign w_14_0 = ((pi0|pi2)&w_13_0);
  assign w_15_0 = ((pi0|pi1)&w_14_0);
  assign w_15_1 = ~(w_15_0);
  assign y = w_15_1;
endmodule
