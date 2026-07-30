module top ( a, b, c, y );
  input a, b, c;
  output y;
  wire n1;
  assign n1 = b | c;
  assign y = a & n1;
endmodule
