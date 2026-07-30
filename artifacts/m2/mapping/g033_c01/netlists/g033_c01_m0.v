module g033_c01_m0 ( pi0, pi1, pi2, pi3, pi4, pi5, pi6, y );
  input pi0, pi1, pi2, pi3, pi4, pi5, pi6;
  output y;
  wire w_13_1;
  wire w_13_0;
  wire w_11_1;
  wire w_10_0;
  wire w_9_1;
  wire w_8_1;
  wire w_7_1;
  assign w_7_1 = ~(pi6);
  assign w_8_1 = ~(pi5&w_7_1);
  assign w_9_1 = (pi4|w_8_1);
  assign w_10_0 = ~(pi3|w_9_1);
  assign w_11_1 = ~(pi2&w_10_0);
  assign w_13_0 = ((pi1|w_11_1)&pi0);
  assign w_13_1 = ~(w_13_0);
  assign y = w_13_1;
endmodule
