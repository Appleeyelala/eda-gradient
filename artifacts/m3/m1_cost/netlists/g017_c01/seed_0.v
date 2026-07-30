module g017_c01_m1 ( pi0, pi1, pi2, pi3, pi4, pi5, y );
  input pi0, pi1, pi2, pi3, pi4, pi5;
  output y;
  wire w_2_1;
  assign w_2_1 = ~(pi1);
  wire w_5_1;
  assign w_5_1 = ~(pi4);
  wire w_7_0;
  assign w_7_0 = (w_5_1 & pi5);
  wire w_8_1;
  assign w_8_1 = ~(pi3 & w_7_0);
  wire w_9_0;
  assign w_9_0 = ~(pi2 | w_8_1);
  wire w_11_0;
  assign w_11_0 = ~(((w_2_1 & w_9_0) | pi0));
  assign y = w_11_0;
endmodule
