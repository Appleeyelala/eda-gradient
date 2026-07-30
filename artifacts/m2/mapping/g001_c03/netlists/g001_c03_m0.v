module g001_c03_m0 ( pi0, pi1, pi2, pi3, pi4, y );
  input pi0, pi1, pi2, pi3, pi4;
  output y;
  wire w_12_1;
  wire w_1_1;
  assign w_1_1 = ~(pi0);
  wire w_11_1;
  wire w_10_1;
  wire w_10_0;
  assign w_10_0 = ((pi3&pi4)|pi0);
  assign w_10_1 = ~(w_10_0);
  assign w_11_1 = ((w_1_1&pi2)|w_10_1);
  assign w_12_1 = ((w_1_1&pi1)|w_11_1);
  assign y = w_12_1;
endmodule
