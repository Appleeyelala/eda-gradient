module g000_c05_m1 ( pi0, pi1, pi2, pi3, y );
  input pi0, pi1, pi2, pi3;
  output y;
  wire w_3_1;
  assign w_3_1 = ~(pi2);
  wire w_6_0;
  assign w_6_0 = ((pi1 | w_3_1) & pi0);
  wire w_8_1;
  assign w_8_1 = ((pi0 & pi3) | w_6_0);
  assign y = w_8_1;
endmodule
