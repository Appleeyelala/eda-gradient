module g005_c00_m0 ( pi0, pi1, pi2, pi3, y );
  input pi0, pi1, pi2, pi3;
  output y;
  wire w_7_0;
  wire w_6_0;
  wire w_5_0;
  wire w_2_1;
  assign w_2_1 = ~(pi1);
  assign w_5_0 = (w_2_1&pi2);
  assign w_6_0 = (pi3&w_5_0);
  assign w_7_0 = ~(pi0|w_6_0);
  assign y = w_7_0;
endmodule
