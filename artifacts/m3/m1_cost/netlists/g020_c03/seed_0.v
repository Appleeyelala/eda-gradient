module g020_c03_m1 ( pi0, pi1, pi2, pi3, y );
  input pi0, pi1, pi2, pi3;
  output y;
  wire w_2_1;
  assign w_2_1 = ~(pi1);
  wire w_4_1;
  assign w_4_1 = ~(pi3);
  wire w_8_0;
  assign w_8_0 = ((pi2 & w_4_1) | pi0);
  wire w_9_0;
  assign w_9_0 = ((pi0 | w_2_1) & w_8_0);
  assign y = w_9_0;
endmodule
