module g010_c02_m0 ( pi0, pi1, pi2, pi3, y );
  input pi0, pi1, pi2, pi3;
  output y;
  wire w_9_1;
  wire w_7_1;
  wire w_7_0;
  wire w_1_1;
  assign w_1_1 = ~(pi0);
  assign w_7_0 = ((pi1&pi2)|w_1_1);
  assign w_7_1 = ~(w_7_0);
  assign w_9_1 = ((pi0&pi3)|w_7_1);
  assign y = w_9_1;
endmodule
