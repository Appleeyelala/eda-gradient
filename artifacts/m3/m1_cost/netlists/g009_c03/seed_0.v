module g009_c03_m1 ( pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7, y );
  input pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7;
  output y;
  wire w_1_1;
  assign w_1_1 = ~(pi0);
  wire w_16_1;
  assign w_16_1 = ~(((pi6 & pi7) | pi0));
  wire w_17_1;
  assign w_17_1 = ((w_1_1 & pi5) | w_16_1);
  wire w_18_1;
  assign w_18_1 = ((w_1_1 & pi4) | w_17_1);
  wire w_19_1;
  assign w_19_1 = ((w_1_1 & pi3) | w_18_1);
  wire w_20_1;
  assign w_20_1 = ((w_1_1 & pi2) | w_19_1);
  wire w_21_1;
  assign w_21_1 = ((w_1_1 & pi1) | w_20_1);
  assign y = w_21_1;
endmodule
