module g006_c05_m1 ( pi0, pi1, pi2, pi3, pi4, y );
  input pi0, pi1, pi2, pi3, pi4;
  output y;
  wire w_5_1;
  assign w_5_1 = ~(pi4);
  wire w_3_1;
  assign w_3_1 = ~(pi2);
  wire w_6_1;
  assign w_6_1 = ~(pi1 & w_3_1);
  wire w_8_0;
  assign w_8_0 = ((pi3 | w_6_1) & pi0);
  wire w_10_1;
  assign w_10_1 = ((pi0 & w_5_1) | w_8_0);
  assign y = w_10_1;
endmodule
