module g037_c04_m0 ( pi0, pi1, pi2, pi3, pi4, pi5, y );
  input pi0, pi1, pi2, pi3, pi4, pi5;
  output y;
  wire w_12_0;
  wire w_2_1;
  assign w_2_1 = ~(pi1);
  wire w_10_0;
  wire w_9_1;
  wire w_8_1;
  wire w_6_1;
  assign w_6_1 = ~(pi5);
  assign w_8_1 = ~(pi4&w_6_1);
  assign w_9_1 = (pi3|w_8_1);
  assign w_10_0 = ~(pi2|w_9_1);
  wire w_1_1;
  assign w_1_1 = ~(pi0);
  assign w_12_0 = ((w_2_1&w_10_0)|w_1_1);
  assign y = w_12_0;
endmodule
