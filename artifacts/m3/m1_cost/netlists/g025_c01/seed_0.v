module g025_c01_m1 ( pi0, pi1, pi2, pi3, y );
  input pi0, pi1, pi2, pi3;
  output y;
  wire w_5_1;
  assign w_5_1 = ~(pi2 & pi3);
  wire w_7_1;
  assign w_7_1 = ~(((pi1 | w_5_1) & pi0));
  assign y = w_7_1;
endmodule
