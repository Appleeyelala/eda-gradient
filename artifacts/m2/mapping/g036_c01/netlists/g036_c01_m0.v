module g036_c01_m0 ( pi0, pi1, pi2, pi3, pi4, y );
  input pi0, pi1, pi2, pi3, pi4;
  output y;
  wire w_9_1;
  wire w_2_1;
  assign w_2_1 = ~(pi1);
  wire w_7_0;
  wire w_6_0;
  wire w_4_1;
  assign w_4_1 = ~(pi3);
  assign w_6_0 = (w_4_1&pi4);
  assign w_7_0 = (pi2&w_6_0);
  assign w_9_1 = ((w_2_1&w_7_0)|pi0);
  assign y = w_9_1;
endmodule
