module g005_c05_m0 ( pi0, pi1, pi2, pi3, y );
  input pi0, pi1, pi2, pi3;
  output y;
  wire w_8_1;
  wire w_8_0;
  wire w_5_0;
  wire w_2_1;
  assign w_2_1 = ~(pi1);
  assign w_5_0 = (w_2_1&pi2);
  assign w_8_0 = ((pi3&w_5_0)|pi0);
  assign w_8_1 = ~(w_8_0);
  assign y = w_8_1;
endmodule
