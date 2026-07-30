module g027_c01_m1 ( pi0, pi1, pi2, pi3, pi4, pi5, y );
  input pi0, pi1, pi2, pi3, pi4, pi5;
  output y;
  wire w_4_1;
  assign w_4_1 = ~(pi3);
  wire w_7_0;
  assign w_7_0 = ~(pi4 | pi5);
  wire w_8_1;
  assign w_8_1 = ~(w_4_1 & w_7_0);
  wire w_9_0;
  assign w_9_0 = ~(pi2 | w_8_1);
  wire w_1_1;
  assign w_1_1 = ~(pi0);
  wire w_11_1;
  assign w_11_1 = ((pi1 & w_9_0) | w_1_1);
  assign y = w_11_1;
endmodule
