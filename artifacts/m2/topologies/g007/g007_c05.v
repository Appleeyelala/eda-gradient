module g007_c05 ( pi0, pi1, pi2, pi3, pi4, pi5, y );
  input pi0, pi1, pi2, pi3, pi4, pi5;
  output y;
  assign y = ((~(pi0) & (((~(pi1) | ~(pi2)) | pi3) | ~(pi4))) | (~(pi0) & ~(pi5)));
endmodule
