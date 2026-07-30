module g016_c02_m0 ( pi0, pi1, pi2, pi3, pi4, y );
  input pi0, pi1, pi2, pi3, pi4;
  output y;
  wire w_12_1;
  wire w_10_1;
  wire w_8_1;
  wire w_3_1;
  assign w_3_1 = ~(pi2);
  assign w_8_1 = ((pi1|w_3_1)&pi0);
  assign w_10_1 = ((pi0&pi3)|w_8_1);
  assign w_12_1 = ((pi0&pi4)|w_10_1);
  assign y = w_12_1;
endmodule
