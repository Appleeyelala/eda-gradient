module g022_c03_m1 ( pi0, pi1, pi2, pi3, pi4, pi5, y );
  input pi0, pi1, pi2, pi3, pi4, pi5;
  output y;
  wire w_3_1;
  assign w_3_1 = ~(pi2);
  wire w_12_0;
  assign w_12_0 = ((pi4 & pi5) | pi0);
  wire w_13_0;
  assign w_13_0 = ((pi0 | pi3) & w_12_0);
  wire w_14_0;
  assign w_14_0 = ((pi0 | w_3_1) & w_13_0);
  wire w_15_0;
  assign w_15_0 = ((pi0 | pi1) & w_14_0);
  assign y = w_15_0;
endmodule
