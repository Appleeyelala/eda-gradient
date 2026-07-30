module g006_c03_m1 ( pi0, pi1, pi2, pi3, pi4, y );
  input pi0, pi1, pi2, pi3, pi4;
  output y;
  wire w_2_1;
  assign w_2_1 = ~(pi1);
  wire w_5_1;
  assign w_5_1 = ~(pi4);
  wire w_10_1;
  assign w_10_1 = ((pi3 | w_5_1) & pi0);
  wire w_11_1;
  assign w_11_1 = ((pi0 & pi2) | w_10_1);
  wire w_12_1;
  assign w_12_1 = ((pi0 & w_2_1) | w_11_1);
  assign y = w_12_1;
endmodule
