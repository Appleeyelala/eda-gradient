module g037_c00_m0 ( pi0, pi1, pi2, pi3, pi4, pi5, y );
  input pi0, pi1, pi2, pi3, pi4, pi5;
  output y;
  wire w_11_1;
  wire w_11_0;
  wire w_9_1;
  wire w_8_0;
  wire w_7_1;
  assign w_7_1 = (pi1|pi2);
  assign w_8_0 = ~(pi3|w_7_1);
  assign w_9_1 = ~(pi4&w_8_0);
  assign w_11_0 = ((pi5|w_9_1)&pi0);
  assign w_11_1 = ~(w_11_0);
  assign y = w_11_1;
endmodule
