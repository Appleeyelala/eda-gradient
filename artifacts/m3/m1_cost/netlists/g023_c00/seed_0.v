module g023_c00_m1 ( pi0, pi1, pi2, pi3, pi4, pi5, pi6, y );
  input pi0, pi1, pi2, pi3, pi4, pi5, pi6;
  output y;
  wire w_7_1;
  assign w_7_1 = ~(pi6);
  wire w_8_1;
  assign w_8_1 = ~(pi1 & pi2);
  wire w_9_0;
  assign w_9_0 = ~(pi3 | w_8_1);
  wire w_10_1;
  assign w_10_1 = ~(pi4 & w_9_0);
  wire w_11_0;
  assign w_11_0 = ~(pi5 | w_10_1);
  wire w_1_1;
  assign w_1_1 = ~(pi0);
  wire w_13_1;
  assign w_13_1 = ((w_7_1 & w_11_0) | w_1_1);
  assign y = w_13_1;
endmodule
