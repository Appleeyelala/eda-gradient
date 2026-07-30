module g001_c05_m1 ( pi0, pi1, pi2, pi3, pi4, y );
  input pi0, pi1, pi2, pi3, pi4;
  output y;
  wire w_6_0;
  assign w_6_0 = ~(pi1 | pi2);
  wire w_7_0;
  assign w_7_0 = (pi3 & w_6_0);
  wire w_10_1;
  assign w_10_1 = ~(((pi4 & w_7_0) | pi0));
  assign y = w_10_1;
endmodule
