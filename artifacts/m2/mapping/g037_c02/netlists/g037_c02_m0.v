module g037_c02_m0 ( pi0, pi1, pi2, pi3, pi4, pi5, y );
  input pi0, pi1, pi2, pi3, pi4, pi5;
  output y;
  wire w_15_0;
  wire w_13_1;
  wire w_5_1;
  assign w_5_1 = ~(pi4);
  wire w_11_1;
  wire w_9_1;
  assign w_9_1 = ((pi1|pi2)&pi0);
  assign w_11_1 = ((pi0&pi3)|w_9_1);
  assign w_13_1 = ((pi0&w_5_1)|w_11_1);
  wire w_14_0;
  assign w_14_0 = (pi0&pi5);
  assign w_15_0 = ~(w_13_1|w_14_0);
  assign y = w_15_0;
endmodule
