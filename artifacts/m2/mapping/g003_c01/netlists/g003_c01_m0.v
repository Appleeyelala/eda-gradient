module g003_c01_m0 ( pi0, pi1, pi2, pi3, pi4, pi5, pi6, y );
  input pi0, pi1, pi2, pi3, pi4, pi5, pi6;
  output y;
  wire w_13_0;
  wire w_12_0;
  wire w_11_0;
  wire w_10_1;
  wire w_4_1;
  assign w_4_1 = ~(pi3);
  wire w_9_0;
  wire w_8_1;
  assign w_8_1 = ~(pi5&pi6);
  assign w_9_0 = ~(pi4|w_8_1);
  assign w_10_1 = ~(w_4_1&w_9_0);
  assign w_11_0 = ~(pi2|w_10_1);
  assign w_12_0 = (pi1&w_11_0);
  assign w_13_0 = ~(pi0|w_12_0);
  assign y = w_13_0;
endmodule
