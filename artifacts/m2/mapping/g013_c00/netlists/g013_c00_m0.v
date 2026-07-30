module g013_c00_m0 ( pi0, pi1, pi2, pi3, pi4, pi5, pi6, y );
  input pi0, pi1, pi2, pi3, pi4, pi5, pi6;
  output y;
  wire w_13_0;
  wire w_12_0;
  wire w_11_0;
  wire w_10_1;
  wire w_9_0;
  wire w_8_1;
  wire w_2_1;
  assign w_2_1 = ~(pi1);
  assign w_8_1 = ~(w_2_1&pi2);
  assign w_9_0 = ~(pi3|w_8_1);
  assign w_10_1 = ~(pi4&w_9_0);
  assign w_11_0 = ~(pi5|w_10_1);
  assign w_12_0 = (pi6&w_11_0);
  assign w_13_0 = ~(pi0|w_12_0);
  assign y = w_13_0;
endmodule
