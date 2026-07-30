module g031_c03_m1 ( pi0, pi1, pi2, pi3, pi4, y );
  input pi0, pi1, pi2, pi3, pi4;
  output y;
  wire w_2_1;
  assign w_2_1 = ~(pi1);
  wire w_3_1;
  assign w_3_1 = ~(pi2);
  wire w_4_1;
  assign w_4_1 = ~(pi3);
  wire w_10_1;
  assign w_10_1 = ((w_4_1 | pi4) & pi0);
  wire w_11_1;
  assign w_11_1 = ((pi0 & w_3_1) | w_10_1);
  wire w_12_0;
  assign w_12_0 = ~(((pi0 & w_2_1) | w_11_1));
  assign y = w_12_0;
endmodule
