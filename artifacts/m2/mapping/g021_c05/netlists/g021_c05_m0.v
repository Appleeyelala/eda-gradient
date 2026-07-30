module g021_c05_m0 ( pi0, pi1, pi2, pi3, pi4, y );
  input pi0, pi1, pi2, pi3, pi4;
  output y;
  wire w_10_0;
  wire w_5_1;
  assign w_5_1 = ~(pi4);
  wire w_7_0;
  wire w_6_1;
  assign w_6_1 = (pi1|pi2);
  assign w_7_0 = ~(pi3|w_6_1);
  wire w_1_1;
  assign w_1_1 = ~(pi0);
  assign w_10_0 = ((w_5_1&w_7_0)|w_1_1);
  assign y = w_10_0;
endmodule
