module g007_c02_m1 ( pi0, pi1, pi2, pi3, pi4, pi5, y );
  input pi0, pi1, pi2, pi3, pi4, pi5;
  output y;
  wire w_4_1;
  assign w_4_1 = ~(pi3);
  wire w_9_0;
  assign w_9_0 = ((pi1 & pi2) | pi0);
  wire w_11_0;
  assign w_11_0 = ((pi0 | w_4_1) & w_9_0);
  wire w_13_0;
  assign w_13_0 = ((pi0 | pi4) & w_11_0);
  wire w_15_1;
  assign w_15_1 = ~(((pi0 | pi5) & w_13_0));
  assign y = w_15_1;
endmodule
