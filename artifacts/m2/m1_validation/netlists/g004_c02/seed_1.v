module g004_c02_m1 ( pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7, y );
  input pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7;
  output y;
  wire w_4_1;
  assign w_4_1 = ~(pi3);
  wire w_11_1;
  assign w_11_1 = ((pi1 | pi2) & pi0);
  wire w_13_1;
  assign w_13_1 = ((pi0 & w_4_1) | w_11_1);
  wire w_15_1;
  assign w_15_1 = ((pi0 & pi4) | w_13_1);
  wire w_17_1;
  assign w_17_1 = ((pi0 & pi5) | w_15_1);
  wire w_19_1;
  assign w_19_1 = ((pi0 & pi6) | w_17_1);
  wire w_21_1;
  assign w_21_1 = ((pi0 & pi7) | w_19_1);
  assign y = w_21_1;
endmodule
