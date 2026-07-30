module g027_c05_m1 ( pi0, pi1, pi2, pi3, pi4, pi5, y );
  input pi0, pi1, pi2, pi3, pi4, pi5;
  output y;
  wire w_3_1;
  assign w_3_1 = ~(pi2);
  wire w_7_1;
  assign w_7_1 = ~(pi1 & w_3_1);
  wire w_8_1;
  assign w_8_1 = (pi3 | w_7_1);
  wire w_10_0;
  assign w_10_0 = ((pi4 | w_8_1) & pi0);
  wire w_12_0;
  assign w_12_0 = ~(((pi0 & pi5) | w_10_0));
  assign y = w_12_0;
endmodule
