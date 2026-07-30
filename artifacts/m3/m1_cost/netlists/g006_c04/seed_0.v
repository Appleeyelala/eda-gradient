module g006_c04_m1 ( pi0, pi1, pi2, pi3, pi4, y );
  input pi0, pi1, pi2, pi3, pi4;
  output y;
  wire w_2_1;
  assign w_2_1 = ~(pi1);
  wire w_4_1;
  assign w_4_1 = ~(pi3);
  wire w_7_1;
  assign w_7_1 = ~(w_4_1 & pi4);
  wire w_9_0;
  assign w_9_0 = ((pi2 | w_7_1) & pi0);
  wire w_10_1;
  assign w_10_1 = ((pi0 & w_2_1) | w_9_0);
  assign y = w_10_1;
endmodule
