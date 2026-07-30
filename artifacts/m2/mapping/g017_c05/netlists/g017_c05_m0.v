module g017_c05_m0 ( pi0, pi1, pi2, pi3, pi4, pi5, y );
  input pi0, pi1, pi2, pi3, pi4, pi5;
  output y;
  wire w_12_1;
  wire w_12_0;
  wire w_9_0;
  wire w_8_1;
  wire w_7_0;
  assign w_7_0 = ~(pi1|pi2);
  assign w_8_1 = ~(pi3&w_7_0);
  assign w_9_0 = ~(pi4|w_8_1);
  assign w_12_0 = ((pi5&w_9_0)|pi0);
  assign w_12_1 = ~(w_12_0);
  assign y = w_12_1;
endmodule
