module g027_c04_m1 ( pi0, pi1, pi2, pi3, pi4, pi5, y );
  input pi0, pi1, pi2, pi3, pi4, pi5;
  output y;
  wire w_4_1;
  assign w_4_1 = ~(pi3);
  wire w_8_0;
  assign w_8_0 = ~(pi4 | pi5);
  wire w_9_1;
  assign w_9_1 = ~(w_4_1 & w_8_0);
  wire w_10_0;
  assign w_10_0 = ~(pi2 | w_9_1);
  wire w_1_1;
  assign w_1_1 = ~(pi0);
  wire w_12_0;
  assign w_12_0 = ((pi1 & w_10_0) | w_1_1);
  assign y = w_12_0;
endmodule
