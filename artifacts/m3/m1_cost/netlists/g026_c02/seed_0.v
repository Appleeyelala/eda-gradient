module g026_c02_m1 ( pi0, pi1, pi2, pi3, pi4, y );
  input pi0, pi1, pi2, pi3, pi4;
  output y;
  wire w_5_1;
  assign w_5_1 = ~(pi4);
  wire w_4_1;
  assign w_4_1 = ~(pi3);
  wire w_8_0;
  assign w_8_0 = ((pi1 & pi2) | pi0);
  wire w_10_0;
  assign w_10_0 = ((pi0 | w_4_1) & w_8_0);
  wire w_12_0;
  assign w_12_0 = ((pi0 | w_5_1) & w_10_0);
  assign y = w_12_0;
endmodule
