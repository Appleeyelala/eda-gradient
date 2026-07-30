module g031_c03_m0 ( pi0, pi1, pi2, pi3, pi4, y );
  input pi0, pi1, pi2, pi3, pi4;
  output y;
  wire w_12_0;
  wire w_1_1;
  assign w_1_1 = ~(pi0);
  wire w_11_0;
  wire w_10_0;
  wire w_5_1;
  assign w_5_1 = ~(pi4);
  assign w_10_0 = ((pi3&w_5_1)|w_1_1);
  assign w_11_0 = ((w_1_1|pi2)&w_10_0);
  assign w_12_0 = ((w_1_1|pi1)&w_11_0);
  assign y = w_12_0;
endmodule
