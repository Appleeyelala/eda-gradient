module case4_distributive_a_m1 ( pi0, pi1, pi2, y );
  input pi0, pi1, pi2;
  output y;
  wire w_6_1;
  assign w_6_1 = ((pi1 | pi2) & pi0);
  assign y = w_6_1;
endmodule
