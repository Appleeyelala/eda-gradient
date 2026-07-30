module g027_c03_m0 ( pi0, pi1, pi2, pi3, pi4, pi5, y );
  input pi0, pi1, pi2, pi3, pi4, pi5;
  output y;
  wire w_15_0;
  wire w_7_0;
  wire w_2_1;
  assign w_2_1 = ~(pi1);
  assign w_7_0 = (pi0&w_2_1);
  wire w_14_1;
  wire w_13_1;
  wire w_12_1;
  assign w_12_1 = ((pi4|pi5)&pi0);
  assign w_13_1 = ((pi0&pi3)|w_12_1);
  assign w_14_1 = ((pi0&pi2)|w_13_1);
  assign w_15_0 = ~(w_7_0|w_14_1);
  assign y = w_15_0;
endmodule
