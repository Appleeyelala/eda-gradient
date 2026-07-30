module g018_c00_m1 ( pi0, pi1, pi2, pi3, pi4, pi5, pi6, y );
  input pi0, pi1, pi2, pi3, pi4, pi5, pi6;
  output y;
  wire w_6_1;
  assign w_6_1 = ~(pi5);
  wire w_8_0;
  assign w_8_0 = (pi1 & pi2);
  wire w_9_1;
  assign w_9_1 = ~(pi3 & w_8_0);
  wire w_10_0;
  assign w_10_0 = ~(pi4 | w_9_1);
  wire w_11_1;
  assign w_11_1 = ~(w_6_1 & w_10_0);
  wire w_13_0;
  assign w_13_0 = ((pi6 | w_11_1) & pi0);
  assign y = w_13_0;
endmodule
