module g010_c01_m0 ( pi0, pi1, pi2, pi3, y );
  input pi0, pi1, pi2, pi3;
  output y;
  wire w_7_0;
  wire w_2_1;
  assign w_2_1 = ~(pi1);
  wire w_5_1;
  wire w_4_1;
  assign w_4_1 = ~(pi3);
  assign w_5_1 = ~(pi2&w_4_1);
  assign w_7_0 = ((w_2_1|w_5_1)&pi0);
  assign y = w_7_0;
endmodule
