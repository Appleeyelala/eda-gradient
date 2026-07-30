module g030_c05_m1 ( pi0, pi1, pi2, pi3, y );
  input pi0, pi1, pi2, pi3;
  output y;
  wire w_4_1;
  assign w_4_1 = ~(pi3);
  wire w_3_1;
  assign w_3_1 = ~(pi2);
  wire w_5_0;
  assign w_5_0 = (pi1 & w_3_1);
  wire w_8_0;
  assign w_8_0 = ((w_4_1 & w_5_0) | pi0);
  assign y = w_8_0;
endmodule
