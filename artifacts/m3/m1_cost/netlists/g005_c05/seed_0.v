module g005_c05_m1 ( pi0, pi1, pi2, pi3, y );
  input pi0, pi1, pi2, pi3;
  output y;
  wire w_2_1;
  assign w_2_1 = ~(pi1);
  wire w_5_0;
  assign w_5_0 = (w_2_1 & pi2);
  wire w_8_1;
  assign w_8_1 = ~(((pi3 & w_5_0) | pi0));
  assign y = w_8_1;
endmodule
