module g010_c02_m1 ( pi0, pi1, pi2, pi3, y );
  input pi0, pi1, pi2, pi3;
  output y;
  wire w_1_1;
  assign w_1_1 = ~(pi0);
  wire w_7_1;
  assign w_7_1 = ~(((pi1 & pi2) | w_1_1));
  wire w_9_1;
  assign w_9_1 = ((pi0 & pi3) | w_7_1);
  assign y = w_9_1;
endmodule
