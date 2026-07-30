module g001_c02_m0 ( pi0, pi1, pi2, pi3, pi4, y );
  input pi0, pi1, pi2, pi3, pi4;
  output y;
  wire w_12_1;
  wire w_12_0;
  wire w_10_0;
  wire w_8_0;
  wire w_2_1;
  assign w_2_1 = ~(pi1);
  wire w_3_1;
  assign w_3_1 = ~(pi2);
  assign w_8_0 = ((w_2_1&w_3_1)|pi0);
  assign w_10_0 = ((pi0|pi3)&w_8_0);
  assign w_12_0 = ((pi0|pi4)&w_10_0);
  assign w_12_1 = ~(w_12_0);
  assign y = w_12_1;
endmodule
