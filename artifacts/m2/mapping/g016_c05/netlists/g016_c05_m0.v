module g016_c05_m0 ( pi0, pi1, pi2, pi3, pi4, y );
  input pi0, pi1, pi2, pi3, pi4;
  output y;
  wire w_10_1;
  wire w_8_0;
  wire w_6_1;
  wire w_2_1;
  assign w_2_1 = ~(pi1);
  assign w_6_1 = ~(w_2_1&pi2);
  assign w_8_0 = ((pi3|w_6_1)&pi0);
  assign w_10_1 = ((pi0&pi4)|w_8_0);
  assign y = w_10_1;
endmodule
