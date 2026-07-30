module g028_c04_m1 ( pi0, pi1, pi2, pi3, pi4, pi5, pi6, y );
  input pi0, pi1, pi2, pi3, pi4, pi5, pi6;
  output y;
  wire w_2_1;
  assign w_2_1 = ~(pi1);
  wire w_7_1;
  assign w_7_1 = ~(pi6);
  wire w_9_0;
  assign w_9_0 = ~(pi5 | w_7_1);
  wire w_10_0;
  assign w_10_0 = (pi4 & w_9_0);
  wire w_11_0;
  assign w_11_0 = (pi3 & w_10_0);
  wire w_12_0;
  assign w_12_0 = (pi2 & w_11_0);
  wire w_14_0;
  assign w_14_0 = ((w_2_1 & w_12_0) | pi0);
  assign y = w_14_0;
endmodule
