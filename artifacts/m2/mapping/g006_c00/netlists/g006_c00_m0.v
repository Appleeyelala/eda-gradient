module g006_c00_m0 ( pi0, pi1, pi2, pi3, pi4, y );
  input pi0, pi1, pi2, pi3, pi4;
  output y;
  wire w_9_0;
  wire w_5_1;
  assign w_5_1 = ~(pi4);
  wire w_7_1;
  wire w_6_1;
  wire w_3_1;
  assign w_3_1 = ~(pi2);
  assign w_6_1 = ~(pi1&w_3_1);
  assign w_7_1 = (pi3|w_6_1);
  assign w_9_0 = ((w_5_1|w_7_1)&pi0);
  assign y = w_9_0;
endmodule
