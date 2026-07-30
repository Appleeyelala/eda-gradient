module g012_c02_m1 ( pi0, pi1, pi2, pi3, pi4, pi5, y );
  input pi0, pi1, pi2, pi3, pi4, pi5;
  output y;
  wire w_6_1;
  assign w_6_1 = ~(pi5);
  wire w_5_1;
  assign w_5_1 = ~(pi4);
  wire w_9_1;
  assign w_9_1 = ((pi1 | pi2) & pi0);
  wire w_11_1;
  assign w_11_1 = ((pi0 & pi3) | w_9_1);
  wire w_13_1;
  assign w_13_1 = ((pi0 & w_5_1) | w_11_1);
  wire w_15_1;
  assign w_15_1 = ((pi0 & w_6_1) | w_13_1);
  assign y = w_15_1;
endmodule
