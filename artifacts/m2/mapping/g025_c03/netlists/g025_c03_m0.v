module g025_c03_m0 ( pi0, pi1, pi2, pi3, y );
  input pi0, pi1, pi2, pi3;
  output y;
  wire w_9_0;
  wire w_5_1;
  assign w_5_1 = ~(pi0&pi1);
  wire w_8_0;
  wire w_1_1;
  assign w_1_1 = ~(pi0);
  assign w_8_0 = ((pi2&pi3)|w_1_1);
  assign w_9_0 = (w_5_1&w_8_0);
  assign y = w_9_0;
endmodule
