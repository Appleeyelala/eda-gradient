module g003_c04_m0 ( pi0, pi1, pi2, pi3, pi4, pi5, pi6, y );
  input pi0, pi1, pi2, pi3, pi4, pi5, pi6;
  output y;
  wire w_14_1;
  wire w_14_0;
  wire w_12_0;
  wire w_11_1;
  wire w_4_1;
  assign w_4_1 = ~(pi3);
  wire w_10_0;
  wire w_9_1;
  assign w_9_1 = ~(pi5&pi6);
  assign w_10_0 = ~(pi4|w_9_1);
  assign w_11_1 = ~(w_4_1&w_10_0);
  assign w_12_0 = ~(pi2|w_11_1);
  assign w_14_0 = ((pi1&w_12_0)|pi0);
  assign w_14_1 = ~(w_14_0);
  assign y = w_14_1;
endmodule
