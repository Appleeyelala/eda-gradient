module g007_c04_m1 ( pi0, pi1, pi2, pi3, pi4, pi5, y );
  input pi0, pi1, pi2, pi3, pi4, pi5;
  output y;
  wire w_8_1;
  assign w_8_1 = ~(pi4 & pi5);
  wire w_9_0;
  assign w_9_0 = ~(pi3 | w_8_1);
  wire w_10_0;
  assign w_10_0 = (pi2 & w_9_0);
  wire w_12_1;
  assign w_12_1 = ~(((pi1 & w_10_0) | pi0));
  assign y = w_12_1;
endmodule
