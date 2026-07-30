module g031_c04_m0 ( pi0, pi1, pi2, pi3, pi4, y );
  input pi0, pi1, pi2, pi3, pi4;
  output y;
  wire w_10_0;
  wire w_8_0;
  wire w_7_0;
  wire w_5_1;
  assign w_5_1 = ~(pi4);
  assign w_7_0 = (pi3&w_5_1);
  assign w_8_0 = (pi2&w_7_0);
  wire w_1_1;
  assign w_1_1 = ~(pi0);
  assign w_10_0 = ((pi1&w_8_0)|w_1_1);
  assign y = w_10_0;
endmodule
