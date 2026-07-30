module g013_c04_m0 ( pi0, pi1, pi2, pi3, pi4, pi5, pi6, y );
  input pi0, pi1, pi2, pi3, pi4, pi5, pi6;
  output y;
  wire w_14_1;
  wire w_12_1;
  wire w_11_0;
  wire w_10_1;
  wire w_9_0;
  wire w_6_1;
  assign w_6_1 = ~(pi5);
  assign w_9_0 = (w_6_1&pi6);
  assign w_10_1 = ~(pi4&w_9_0);
  assign w_11_0 = ~(pi3|w_10_1);
  assign w_12_1 = ~(pi2&w_11_0);
  wire w_1_1;
  assign w_1_1 = ~(pi0);
  assign w_14_1 = ((pi1|w_12_1)&w_1_1);
  assign y = w_14_1;
endmodule
