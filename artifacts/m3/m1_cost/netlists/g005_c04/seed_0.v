module g005_c04_m1 ( pi0, pi1, pi2, pi3, y );
  input pi0, pi1, pi2, pi3;
  output y;
  wire w_6_1;
  assign w_6_1 = ~(pi2 & pi3);
  wire w_1_1;
  assign w_1_1 = ~(pi0);
  wire w_8_1;
  assign w_8_1 = ((pi1 | w_6_1) & w_1_1);
  assign y = w_8_1;
endmodule
