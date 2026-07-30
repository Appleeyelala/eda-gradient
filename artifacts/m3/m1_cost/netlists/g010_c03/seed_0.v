module g010_c03_m1 ( pi0, pi1, pi2, pi3, y );
  input pi0, pi1, pi2, pi3;
  output y;
  wire w_2_1;
  assign w_2_1 = ~(pi1);
  wire w_3_1;
  assign w_3_1 = ~(pi2);
  wire w_8_1;
  assign w_8_1 = ((w_3_1 | pi3) & pi0);
  wire w_9_1;
  assign w_9_1 = ((pi0 & w_2_1) | w_8_1);
  assign y = w_9_1;
endmodule
