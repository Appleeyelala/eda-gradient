module g006_c00_m1 ( pi0, pi1, pi2, pi3, pi4, y );
  input pi0, pi1, pi2, pi3, pi4;
  output y;
  wire w_3_1;
  assign w_3_1 = ~(pi2);
  wire w_6_1;
  assign w_6_1 = ~(pi1 & w_3_1);
  wire w_7_0;
  assign w_7_0 = ~(pi3 | w_6_1);
  wire w_1_1;
  assign w_1_1 = ~(pi0);
  wire w_9_0;
  assign w_9_0 = ~(((pi4 & w_7_0) | w_1_1));
  assign y = w_9_0;
endmodule
