module g016_c04_m1 ( pi0, pi1, pi2, pi3, pi4, y );
  input pi0, pi1, pi2, pi3, pi4;
  output y;
  wire w_7_0;
  assign w_7_0 = ~(pi3 | pi4);
  wire w_8_1;
  assign w_8_1 = ~(pi2 & w_7_0);
  wire w_10_1;
  assign w_10_1 = ((pi1 | w_8_1) & pi0);
  assign y = w_10_1;
endmodule
