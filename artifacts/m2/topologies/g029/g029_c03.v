module g029_c03 ( pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7, y );
  input pi0, pi1, pi2, pi3, pi4, pi5, pi6, pi7;
  output y;
  assign y = ((~(pi0) | ~(pi1)) & ((~(pi0) | ~(pi2)) & ((~(pi0) | pi3) & ((~(pi0) | pi4) & ((~(pi0) | pi5) & ((~(pi0) | ~(pi6)) & (~(pi0) | ~(pi7))))))));
endmodule
