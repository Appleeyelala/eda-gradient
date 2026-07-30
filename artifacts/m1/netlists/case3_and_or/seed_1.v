module case3_and_or_m1 ( pi0, pi1, pi2, y );
  input pi0, pi1, pi2;
  output y;
  wire w_5_1;
  assign w_5_1 = ((pi0 & pi1) | pi2);
  assign y = w_5_1;
endmodule
