module g028_c01_m1 ( pi0, pi1, pi2, pi3, pi4, pi5, pi6, y );
  input pi0, pi1, pi2, pi3, pi4, pi5, pi6;
  output y;
  wire w_2_1;
  assign w_2_1 = ~(pi1);
  wire w_6_1;
  assign w_6_1 = ~(pi5);
  wire w_8_0;
  assign w_8_0 = (w_6_1 & pi6);
  wire w_9_0;
  assign w_9_0 = (pi4 & w_8_0);
  wire w_10_0;
  assign w_10_0 = (pi3 & w_9_0);
  wire w_11_0;
  assign w_11_0 = (pi2 & w_10_0);
  wire w_13_1;
  assign w_13_1 = ((w_2_1 & w_11_0) | pi0);
  assign y = w_13_1;
endmodule
