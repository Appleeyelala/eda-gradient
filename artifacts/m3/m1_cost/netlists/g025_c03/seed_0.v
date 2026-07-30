module g025_c03_m1 ( pi0, pi1, pi2, pi3, y );
  input pi0, pi1, pi2, pi3;
  output y;
  wire w_1_1;
  assign w_1_1 = ~(pi0);
  wire w_8_1;
  assign w_8_1 = ~(((pi2 & pi3) | w_1_1));
  wire w_9_0;
  assign w_9_0 = ~(((pi0 & pi1) | w_8_1));
  assign y = w_9_0;
endmodule
