module top ( a, b, c, y );
  input a, b, c;
  output y;
  wire n1;
  assign n1 = a & b;
  assign y = n1 | c;
endmodule
