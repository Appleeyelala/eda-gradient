module g010_c04_m0 ( pi0, pi1, pi2, pi3, y );
  input pi0, pi1, pi2, pi3;
  output y;
  wire w_8_1;
  wire w_2_1;
  assign w_2_1 = ~(pi1);
  wire w_6_1;
  wire w_4_1;
  assign w_4_1 = ~(pi3);
  assign w_6_1 = ~(pi2&w_4_1);
  assign w_8_1 = ((w_2_1|w_6_1)&pi0);
  assign y = w_8_1;
endmodule
