module g018_c05_m1 ( pi0, pi1, pi2, pi3, pi4, pi5, pi6, y );
  input pi0, pi1, pi2, pi3, pi4, pi5, pi6;
  output y;
  wire w_8_0;
  assign w_8_0 = (pi1 & pi2);
  wire w_9_1;
  assign w_9_1 = ~(pi3 & w_8_0);
  wire w_10_1;
  assign w_10_1 = (pi4 | w_9_1);
  wire w_12_0;
  assign w_12_0 = ((pi5 | w_10_1) & pi0);
  wire w_14_1;
  assign w_14_1 = ((pi0 & pi6) | w_12_0);
  assign y = w_14_1;
endmodule
