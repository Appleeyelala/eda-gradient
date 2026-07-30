module g036_c05_m1 ( pi0, pi1, pi2, pi3, pi4, y );
  input pi0, pi1, pi2, pi3, pi4;
  output y;
  wire w_2_1;
  assign w_2_1 = ~(pi1);
  wire w_6_1;
  assign w_6_1 = ~(w_2_1 & pi2);
  wire w_7_0;
  assign w_7_0 = ~(pi3 | w_6_1);
  wire w_10_0;
  assign w_10_0 = ((pi4 & w_7_0) | pi0);
  assign y = w_10_0;
endmodule
