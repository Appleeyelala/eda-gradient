module g025_c04_m0 ( pi0, pi1, pi2, pi3, y );
  input pi0, pi1, pi2, pi3;
  output y;
  wire w_8_0;
  wire w_2_1;
  assign w_2_1 = ~(pi1);
  wire w_6_0;
  assign w_6_0 = (pi2&pi3);
  wire w_1_1;
  assign w_1_1 = ~(pi0);
  assign w_8_0 = ((w_2_1&w_6_0)|w_1_1);
  assign y = w_8_0;
endmodule
