module g015_c04_m0 ( pi0, pi1, pi2, pi3, y );
  input pi0, pi1, pi2, pi3;
  output y;
  wire w_8_1;
  wire w_8_0;
  wire w_6_0;
  assign w_6_0 = (pi2&pi3);
  assign w_8_0 = ((pi1&w_6_0)|pi0);
  assign w_8_1 = ~(w_8_0);
  assign y = w_8_1;
endmodule
