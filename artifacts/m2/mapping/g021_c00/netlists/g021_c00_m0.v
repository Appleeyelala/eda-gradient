module g021_c00_m0 ( pi0, pi1, pi2, pi3, pi4, y );
  input pi0, pi1, pi2, pi3, pi4;
  output y;
  wire w_9_1;
  wire w_9_0;
  wire w_7_1;
  wire w_4_1;
  assign w_4_1 = ~(pi3);
  wire w_6_0;
  assign w_6_0 = ~(pi1|pi2);
  assign w_7_1 = ~(w_4_1&w_6_0);
  assign w_9_0 = ((pi4|w_7_1)&pi0);
  assign w_9_1 = ~(w_9_0);
  assign y = w_9_1;
endmodule
