module g021_c03_m0 ( pi0, pi1, pi2, pi3, pi4, y );
  input pi0, pi1, pi2, pi3, pi4;
  output y;
  wire w_12_0;
  wire w_6_0;
  assign w_6_0 = (pi0&pi1);
  wire w_11_1;
  wire w_10_1;
  assign w_10_1 = ((pi3|pi4)&pi0);
  assign w_11_1 = ((pi0&pi2)|w_10_1);
  assign w_12_0 = ~(w_6_0|w_11_1);
  assign y = w_12_0;
endmodule
