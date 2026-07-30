module g013_c05_m0 ( pi0, pi1, pi2, pi3, pi4, pi5, pi6, y );
  input pi0, pi1, pi2, pi3, pi4, pi5, pi6;
  output y;
  wire w_14_1;
  wire w_14_0;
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
  assign w_14_0 = ((pi6&w_11_0)|pi0);
  assign w_14_1 = ~(w_14_0);
  assign y = w_14_1;
endmodule
