module g025_c02_m1 ( pi0, pi1, pi2, pi3, y );
  input pi0, pi1, pi2, pi3;
  output y;
  wire w_1_1;
  assign w_1_1 = ~(pi0);
  wire w_2_1;
  assign w_2_1 = ~(pi1);
  wire w_7_0;
  assign w_7_0 = ((w_2_1 & pi2) | w_1_1);
  wire w_9_0;
  assign w_9_0 = ((w_1_1 | pi3) & w_7_0);
  assign y = w_9_0;
endmodule
