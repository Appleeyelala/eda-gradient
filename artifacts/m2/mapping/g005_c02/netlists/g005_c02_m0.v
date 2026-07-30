module g005_c02_m0 ( pi0, pi1, pi2, pi3, y );
  input pi0, pi1, pi2, pi3;
  output y;
  wire w_9_1;
  wire w_9_0;
  wire w_7_0;
  wire w_2_1;
  assign w_2_1 = ~(pi1);
  assign w_7_0 = ((w_2_1&pi2)|pi0);
  assign w_9_0 = ((pi0|pi3)&w_7_0);
  assign w_9_1 = ~(w_9_0);
  assign y = w_9_1;
endmodule
