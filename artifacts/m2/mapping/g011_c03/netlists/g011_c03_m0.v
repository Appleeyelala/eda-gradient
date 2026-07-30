module g011_c03_m0 ( pi0, pi1, pi2, pi3, pi4, y );
  input pi0, pi1, pi2, pi3, pi4;
  output y;
  wire w_12_1;
  wire w_12_0;
  wire w_11_0;
  wire w_3_1;
  assign w_3_1 = ~(pi2);
  wire w_10_0;
  wire w_5_1;
  assign w_5_1 = ~(pi4);
  assign w_10_0 = ((pi3&w_5_1)|pi0);
  assign w_11_0 = ((pi0|w_3_1)&w_10_0);
  assign w_12_0 = ((pi0|pi1)&w_11_0);
  assign w_12_1 = ~(w_12_0);
  assign y = w_12_1;
endmodule
