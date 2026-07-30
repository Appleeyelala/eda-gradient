module g011_c01_m1 ( pi0, pi1, pi2, pi3, pi4, y );
  input pi0, pi1, pi2, pi3, pi4;
  output y;
  wire w_5_1;
  assign w_5_1 = ~(pi4);
  wire w_6_1;
  assign w_6_1 = ~(pi3 & w_5_1);
  wire w_7_0;
  assign w_7_0 = ~(pi2 | w_6_1);
  wire w_9_0;
  assign w_9_0 = ~(((pi1 & w_7_0) | pi0));
  assign y = w_9_0;
endmodule
