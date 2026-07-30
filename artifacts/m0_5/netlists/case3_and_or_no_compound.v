module case3_and_or_m0 ( pi0, pi1, pi2, y );
  input pi0, pi1, pi2;
  output y;
  wire w_5_1;
  wire w_4_0;
  assign w_4_0 = (pi0&pi1);
  assign w_5_1 = (pi2|w_4_0);
  assign y = w_5_1;
endmodule
